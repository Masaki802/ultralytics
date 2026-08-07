---
readiness: blocked
issue: "{{identifier}}"
linear_project: ultralytics
repository: Masaki802/ultralytics
evidence_fingerprint: pending
---

# First Contribution Release Readiness

## Outcome

`BLOCKED` or `READY FOR HUMAN REVIEW` — [one-sentence reason]

This is a fork readiness result. It is not upstream maintainer approval, merge approval, or release approval.

## PM

- User-visible behavior: [summary]
- Scope/non-goals: [summary]
- Acceptance evidence: [links or repository paths]
- Decision needed: [human decision]

## Engineering

- API contract and compatibility: [summary]
- Changed paths and diff size: [summary]
- Independent review: [LGTM or findings]
- Evidence fingerprint: [SHA-256]

## QA

- Automated cases: [None, one, multiple, empty, unknown, immutability, alignment, Torch/NumPy]
- Focused test result: [command and result]
- Visual/manual result: [result or pending]
- Residual risk: [summary]

## DevOps

- CI: [status/link or pending]
- Dependency/CI impact: [none or details]
- Hook/audit outcome: [summary]
- Native-link verification: [Linear↔GitHub and Slack thread]
- Deploy meaning: draft PR in fork plus existing CI and human review; no package publication.

## Gates

- [ ] Human design approval recorded.
- [ ] Scope check passes.
- [ ] Focused pytest and Ruff checks pass on the current fingerprint.
- [ ] Independent final review says `LGTM`.
- [ ] Human approves branch push/draft PR separately.
- [ ] Actual upstream maintainer approval obtained before any upstream feature PR.

## Links

- Linear issue: [link or unavailable]
- Fork issue/PR: [link or unavailable]
- Slack decision thread: [link or unavailable]
- Local evidence: `artifacts/<identifier>/test-evidence.md`, `artifacts/<identifier>/review.md`
