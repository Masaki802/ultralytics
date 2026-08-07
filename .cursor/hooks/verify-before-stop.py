#!/usr/bin/env python3
"""Require current scope, approval, test, review, and readiness evidence before completion."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".cursor/contribution-policy.json"
HOOK_STATE_DIR = ROOT / ".cursor/hooks/state"
LOOP_COUNT = 2


def run(*args: str) -> subprocess.CompletedProcess[str]:
    """Run Git without a shell."""
    return subprocess.run(list(args), cwd=ROOT, check=False, capture_output=True, text=True)


def current_issue(policy: dict) -> str | None:
    """Resolve the Linear identifier from the governed feature branch."""
    branch = run("git", "branch", "--show-current").stdout.strip()
    prefix = policy["expected_branch_template"].split("{{identifier}}", 1)[0]
    issue = branch.removeprefix(prefix) if branch.startswith(prefix) else ""
    return issue.upper() if re.fullmatch(policy["issue_identifier_regex"], issue) else None


def changed_paths(base_sha: str) -> set[str]:
    """List paths changed since the workflow base, including untracked files."""
    diff = run("git", "diff", "--name-only", "--diff-filter=ACMRTUXB", base_sha, "--")
    if diff.returncode:
        raise RuntimeError(diff.stderr.strip() or "could not inspect contribution diff")
    untracked = run("git", "ls-files", "--others", "--exclude-standard")
    if untracked.returncode:
        raise RuntimeError(untracked.stderr.strip() or "could not inspect untracked files")
    return {line for line in (diff.stdout + untracked.stdout).splitlines() if line}


def fingerprint(base_sha: str, paths: list[str]) -> str:
    """Hash the exact governed contribution diff."""
    diff = run("git", "diff", "--binary", base_sha, "--", *paths)
    if diff.returncode:
        raise RuntimeError(diff.stderr.strip() or "could not fingerprint contribution diff")
    return hashlib.sha256(diff.stdout.encode()).hexdigest()


def frontmatter_value(text: str, key: str) -> str | None:
    """Read one value from simple YAML frontmatter."""
    for line in text.splitlines()[:12]:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().lower()
    return None


def main() -> int:
    """Return a follow-up message for fixable gaps, at most twice."""
    global LOOP_COUNT
    payload = json.load(sys.stdin)
    LOOP_COUNT = int(payload.get("loop_count", 0))
    if payload.get("status") != "completed":
        print("{}")
        return 0

    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    branch_issue = current_issue(policy)
    if branch_issue is None:
        print(json.dumps({"followup_message": "Completion gate requires a feature/<Linear identifier> branch."}))
        return 0
    artifact_dir = ROOT / policy["artifact_directory_template"].replace("{{identifier}}", branch_issue)
    state_path = artifact_dir / "workflow-state.json"
    evidence_path = artifact_dir / "test-evidence.json"
    review_path = artifact_dir / "review.md"
    readiness_path = artifact_dir / "release-readiness.md"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    base_sha = state.get("base_sha", "HEAD")
    paths = changed_paths(base_sha)
    contribution = set(policy["contribution_paths"])
    touched = paths & contribution
    if not touched:
        print("{}")
        return 0

    evidence_prefixes = tuple(
        prefix.replace("{{identifier}}", branch_issue) for prefix in policy.get("evidence_prefixes", [])
    )
    allowed = contribution | {path for path in paths if path.startswith(evidence_prefixes)}
    blockers = []
    violations = sorted(paths - allowed)
    if violations:
        blockers.append("out-of-scope changed paths: " + ", ".join(violations))
    missing = sorted(contribution - touched)
    if missing:
        blockers.append("missing required contribution paths: " + ", ".join(missing))
    if state.get("design_approved") is not True:
        blockers.append(f"{state_path.relative_to(ROOT)} does not record design_approved: true")

    branch = run("git", "branch", "--show-current").stdout.strip()
    issue = state.get("issue")
    if not issue:
        blockers.append(f"{state_path.relative_to(ROOT)} does not record the Linear issue identifier")
    elif not re.fullmatch(policy["issue_identifier_regex"], issue):
        blockers.append(f"workflow-state issue identifier '{issue}' has an invalid format")
    else:
        expected_branch = policy["expected_branch_template"].replace("{{identifier}}", issue)
        if branch.lower() != expected_branch.lower():
            blockers.append(f"current branch is '{branch}', expected '{expected_branch}'")

    readiness_text = readiness_path.read_text(encoding="utf-8") if readiness_path.exists() else ""
    readiness = frontmatter_value(readiness_text, "readiness")
    if readiness not in {"ready-for-human-review", "blocked"}:
        blockers.append(f"{readiness_path.relative_to(ROOT)} is missing a valid readiness value")

    current_fingerprint = fingerprint(base_sha, policy["contribution_paths"])
    if not evidence_path.exists():
        blockers.append(f"{evidence_path.relative_to(ROOT)} is missing")
    else:
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        if evidence.get("status") != "passed":
            blockers.append("focused test/Ruff evidence is not passing")
        if evidence.get("base_sha") != base_sha:
            blockers.append("test evidence was recorded against a different base SHA")
        if evidence.get("diff_fingerprint_sha256") != current_fingerprint:
            blockers.append("test evidence does not match the current contribution diff")
        if frontmatter_value(readiness_text, "evidence_fingerprint") != current_fingerprint:
            blockers.append("release readiness does not reference the current contribution fingerprint")

    if readiness == "ready-for-human-review":
        review_text = review_path.read_text(encoding="utf-8") if review_path.exists() else ""
        if "LGTM" not in review_text:
            blockers.append(f"{review_path.relative_to(ROOT)} does not contain the independent final LGTM")
        elif current_fingerprint not in review_text:
            blockers.append("independent review does not reference the current contribution fingerprint")

    HOOK_STATE_DIR.mkdir(parents=True, exist_ok=True)
    (HOOK_STATE_DIR / "completion-blockers.json").write_text(json.dumps(blockers, indent=2) + "\n", encoding="utf-8")
    if blockers and LOOP_COUNT < 2:
        message = "Completion gate is blocked:\n- " + "\n- ".join(blockers)
        message += "\nCorrect in-scope gaps, rerun focused checks if the diff changes, and refresh release readiness."
        print(json.dumps({"followup_message": message}))
    else:
        print("{}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        result = {"followup_message": f"Completion verification failed: {exc}"} if LOOP_COUNT < 2 else {}
        print(json.dumps(result))
        raise SystemExit(0) from exc
