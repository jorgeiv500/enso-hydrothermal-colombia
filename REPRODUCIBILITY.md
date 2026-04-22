# Reproducibility

## Modes

This repository supports two reproducibility modes.

### 1. Local artifact rebuild without external APIs

Use this when you want to regenerate the paper figures from the committed processed files.

```bash
python scripts/06_rebuild_figures_from_processed.py
python scripts/05_run_counterfactual_renewable_displacement.py
```

This mode is what the GitHub Actions workflow runs.

### 2. Full refresh from public APIs

Use this when you want to refresh the diagnostic panels from `XM` and `NOAA`.

```bash
python scripts/02_build_hydrothermal_diagnostic.py
python scripts/03_build_enso_gas_cycling_panel.py
python scripts/04_build_gas_cost_proxy_panel.py
python scripts/05_run_counterfactual_renewable_displacement.py
```

Notes:
- `03_build_enso_gas_cycling_panel.py` falls back to the cached `data/external/noaa/oni_monthly.csv` file if `NOAA` is temporarily unreachable.
- The `XM` scripts rely on public APIs and may be slower than the local rebuild mode.

## GitHub Actions

The workflow in `.github/workflows/reproducibility.yml` rebuilds the figure and table artifacts on every push, pull request, and manual dispatch.
