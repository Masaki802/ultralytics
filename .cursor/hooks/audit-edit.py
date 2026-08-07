#!/usr/bin/env python3
"""Audit every agent edit against contribution, evidence, and governance paths."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".cursor/contribution-policy.json"
STATE_DIR = ROOT / ".cursor/hooks/state"


def main() -> int:
    """Classify the edited path and append an ignored audit record."""
    payload = json.load(sys.stdin)
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    completed = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, check=False, capture_output=True, text=True
    )
    branch = completed.stdout.strip()
    prefix = policy["expected_branch_template"].split("{{identifier}}", 1)[0]
    issue = branch.removeprefix(prefix) if branch.startswith(prefix) else ""
    evidence_prefixes = ()
    if re.fullmatch(policy["issue_identifier_regex"], issue):
        issue = issue.upper()
        evidence_prefixes = tuple(
            value.replace("{{identifier}}", issue) for value in policy.get("evidence_prefixes", [])
        )
    raw_path = Path(str(payload.get("file_path", ""))).expanduser().resolve()
    try:
        relative = raw_path.relative_to(ROOT).as_posix()
    except ValueError:
        relative = str(raw_path)
        classification = "violation-outside-workspace"
    else:
        if relative in policy["contribution_paths"]:
            classification = "contribution"
        elif evidence_prefixes and relative.startswith(evidence_prefixes):
            classification = "evidence"
        elif relative.startswith(tuple(policy.get("governance_prefixes", []))):
            classification = "governance-review-required"
        else:
            classification = "violation-out-of-scope"

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "afterFileEdit",
        "file_path": str(raw_path),
        "relative_path": relative,
        "classification": classification,
        "edit_count": len(payload.get("edits", [])),
    }
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with (STATE_DIR / "audit.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")
    if classification.startswith("violation"):
        with (STATE_DIR / "scope-violations.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True) + "\n")
        print(f"Scope violation recorded for {relative}; the stop hook will require correction.", file=sys.stderr)
    print("{}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Edit audit failed: {exc}", file=sys.stderr)
        print("{}")
        raise SystemExit(0) from exc
