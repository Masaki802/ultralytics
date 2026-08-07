# Focused Check Evidence

- Status: **PASS**
- Issue: `FEA-3`
- Branch: `feature/fea-3`
- Base SHA: `b168a97f4ff96b99427a998cb9dd82c39284f95d`
- Head SHA: `b168a97f4ff96b99427a998cb9dd82c39284f95d`
- Diff fingerprint: `67a841b2e491b2337f604dab60ac0498ed8711e8b2605c379b2c621b4e7204ac`
- Recorded: `2026-08-07T17:45:15.439664+00:00`

## Checks

- `pytest tests/test_python.py -k plot_classes -q` — exit `0`
- `ruff check ultralytics/engine/results.py tests/test_python.py` — exit `0`
- `ruff format --check ultralytics/engine/results.py tests/test_python.py` — exit `0`

Full bounded stdout/stderr is stored in `artifacts/FEA-3/test-evidence.json`.
