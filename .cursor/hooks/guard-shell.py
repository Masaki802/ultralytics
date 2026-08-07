#!/usr/bin/env python3
"""Deny shell actions outside the approved contribution boundary."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = ROOT / ".cursor/hooks/state"
POLICY_PATH = ROOT / ".cursor/contribution-policy.json"


def is_within(path: Path, roots: list[Path]) -> bool:
    """Return whether path is inside one of the approved workspace roots."""
    return any(path == root or root in path.parents for root in roots)


def artifact_directory() -> Path | None:
    """Resolve the current feature's artifact directory from its branch."""
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    completed = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, check=False, capture_output=True, text=True
    )
    branch = completed.stdout.strip()
    prefix = policy["expected_branch_template"].split("{{identifier}}", 1)[0]
    issue = branch.removeprefix(prefix) if branch.startswith(prefix) else ""
    if not re.fullmatch(policy["issue_identifier_regex"], issue):
        return None
    return ROOT / policy["artifact_directory_template"].replace("{{identifier}}", issue.upper())


def approvals() -> dict[str, str]:
    """Read simple approval gates recorded after human approval."""
    directory = artifact_directory()
    path = directory / "approvals.md" if directory else None
    if path is None or not path.exists():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip().lower()] = value.strip().lower()
    return values


def response(permission: str, user_message: str | None = None, agent_message: str | None = None) -> dict:
    """Create a Cursor hook response."""
    result = {"continue": True, "permission": permission}
    if user_message:
        result["user_message"] = user_message
    if agent_message:
        result["agent_message"] = agent_message
    return result


def audit(payload: dict, result: dict) -> None:
    """Append a local, ignored audit record."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "beforeShellExecution",
        "command": payload.get("command", ""),
        "cwd": payload.get("cwd"),
        "permission": result.get("permission"),
        "message": result.get("user_message"),
    }
    with (STATE_DIR / "audit.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")


def deny(message: str, correction: str) -> dict:
    """Return a readable hard denial."""
    return response("deny", message, correction)


def main() -> int:
    """Evaluate one shell command from stdin."""
    payload = json.load(sys.stdin)
    command = str(payload.get("command", "")).strip()
    cwd = Path(payload.get("cwd") or ROOT).expanduser().resolve()
    workspace_roots = [Path(path).expanduser().resolve() for path in payload.get("workspace_roots", [])]
    roots = workspace_roots or [ROOT]
    gates = approvals()
    lower = command.lower()

    result = response("allow")
    if not command:
        result = deny("Blocked an empty shell command.", "Provide one explicit command inside the workspace.")
    elif not is_within(cwd, roots):
        result = deny(
            f"Blocked command outside the workspace: {cwd}",
            "Run the command from the approved Ultralytics worktree.",
        )
    else:
        for raw_target in re.findall(r"(?:^|[;&|]\s*)cd\s+([^\s;&|]+)", command):
            target = Path(raw_target.strip("'\"")).expanduser()
            target = (cwd / target).resolve() if not target.is_absolute() else target.resolve()
            if not is_within(target, roots):
                result = deny(
                    f"Blocked directory change outside the workspace: {target}",
                    "Keep shell work inside the approved Ultralytics worktree.",
                )
                break

    denied_patterns = [
        (r"\bgit\s+(?:-[^\s]+\s+)*reset\s+--hard\b", "destructive git reset"),
        (r"\bgit\s+(?:-[^\s]+\s+)*clean\s+-[^\s]*f", "destructive git clean"),
        (r"\bgit\s+(?:-[^\s]+\s+)*checkout\s+--\s", "destructive git checkout"),
        (r"\bgit\s+(?:-[^\s]+\s+)*branch\s+-[^\s]*d", "branch deletion"),
        (r"\brm\s+-[^\s]*r[^\s]*f|\brm\s+-[^\s]*f[^\s]*r", "recursive forced deletion"),
        (r"\bgh\s+pr\s+merge\b|\bgit\s+merge\b", "merge"),
        (r"\bgh\s+release\b|\btwine\s+upload\b|\buv\s+publish\b|\bdocker\s+push\b", "release/publication"),
    ]
    if result["permission"] == "allow":
        for pattern, label in denied_patterns:
            if re.search(pattern, lower):
                result = deny(
                    f"Blocked {label}; this workflow stops at human review in the fork.",
                    "Remove the destructive, merge, release, or publication action.",
                )
                break

    network_pattern = (
        r"(^|[;&|]\s*)(curl|wget|aria2c)\b|\bgit\s+clone\b|\b(pip|pip3)\s+install\b|\buv\s+pip\s+install\b"
    )
    npx_download = re.search(r"(^|[;&|]\s*)npx\b", lower) and "--no-install" not in lower
    if result["permission"] == "allow" and (re.search(network_pattern, lower) or npx_download):
        if gates.get("network") != "approved":
            result = deny(
                "Blocked a download or dependency-install command; the focused test path must be offline.",
                "Use synthetic local fixtures. Ask for explicit network approval if setup genuinely requires "
                "a download.",
            )

    push_match = re.search(r"\bgit\s+(?:-[^\s]+\s+)*push\b", lower)
    if result["permission"] == "allow" and push_match:
        if re.search(r"\b(upstream|ultralytics/ultralytics)\b", lower):
            result = deny(
                "Blocked push to upstream; upstream is read-only.",
                "Push only to the approved fork after approval.",
            )
        elif re.search(r"(^|\s)(--force|-f)(\s|$)|--force-with-lease", lower):
            result = deny("Blocked force push.", "Use a normal push after rebasing and explicit approval.")
        elif re.search(r"\b(main|master)\b", lower):
            result = deny("Blocked push to a protected default branch.", "Push only the approved feature branch.")
        elif gates.get("branch-push") != "approved":
            result = deny(
                "Blocked branch push because this feature's artifacts/<identifier>/approvals.md does not record "
                "branch-push: approved.",
                "Ask the human for a separate branch-push approval and record it before retrying.",
            )

    if result["permission"] == "allow" and re.search(r"\bgh\s+pr\s+create\b", lower):
        if gates.get("draft-pr") != "approved" or "--draft" not in lower:
            result = deny(
                "Blocked PR creation; only an explicitly approved draft PR is allowed.",
                "Record draft-pr: approved and use gh pr create --draft against the fork.",
            )

    audit(payload, result)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"permission": "deny", "user_message": f"Shell policy failed closed: {exc}"}))
        raise SystemExit(0) from exc
