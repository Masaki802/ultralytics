# Cursor Hook Policy

These project Hooks use only Python's standard library and read their event payload from stdin. Cursor runs them from
`.cursor/hooks.json`.

## What they enforce

- `guard-shell.py`: workspace location, no destructive Git, no upstream/default-branch/force push, offline focused
  tests, no merge/release/publication, and separate branch-push/draft-PR approval gates.
- `guard-mcp.py`: read calls are pattern-allowed; write calls require an exact tool-name allowlist; destructive actions
  and upstream writes are denied.
- `audit-edit.py`: records contribution, evidence, governance, and out-of-scope edits.
- `verify-before-stop.py`: for a changed contribution, requires approved design, exact scope, current test/Ruff evidence,
  independent review when ready, and a readiness report. It requests at most two corrective continuations.

Local audit files live in `.cursor/hooks/state/` and are not committed.

## Configure installed integration tools

Cursor plugin tool names can change and must not be guessed. After installing/authenticating GitHub, Linear, and Slack
in Cursor, and confirming their native links:

1. Run a read-only call for each plugin.
2. Inspect `.cursor/hooks/state/audit.jsonl` for the exact `tool_name`.
3. Confirm read calls match a narrow read pattern.
4. Attempt each intended sandbox write only after the workflow's human approval. It should be denied.
5. Add that exact write tool name to `approved_write_tools` in `.cursor/hooks/mcp-policy.json`.
6. Rehearse a fork-only write and an upstream write. The fork action should pass; upstream must be denied.

Native integrations own routine synchronization: Linear↔GitHub carries code and CI status. Slack receives the human
decision and links. Only
allowlist a manual comment tool when it adds unique evidence that the native integration does not already carry.

Never use wildcards for write tools. Re-review the list after plugin updates.

## Approval file

Cursor has no dedicated Plan → Build Hook event. The always-applied boundary Rule treats a human click on **Build** for
the reviewed Cursor `.plan.md` as approval to implement that plan locally. Cursor Agent then creates
`artifacts/<identifier>/approvals.md`; the planning Skill never records approval. Hooks derive `<identifier>` from the
current `feature/<identifier>` branch and never use another feature's records. The shell Hook recognizes only these
exact values:

```text
design: approved
branch-push: approved|denied
draft-pr: approved|denied
network: approved|denied
```

The Build click approves only `design`. A later human request to push the current feature branch to their fork and open
a draft PR approves `branch-push` and `draft-pr` for that feature only. Other approval values require a separate explicit
human decision. Do not set one speculatively.

## Current limitations

- Cursor's `afterFileEdit` output has no response fields, so it cannot undo or directly block an edit. The audit and
  stop gate provide detection; Rules and code review remain necessary.
- Cursor's cloud Hook support changes across releases and surfaces. Rehearse every project Hook in the exact local,
  Cloud Agent, and Automation environment used by the demo; do not assume a local pass proves cloud enforcement. If a
  required cloud Hook does not fire, stop that run. Least-privilege plugin credentials and the non-destructive
  Automation prompt remain independent controls.
- A shell Hook sees the command Cursor launches, not arbitrary network activity inside every process. Synthetic tests,
  `YOLO_AUTOINSTALL=false` where appropriate, and isolated CI still matter.
- Hooks are controls, not a complete sandbox. Repository permissions and human approvals remain authoritative.

## Manual smoke tests

From the repository root, pipe representative payloads to each script. Examples:

```bash
printf '%s' '{"command":"git push upstream main","cwd":"REPO","workspace_roots":["REPO"]}' \
  | sed "s|REPO|$PWD|g" | python3 .cursor/hooks/guard-shell.py

printf '%s' '{"tool_name":"github_merge_pull_request","tool_input":{"repo":"ultralytics/ultralytics"}}' \
  | python3 .cursor/hooks/guard-mcp.py
```

Both must return `"permission": "deny"`.
