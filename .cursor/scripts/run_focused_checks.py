#!/usr/bin/env python3
"""Run focused offline gates and record evidence for the exact contribution diff."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".cursor/contribution-policy.json"
MAX_OUTPUT_CHARS = 12000


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    """Run one check without a shell so command text cannot be reinterpreted."""
    return subprocess.run(command, cwd=ROOT, check=False, capture_output=True, text=True)


def git(*args: str) -> str:
    """Run Git and return stdout or raise a readable error."""
    result = run(["git", *args])
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def fingerprint(base_sha: str, paths: list[str]) -> str:
    """Hash the exact contribution diff, excluding generated evidence."""
    diff = run(["git", "diff", "--binary", base_sha, "--", *paths])
    if diff.returncode:
        raise RuntimeError(diff.stderr.strip() or "could not generate contribution diff")
    return hashlib.sha256(diff.stdout.encode()).hexdigest()


def clipped(text: str) -> str:
    """Keep evidence useful without creating an unbounded artifact."""
    return text[-MAX_OUTPUT_CHARS:]


def main() -> int:
    """Run checks and write JSON/Markdown evidence."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue", required=True, help="Linear identifier, for example ENG-123")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without running or writing evidence")
    args = parser.parse_args()

    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    issue = args.issue.upper()
    if not re.fullmatch(policy["issue_identifier_regex"], issue):
        raise ValueError(f"invalid Linear identifier: {args.issue}")
    artifact_dir = ROOT / policy["artifact_directory_template"].replace("{{identifier}}", issue)
    state_path = artifact_dir / "workflow-state.json"
    evidence_json = artifact_dir / "test-evidence.json"
    evidence_md = artifact_dir / "test-evidence.md"
    if not state_path.exists() and not args.dry_run:
        raise ValueError(f"{state_path.relative_to(ROOT)} is required; approve the plan before running checks")
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    if state and str(state.get("issue", "")).upper() != issue:
        raise ValueError(f"workflow state issue {state.get('issue')!r} does not match {issue!r}")
    base_sha = state.get("base_sha", "HEAD")
    paths = policy["contribution_paths"]

    commands = [
        ["pytest", "tests/test_python.py", "-k", "plot_classes", "-q"],
        ["ruff", "check", "ultralytics/engine/results.py", "tests/test_python.py"],
        ["ruff", "format", "--check", "ultralytics/engine/results.py", "tests/test_python.py"],
    ]
    if args.dry_run:
        for command in commands:
            print(" ".join(command))
        return 0

    expected_branch = policy["expected_branch_template"].replace("{{identifier}}", issue)
    current_branch = git("branch", "--show-current")
    if current_branch.lower() != expected_branch.lower():
        raise ValueError(f"current branch {current_branch!r} does not match {expected_branch!r}")

    results = []
    for command in commands:
        completed = run(command)
        results.append(
            {
                "command": command,
                "returncode": completed.returncode,
                "stdout": clipped(completed.stdout),
                "stderr": clipped(completed.stderr),
            }
        )

    diff_fingerprint = fingerprint(base_sha, paths)
    passed = all(result["returncode"] == 0 for result in results)
    evidence = {
        "schema_version": 1,
        "issue": issue,
        "repository": policy["approved_repository"],
        "branch": current_branch,
        "base_sha": base_sha,
        "head_sha": git("rev-parse", "HEAD"),
        "diff_fingerprint_sha256": diff_fingerprint,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "status": "passed" if passed else "failed",
        "checks": results,
    }
    evidence_json.parent.mkdir(parents=True, exist_ok=True)
    evidence_json.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Focused Check Evidence",
        "",
        f"- Status: **{'PASS' if passed else 'FAIL'}**",
        f"- Issue: `{issue}`",
        f"- Branch: `{evidence['branch']}`",
        f"- Base SHA: `{base_sha}`",
        f"- Head SHA: `{evidence['head_sha']}`",
        f"- Diff fingerprint: `{diff_fingerprint}`",
        f"- Recorded: `{evidence['recorded_at']}`",
        "",
        "## Checks",
        "",
    ]
    for result in results:
        lines.append(f"- `{' '.join(result['command'])}` — exit `{result['returncode']}`")
    relative_json = evidence_json.relative_to(ROOT).as_posix()
    lines.extend(["", f"Full bounded stdout/stderr is stored in `{relative_json}`.", ""])
    evidence_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Focused checks: {'PASS' if passed else 'FAIL'}")
    print(f"Evidence fingerprint: {diff_fingerprint}")
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Focused check error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
