#!/usr/bin/env python3
"""Allow read tools and explicitly approved integration writes; deny dangerous MCP actions."""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".cursor/hooks/mcp-policy.json"
STATE_DIR = ROOT / ".cursor/hooks/state"


def response(permission: str, message: str | None = None) -> dict:
    """Create a Cursor MCP hook response."""
    result = {"continue": True, "permission": permission}
    if message:
        result["user_message"] = message
        result["agent_message"] = message
    return result


def audit(payload: dict, result: dict) -> None:
    """Record actual tool names so the owner can create a precise allowlist."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "beforeMCPExecution",
        "tool_name": payload.get("tool_name"),
        "permission": result.get("permission"),
        "message": result.get("user_message"),
    }
    with (STATE_DIR / "audit.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> int:
    """Evaluate one MCP tool call from stdin."""
    payload = json.load(sys.stdin)
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    tool_name = str(payload.get("tool_name", "")).strip()
    tool_input = payload.get("tool_input", {})
    if isinstance(tool_input, str):
        input_text = tool_input
    else:
        input_text = json.dumps(tool_input, sort_keys=True)
    normalized = f"{tool_name} {input_text}".lower()

    denied = any(re.search(pattern, tool_name, re.IGNORECASE) for pattern in policy["always_denied_tool_patterns"])
    approved_repo = policy["approved_repository"].lower()
    read_only_repos = [repo.lower() for repo in policy["read_only_repositories"]]
    approved_write_tools = set(policy["approved_write_tools"])
    is_read = any(re.search(pattern, tool_name, re.IGNORECASE) for pattern in policy["approved_read_tool_patterns"])
    mutation_pattern = (
        r"(^|[_:.])(create|update|edit|write|add|post|comment|push|open|close|transition|resolve|ignore|mute|archive)"
        r"([_:.]|$)"
    )
    looks_mutating = bool(re.search(mutation_pattern, tool_name, re.IGNORECASE))
    protected_state_change = bool(
        re.search(
            r'"(?:status|state|action)"\s*:\s*"(?:done|completed|closed|resolved|ignored|muted|archived)"',
            input_text,
            re.IGNORECASE,
        )
    )

    if not tool_name:
        result = response("deny", "Blocked MCP call with no tool name.")
    elif denied:
        result = response(
            "deny",
            "Blocked merge, release, publication, deployment, deletion, direct issue resolution, or destructive MCP action.",
        )
    elif protected_state_change:
        result = response(
            "deny",
            "Blocked external close/resolve/archive state change; this workflow leaves final disposition to a human.",
        )
    elif any(repo in normalized for repo in read_only_repos) and looks_mutating:
        result = response("deny", "Blocked write to upstream Ultralytics; upstream is read-only.")
    elif "github.com/" in normalized and approved_repo not in normalized and looks_mutating:
        result = response("deny", "Blocked GitHub write outside Masaki802/ultralytics.")
    elif tool_name in approved_write_tools:
        result = response("allow")
    elif is_read and not looks_mutating:
        result = response("allow")
    else:
        message = (
            f"Blocked unapproved MCP tool '{tool_name}'. Record the exact tool name in "
            ".cursor/hooks/mcp-policy.json only after a dry run and least-privilege review."
        )
        result = response("deny", message)

    audit(payload, result)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"permission": "deny", "user_message": f"MCP policy failed closed: {exc}"}))
        raise SystemExit(0) from exc
