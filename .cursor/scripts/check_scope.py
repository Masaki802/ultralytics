#!/usr/bin/env python3
"""Validate the governed contribution diff against the repository policy."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".cursor/contribution-policy.json"


def git(*args: str) -> str:
    """Run Git in the repository and return stdout."""
    result = subprocess.run(["git", *args], cwd=ROOT, check=False, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def load_json(path: Path) -> dict:
    """Load a JSON object from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def current_issue(policy: dict, supplied: str | None) -> str:
    """Resolve and validate the feature identifier from the argument or current branch."""
    issue = supplied
    if not issue:
        branch = git("branch", "--show-current").strip()
        prefix = policy["expected_branch_template"].split("{{identifier}}", 1)[0]
        issue = branch.removeprefix(prefix) if branch.startswith(prefix) else ""
    issue = (issue or "").upper()
    if not re.fullmatch(policy["issue_identifier_regex"], issue):
        raise ValueError("pass --issue or run from a feature/<Linear identifier> branch")
    return issue


def changed_paths(base_ref: str | None) -> set[str]:
    """Return tracked and untracked paths changed after base_ref."""
    paths: set[str] = set()
    if base_ref:
        diff_paths = git("diff", "--name-only", "--diff-filter=ACMRTUXB", base_ref, "--")
        paths.update(line for line in diff_paths.splitlines() if line)
    else:
        paths.update(line for line in git("diff", "--name-only", "HEAD", "--").splitlines() if line)
    paths.update(line for line in git("ls-files", "--others", "--exclude-standard").splitlines() if line)
    return paths


def main() -> int:
    """Validate scope and return a process-friendly status."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-ref", help="Commit/ref immediately before contribution work")
    parser.add_argument("--issue", help="Linear identifier; defaults to the feature branch suffix")
    parser.add_argument("--require-contribution", action="store_true", help="Require all approved contribution paths")
    parser.add_argument("--include-governance", action="store_true", help="Allow .cursor/ and automation/ changes")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    policy = load_json(POLICY_PATH)
    issue = current_issue(policy, args.issue)
    artifact_dir = policy["artifact_directory_template"].replace("{{identifier}}", issue)
    state_path = ROOT / artifact_dir / "workflow-state.json"
    state = load_json(state_path) if state_path.exists() else {}
    base_ref = args.base_ref or state.get("base_sha")
    paths = changed_paths(base_ref)
    approved = set(policy["contribution_paths"])
    evidence_prefixes = tuple(prefix.replace("{{identifier}}", issue) for prefix in policy.get("evidence_prefixes", []))
    governance_prefixes = tuple(policy.get("governance_prefixes", []))

    contribution = sorted(paths & approved)
    evidence = sorted(path for path in paths if path.startswith(evidence_prefixes))
    governance = sorted(path for path in paths if path.startswith(governance_prefixes))
    allowed = set(contribution) | set(evidence)
    if args.include_governance:
        allowed.update(governance)
    violations = sorted(paths - allowed)
    missing = sorted(approved - set(contribution)) if args.require_contribution else []
    ok = not violations and not missing

    report = {
        "ok": ok,
        "base_ref": base_ref,
        "issue": issue,
        "artifact_directory": artifact_dir,
        "contribution_paths": contribution,
        "evidence_paths": evidence,
        "governance_paths": governance,
        "violations": violations,
        "missing_required_paths": missing,
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"Scope: {'PASS' if ok else 'FAIL'}")
        print(f"Base: {base_ref or 'HEAD (working tree only)'}")
        print("Contribution paths: " + (", ".join(contribution) or "none"))
        if violations:
            print("Out-of-scope paths: " + ", ".join(violations))
        if missing:
            print("Missing required paths: " + ", ".join(missing))
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Scope validation error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
