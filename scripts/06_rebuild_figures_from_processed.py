from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
EXTERNAL_DIR = ROOT / "data" / "external" / "noaa"
FIGURES_DIR = ROOT / "outputs" / "figures"
SCRIPTS_DIR = ROOT / "scripts"


def load_module(script_name: str, alias: str):
    path = SCRIPTS_DIR / script_name
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    s02 = load_module("02_build_hydrothermal_diagnostic.py", "s02")
    s03 = load_module("03_build_enso_gas_cycling_panel.py", "s03")
    s04 = load_module("04_build_gas_cost_proxy_panel.py", "s04")

    diagnostic = pd.read_csv(PROCESSED_DIR / "hydrothermal_diagnostic_daily.csv", parse_dates=["date"])
    s02.render_figure(diagnostic, FIGURES_DIR / "hydrothermal_diagnostic_daily")

    gas_panel = pd.read_csv(PROCESSED_DIR / "hydrothermal_enso_gas_panel_daily.csv", parse_dates=["date"])
    oni = pd.read_csv(EXTERNAL_DIR / "oni_monthly.csv", parse_dates=["date"])
    s03.render_figure(gas_panel, oni, FIGURES_DIR / "enso_gas_cycling_diagnostic")

    cost_panel = pd.read_csv(PROCESSED_DIR / "hydrothermal_enso_gas_cost_panel_daily.csv", parse_dates=["date"])
    s04.render_figure(cost_panel, FIGURES_DIR / "gas_cost_proxy_diagnostic")

    print("Rebuilt hydrothermal_diagnostic_daily.{png,pdf}")
    print("Rebuilt enso_gas_cycling_diagnostic.{png,pdf}")
    print("Rebuilt gas_cost_proxy_diagnostic.{png,pdf}")


if __name__ == "__main__":
    main()
