# {{identifier}} Design and Acceptance Template

Use this topology for `artifacts/<identifier>/design.md`; replace `<identifier>` with the Linear identifier and every
bracketed value with verified information.

## Decision status

- Design status: `PROPOSED` or `APPROVED`
- Approver: [human name/role]
- Approval timestamp: [ISO-8601 or `pending`]
- Upstream maintainer approval: `NOT REQUESTED` unless verified directly

## Problem

[Explain why a caller needs to choose rendered classes without changing predictions or rerunning inference.]

## Public API contract

```python
result.plot(classes: list[int] | None = None)
```

| Input | Required behavior |
|---|---|
| `None` | Render all instances exactly as today. |
| `[0]` | Render only class `0`. |
| `[0, 5]` | Render instances whose class is `0` or `5`. |
| `[]` | Render no per-instance annotations. |
| Unknown IDs | Render no matching instances and do not fail. |

## Invariants

- Stored boxes, masks, keypoints, OBB, probabilities, semantic mask, and depth are unchanged.
- Boxes/OBB, masks, keypoints, track IDs, labels, colors, and order remain aligned.
- Torch- and NumPy-backed results follow the same semantics.
- Classification, semantic segmentation, and depth retain current behavior.
- Existing `plot()`, `show()`, and `save()` callers remain backward compatible.
- Selection only affects drawing; it does not invoke a predictor.

## Test acceptance

- [ ] Synthetic CPU-only fixture with two or more non-overlapping classes.
- [ ] Default/`None`, one, multiple, empty, and unknown selections.
- [ ] Original object equality before and after plotting.
- [ ] At least one aligned mask or keypoint case.
- [ ] Torch and NumPy-backed coverage where supported.
- [ ] No network, weights, inference, or GPU.

## Integration acceptance

- [ ] The Slack Linear-bot intake, Linear `{{identifier}}`, local Cursor branch/worktree, and any later GitHub branch/PR point to the same work.
- [ ] Native Linear↔GitHub status synchronization is verified; routine PR state is not manually duplicated.

## Scope

Allowed:

- `ultralytics/engine/results.py`
- `tests/test_python.py`
- `docs/en/modes/predict.md`

Excluded: dependencies, CI, training, models, tracking, UI-owned filtering, confidence filtering, names, colors, and
release/publication work.

## Risks and rollback

[List compatibility, alignment, performance, docs, and upstream approval risks. Rollback is removal of this small API
extension from the fork; no data migration is involved.]
