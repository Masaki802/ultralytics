# FEA-3 QA Review — `Results.plot` class filter

**Verdict: LGTM**

**Reviewed diff fingerprint:** `67a841b2e491b2337f604dab60ac0498ed8711e8b2605c379b2c621b4e7204ac`  
(matches `artifacts/FEA-3/test-evidence.json` and current contribution diff on the three allowlisted paths)

## Scope / boundaries

- Contribution diff is only:
  - `ultralytics/engine/results.py`
  - `tests/test_python.py`
  - `docs/en/modes/predict.md`
- `check_scope.py`: PASS against workflow baseline
- Product delta is uncommitted on top of the workflow-baseline commit (expected for this stage)

## Contract checks

| Requirement | Result |
|---|---|
| Public API `classes: list[int] \| None = None` on `Results.plot` only | Pass |
| `classes=None` preserves prior control flow | Pass |
| No mutation of stored boxes/masks/keypoints | Pass |
| `classes=[]` / unknown IDs → no per-instance overlays; probs/semantic/depth untouched | Pass |
| One `keep` mask aligns boxes/OBB, masks, keypoints; labels/colors/order via filtered rows | Pass |
| Torch + NumPy selection paths | Pass |
| Docs: rendering-only wording in `predict.md` only | Pass |

Implementation owner is correct: filter is applied inside `Results.plot` before annotate, not via predictor/helper.

## Tests / evidence

- Focused suite: `pytest tests/test_python.py -k plot_classes -q` → **4 passed**
- Evidence ruff check/format: recorded PASS
- Coverage present: None, one, multi, empty, unknown, immutability, mask+kpt alignment, NumPy-backed
- Synthetic, offline, CPU-only; alignment assertions would fail a boxes-only filter

## Findings

None.

## Residual risks (non-blocking)

1. **No synthetic OBB / track-ID test** — OBB shares `pred_boxes` path; track IDs ride on 7-col box rows. A future split of the OBB path would not be caught.
2. **Boxless masks/keypoints** — if `classes is not None` and `pred_boxes is None`, masks/keypoints are cleared. Coherent (no class channel); default `classes=None` still OK for `test_results_plot_without_boxes`.
3. **Classify / semantic / depth** — not in `plot_classes*` tests; filter does not touch those plot branches.
4. **Readiness gaps** — `branch-push` / `draft-pr` still denied; contribution not yet committed; harness does not record Prettier (docs checked clean in review).

## Policy alignment

Satisfies `.cursor/rules/results-api.mdc`, `tests.mdc`, `docs.mdc`, contribution allowlist, and Linear FEA-3 acceptance (display-only numeric filter; None/empty/multi; alignment; no mutation).
