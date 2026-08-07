# Cursor Automation Setup

Use [AUTOMATION_PROMPT.md](./AUTOMATION_PROMPT.md) to create **Contribution Readiness** after authenticating
GitHub, Linear, and Slack in Cursor.

## Preflight

- Verify the writable repository is `Masaki802/ultralytics`; upstream remains read-only.
- Verify Linear project `ultralytics`, the owning team, and the dynamically generated identifier.
- Verify the native GitHub↔Linear association using a disposable fork record.
- Verify the original Slack intake thread can receive a concise linked result.
- Confirm the Automation can upsert only its marked GitHub readiness comment.

## Expected behavior

- Unrelated PRs return `IGNORED — outside automation scope` with no writes.
- Repeated triggers update one comment containing `<!-- cursor:contribution-readiness -->`.
- Scope, API contract, tests, docs, independent review, evidence fingerprint, and CI must be current.
- Linear receives a comment only for a unique evidence link missing from native synchronization.
- Slack receives only the decision and Linear/GitHub links.
- The Automation never implements, pushes, opens another PR, approves, merges, releases, deploys, or closes work.

Run once with a disposable draft PR before the live demo and record the exact installed tool names in the Hook policy;
never use wildcards.
