---
readiness: ready-for-human-review
issue: FEA-3
linear_project: ultralytics
repository: Masaki802/ultralytics
evidence_fingerprint: 67a841b2e491b2337f604dab60ac0498ed8711e8b2605c379b2c621b4e7204ac
---

# First Contribution Release Readiness

## Outcome

`READY FOR HUMAN REVIEW` — independent QA review returned LGTM on fingerprint `67a841b2…`; focused checks pass. Branch push and draft PR remain separately denied.

This is a fork readiness result. It is not upstream maintainer approval, merge approval, or release approval.

## PM

- User-visible behavior: `Results.plot(classes=[...])` filters which instances are drawn without mutating stored predictions.
- Scope/non-goals: allowlisted paths only; no NMS/CLI/UI/confidence/name filtering; no upstream submission in this step.
- Acceptance evidence: `artifacts/FEA-3/test-evidence.json`, `artifacts/FEA-3/test-evidence.md`, `artifacts/FEA-3/review.md`
- Decision needed: human approval for branch push / draft PR (if desired).

## Engineering

- API contract and compatibility: additive `classes: list[int] | None = None` on `Results.plot`; default `None` preserves prior behavior.
- Changed paths and diff size: `ultralytics/engine/results.py`, `tests/test_python.py`, `docs/en/modes/predict.md` (uncommitted product diff on top of workflow baseline).
- Independent review: LGTM (`artifacts/FEA-3/review.md`)
- Evidence fingerprint: `67a841b2e491b2337f604dab60ac0498ed8711e8b2605c379b2c621b4e7204ac`

## QA

- Automated cases: None, one, multiple, empty, unknown, immutability, alignment, Torch/NumPy (`plot_classes`)
- Focused test result: `pytest tests/test_python.py -k plot_classes -q` — 4 passed; ruff check/format — passed
- Visual/manual result: reviewer probe OK; no dedicated visual artifact
- Residual risk: no dedicated OBB/track-ID fixture; boxless masks/keypoints suppressed when `classes` is set; predict-time vs plot `classes` naming overlap (docs state rendering-only)

## DevOps

- CI: pending (no draft PR yet)
- Dependency/CI impact: none
- Hook/audit outcome: scope check passes against workflow-baseline `base_sha`; readiness advanced after LGTM
- Native-link verification: Linear FEA-3 linked; GitHub PR not opened
- Deploy meaning: draft PR in fork plus existing CI and human review; no package publication.

## Gates

- [x] Human design approval recorded.
- [x] Scope check passes.
- [x] Focused pytest and Ruff checks pass on the current fingerprint.
- [x] Independent final review says `LGTM`.
- [ ] Human approves branch push/draft PR separately.
- [ ] Actual upstream maintainer approval obtained before any upstream feature PR.

## Links

- Linear issue: https://linear.app/masaki-kumamoto/issue/FEA-3/add-display-only-class-filter-to-resultsplot
- Fork issue/PR: unavailable
- Slack decision thread: unavailable
- Local evidence: `artifacts/FEA-3/test-evidence.md`, `artifacts/FEA-3/review.md`
