from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from enso_hydro_colombia import apply_paper_style, export_png_pdf, load_plot_style, mm_to_inch

PROCESSED_DIR = ROOT / "data" / "processed"
TABLES_DIR = ROOT / "outputs" / "tables"
FIGURES_DIR = ROOT / "outputs" / "figures"


SCENARIOS = [
    {"scenario": "baseline", "solar_multiplier": 1.0, "wind_multiplier": 1.0},
    {"scenario": "solar_plus_100pct", "solar_multiplier": 2.0, "wind_multiplier": 1.0},
    {"scenario": "wind_plus_100pct", "solar_multiplier": 1.0, "wind_multiplier": 2.0},
    {"scenario": "solar_wind_plus_100pct", "solar_multiplier": 2.0, "wind_multiplier": 2.0},
    {"scenario": "solar_plus_200pct", "solar_multiplier": 3.0, "wind_multiplier": 1.0},
    {"scenario": "solar_wind_plus_200pct", "solar_multiplier": 3.0, "wind_multiplier": 3.0},
]

DISPLAY_LABELS = {
    "baseline": "Base",
    "solar_plus_100pct": "Solar\nx2",
    "wind_plus_100pct": "Wind\nx2",
    "solar_wind_plus_100pct": "Solar+Wind\nx2",
    "solar_plus_200pct": "Solar\nx3",
    "solar_wind_plus_200pct": "Solar+Wind\nx3",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run first daily renewable-displacement counterfactuals against central gas."
    )
    parser.add_argument(
        "--panel-path",
        default=str(PROCESSED_DIR / "hydrothermal_enso_gas_cost_panel_daily.csv"),
    )
    return parser.parse_args()


def ensure_dirs() -> None:
    for path in [TABLES_DIR, FIGURES_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def run_scenario(panel: pd.DataFrame, scenario: dict) -> pd.DataFrame:
    frame = panel.copy()
    frame["scenario"] = scenario["scenario"]
    frame["solar_multiplier"] = scenario["solar_multiplier"]
    frame["wind_multiplier"] = scenario["wind_multiplier"]
    frame["solar_generation_kwh"] = frame["solar_generation_kwh"].fillna(0.0)
    frame["wind_generation_kwh"] = frame["wind_generation_kwh"].fillna(0.0)
    frame["central_gas_generation_kwh"] = frame["central_gas_generation_kwh"].fillna(0.0)
    frame["system_generation_kwh"] = frame["system_generation_kwh"].fillna(0.0)

    frame["extra_solar_kwh"] = frame["solar_generation_kwh"] * (frame["solar_multiplier"] - 1.0)
    frame["extra_wind_kwh"] = frame["wind_generation_kwh"] * (frame["wind_multiplier"] - 1.0)
    frame["renewable_increment_kwh"] = frame["extra_solar_kwh"] + frame["extra_wind_kwh"]
    frame["displaced_central_gas_kwh"] = frame[
        ["renewable_increment_kwh", "central_gas_generation_kwh"]
    ].min(axis=1)
    frame["curtailed_increment_kwh"] = (
        frame["renewable_increment_kwh"] - frame["displaced_central_gas_kwh"]
    ).clip(lower=0)
    frame["residual_central_gas_kwh"] = (
        frame["central_gas_generation_kwh"] - frame["displaced_central_gas_kwh"]
    ).clip(lower=0)
    frame["residual_central_gas_share_pct"] = (
        100 * frame["residual_central_gas_kwh"] / frame["system_generation_kwh"]
    )

    displacement_ratio = (
        frame["displaced_central_gas_kwh"] / frame["central_gas_generation_kwh"].replace(0, pd.NA)
    ).fillna(0.0)
    frame["avoided_offer_cost_cop"] = frame["central_gas_offer_cost_cop"] * displacement_ratio
    frame["avoided_offer_cost_bcop"] = frame["avoided_offer_cost_cop"] / 1e9
    frame["avoided_fuel_mmbtu"] = frame["central_gas_fuel_mmbtu"] * displacement_ratio
    frame["residual_offer_cost_bcop"] = frame["central_gas_offer_cost_bcop"] - frame["avoided_offer_cost_bcop"]
    frame["residual_thermal_share_pct"] = (
        100
        * (frame["thermal_generation_kwh"] - frame["displaced_central_gas_kwh"]).clip(lower=0)
        / frame["system_generation_kwh"]
    )
    return frame


def build_summary(all_results: pd.DataFrame) -> pd.DataFrame:
    summary = (
        all_results.groupby("scenario", as_index=False)
        .agg(
            days=("date", "count"),
            displaced_central_gas_gwh=("displaced_central_gas_kwh", lambda s: s.sum() / 1e6),
            avoided_offer_cost_bcop=("avoided_offer_cost_bcop", "sum"),
            avoided_fuel_mmbtu=("avoided_fuel_mmbtu", "sum"),
            curtailed_increment_gwh=("curtailed_increment_kwh", lambda s: s.sum() / 1e6),
            mean_residual_central_gas_share_pct=("residual_central_gas_share_pct", "mean"),
            mean_residual_thermal_share_pct=("residual_thermal_share_pct", "mean"),
        )
    )
    return summary


def build_scope_summary(all_results: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for scenario, frame in all_results.groupby("scenario"):
        for scope_name, scope_mask in [
            ("all_days", pd.Series(True, index=frame.index)),
            ("low_reservoir", frame["reservoir_pct"] < 40),
            ("el_nino_event", frame["oni_event_phase"].eq("el_nino_event")),
        ]:
            subset = frame.loc[scope_mask]
            rows.append(
                {
                    "scenario": scenario,
                    "scope": scope_name,
                    "days": int(len(subset)),
                    "displaced_central_gas_gwh": subset["displaced_central_gas_kwh"].sum() / 1e6,
                    "avoided_offer_cost_bcop": subset["avoided_offer_cost_bcop"].sum(),
                    "curtailed_increment_gwh": subset["curtailed_increment_kwh"].sum() / 1e6,
                    "mean_residual_central_gas_share_pct": subset["residual_central_gas_share_pct"].mean(),
                }
            )
    return pd.DataFrame(rows)


def render_figure(summary: pd.DataFrame, scope_summary: pd.DataFrame, output_base: Path) -> None:
    style = apply_paper_style(load_plot_style())
    palette = style["scenario_palette"]
    scenarios = [row["scenario"] for row in SCENARIOS if row["scenario"] in summary["scenario"].tolist()]
    summary = summary.set_index("scenario").loc[scenarios].reset_index()
    x = range(len(summary))

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(mm_to_inch(style["double_column_mm"]), 4.8),
        constrained_layout=True,
    )

    colors = [palette.get(name, style["accent_plum"]) for name in summary["scenario"]]

    axes[0].bar(x, summary["displaced_central_gas_gwh"], color=colors)
    axes[0].set_title("How much central gas is avoided?")
    axes[0].set_ylabel("Avoided central gas (GWh)")
    axes[0].set_xticks(list(x), [DISPLAY_LABELS.get(name, name) for name in summary["scenario"]], rotation=0)
    axes[0].grid(axis="y")

    axes[1].bar(x, summary["avoided_offer_cost_bcop"], color=colors)
    axes[1].set_title("How much gas cost is avoided?")
    axes[1].set_ylabel("Avoided offer cost (BCOP)")
    axes[1].set_xticks(list(x), [DISPLAY_LABELS.get(name, name) for name in summary["scenario"]], rotation=0)
    axes[1].grid(axis="y")

    low_res = scope_summary[scope_summary["scope"].eq("low_reservoir")].copy()
    low_res = low_res.set_index("scenario").loc[scenarios].reset_index()
    axes[2].scatter(
        low_res["curtailed_increment_gwh"],
        low_res["avoided_offer_cost_bcop"],
        s=65,
        c=[palette.get(name, style["accent_plum"]) for name in low_res["scenario"]],
        edgecolors=style["ink"],
        linewidths=0.5,
    )
    for _, row in low_res.iterrows():
        axes[2].annotate(
            DISPLAY_LABELS.get(row["scenario"], row["scenario"]),
            (row["curtailed_increment_gwh"], row["avoided_offer_cost_bcop"]),
            xytext=(5, 5),
            textcoords="offset points",
        )
    axes[2].set_title("Which low-reservoir portfolio wastes less?")
    axes[2].set_xlabel("Curtailed increment (GWh)")
    axes[2].set_ylabel("Avoided offer cost (BCOP)")
    axes[2].grid(True)

    for axis in axes:
        axis.set_facecolor(style["panel_bg"])

    export_png_pdf(fig, output_base)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    ensure_dirs()

    panel = pd.read_csv(args.panel_path, parse_dates=["date"])
    scenario_frames = [run_scenario(panel, scenario) for scenario in SCENARIOS]
    all_results = pd.concat(scenario_frames, ignore_index=True)

    output_panel = PROCESSED_DIR / "counterfactual_renewable_displacement_daily.csv"
    all_results.to_csv(output_panel, index=False)

    summary = build_summary(all_results)
    scope_summary = build_scope_summary(all_results)
    summary.to_csv(TABLES_DIR / "counterfactual_renewable_summary.csv", index=False)
    scope_summary.to_csv(TABLES_DIR / "counterfactual_renewable_scope_summary.csv", index=False)

    render_figure(
        summary,
        scope_summary,
        FIGURES_DIR / "counterfactual_renewable_displacement",
    )

    best_all = (
        summary.loc[summary["scenario"].ne("baseline")]
        .sort_values("avoided_offer_cost_bcop", ascending=False)
        .iloc[0]
    )
    best_low = (
        scope_summary.loc[
            scope_summary["scope"].eq("low_reservoir") & scope_summary["scenario"].ne("baseline")
        ]
        .sort_values("avoided_offer_cost_bcop", ascending=False)
        .iloc[0]
    )

    result_summary = {
        "panel_start": panel["date"].min().strftime("%Y-%m-%d"),
        "panel_end": panel["date"].max().strftime("%Y-%m-%d"),
        "best_all_days_scenario": best_all["scenario"],
        "best_all_days_avoided_offer_cost_bcop": round(float(best_all["avoided_offer_cost_bcop"]), 2),
        "best_all_days_displaced_central_gas_gwh": round(float(best_all["displaced_central_gas_gwh"]), 2),
        "best_low_reservoir_scenario": best_low["scenario"],
        "best_low_reservoir_avoided_offer_cost_bcop": round(float(best_low["avoided_offer_cost_bcop"]), 2),
        "best_low_reservoir_displaced_central_gas_gwh": round(float(best_low["displaced_central_gas_gwh"]), 2),
    }
    (TABLES_DIR / "counterfactual_renewable_summary.json").write_text(
        json.dumps(result_summary, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote {output_panel}")
    print(f"Wrote {TABLES_DIR / 'counterfactual_renewable_summary.csv'}")
    print(f"Wrote {TABLES_DIR / 'counterfactual_renewable_scope_summary.csv'}")
    print(f"Wrote {TABLES_DIR / 'counterfactual_renewable_summary.json'}")
    print(f"Wrote {FIGURES_DIR / 'counterfactual_renewable_displacement.png'}")
    print(f"Wrote {FIGURES_DIR / 'counterfactual_renewable_displacement.pdf'}")
    print(json.dumps(result_summary, indent=2))


if __name__ == "__main__":
    main()
