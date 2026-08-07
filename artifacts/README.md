# Per-Feature Contribution Evidence

Generated artifacts live under the Linear identifier so multiple features never share or overwrite workflow state:

```text
artifacts/
├── README.md
├── FEA-2/
│   ├── plan.md
│   ├── design.md
│   ├── workflow-state.json
│   ├── approvals.md
│   ├── test-evidence.json
│   ├── test-evidence.md
│   ├── review.md
│   └── release-readiness.md
└── ENG-123/
    └── ...
```

The `/ultralytics-planning <Linear issue URL>` Skill derives `<identifier>` from Linear and may write these planning
artifacts under `artifacts/<identifier>/` when requested:

- `plan.md` — scoped contribution plan and risks.
- `design.md` — optional proposed contract or design choices; it is not an approval record.

Later workflow stages—not the planning Skill—may write the following files in that same feature folder:

- `workflow-state.json` — issue, branch, base SHA, allowlist, and design-approval state.
- `approvals.md` — explicit runtime gates for design, network, push, and draft PR actions.
- `test-evidence.json` / `test-evidence.md` — focused test and Ruff results for an exact diff fingerprint.
- `review.md` — independent read-only review with the reviewed fingerprint.
- `release-readiness.md` — PM, Engineering, QA, and DevOps handoff with `ready-for-human-review` or `blocked`.

This README is not evidence. Never read approval or evidence from a different identifier's folder. Do not pre-populate
passing results, approval, or external links. Generated artifacts must come from the live workflow and describe their
freshness and limitations honestly.
