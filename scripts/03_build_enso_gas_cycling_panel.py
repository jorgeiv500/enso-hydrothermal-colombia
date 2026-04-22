from __future__ import annotations

import argparse
import json
import sys
from io import StringIO
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from enso_hydro_colombia import apply_paper_style, export_png_pdf, load_plot_style, mm_to_inch

RAW_XM_DIR = ROOT / "data" / "raw" / "xm"
INTERIM_XM_DIR = ROOT / "data" / "interim" / "xm"
EXTERNAL_DIR = ROOT / "data" / "external" / "noaa"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures"
TABLES_DIR = ROOT / "outputs" / "tables"
ONI_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php"
ONLINE_THRESHOLD_KWH = 1000.0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Join NOAA ONI and gas-cycling metrics to the daily hydrothermal panel."
    )
    parser.add_argument(
        "--diagnostic-path",
        default=str(PROCESSED_DIR / "hydrothermal_diagnostic_daily.csv"),
    )
    parser.add_argument(
        "--resource-catalog-path",
        default=str(RAW_XM_DIR / "listado_recursos.csv"),
    )
    parser.add_argument(
        "--generation-resource-path",
        default=None,
        help="Optional explicit gene_recurso hourly file. Defaults to latest by mtime.",
    )
    return parser.parse_args()


def ensure_dirs() -> None:
    for path in [EXTERNAL_DIR, PROCESSED_DIR, FIGURES_DIR, TABLES_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def pick_latest(pattern: str) -> Path:
    matches = sorted(INTERIM_XM_DIR.glob(pattern), key=lambda item: item.stat().st_mtime)
    if not matches:
        raise FileNotFoundError(f"No file matched pattern {pattern!r} in {INTERIM_XM_DIR}")
    return matches[-1]


def classify_threshold_phase(value: float) -> str:
    if pd.isna(value):
        return "unknown"
    if value >= 0.5:
        return "el_nino_threshold"
    if value <= -0.5:
        return "la_nina_threshold"
    return "neutral_threshold"


def mark_event_phase(monthly: pd.DataFrame) -> pd.DataFrame:
    phase = monthly.copy()
    phase["oni_sign"] = 0
    phase.loc[phase["oni_value"] >= 0.5, "oni_sign"] = 1
    phase.loc[phase["oni_value"] <= -0.5, "oni_sign"] = -1
    phase["run_id"] = (phase["oni_sign"] != phase["oni_sign"].shift()).cumsum()
    phase["run_length"] = phase.groupby("run_id")["oni_sign"].transform("size")
    phase["oni_event_phase"] = "neutral_event"
    phase.loc[
        (phase["oni_sign"] == 1) & (phase["run_length"] >= 5),
        "oni_event_phase",
    ] = "el_nino_event"
    phase.loc[
        (phase["oni_sign"] == -1) & (phase["run_length"] >= 5),
        "oni_event_phase",
    ] = "la_nina_event"
    return phase


def fetch_oni_monthly() -> pd.DataFrame:
    try:
        response = requests.get(
            ONI_URL,
            timeout=(10, 60),
            headers={"User-Agent": "enso-hydro-colombia/0.1 (+research pipeline)"},
        )
        response.raise_for_status()
        tables = pd.read_html(StringIO(response.text))
        raw = tables[8].copy()
        raw.columns = raw.iloc[0]
        raw = raw.iloc[1:].reset_index(drop=True)
    except Exception:
        cached_path = EXTERNAL_DIR / "oni_monthly.csv"
        if cached_path.exists():
            cached = pd.read_csv(cached_path, parse_dates=["date"])
            return cached
        raise

    season_to_month = {
        "DJF": 1,
        "JFM": 2,
        "FMA": 3,
        "MAM": 4,
        "AMJ": 5,
        "MJJ": 6,
        "JJA": 7,
        "JAS": 8,
        "ASO": 9,
        "SON": 10,
        "OND": 11,
        "NDJ": 12,
    }

    monthly = raw.melt(id_vars="Year", var_name="oni_season", value_name="oni_value")
    monthly["Year"] = pd.to_numeric(monthly["Year"], errors="coerce").astype("Int64")
    monthly["oni_value"] = pd.to_numeric(monthly["oni_value"], errors="coerce")
    monthly["month"] = monthly["oni_season"].map(season_to_month)
    monthly = monthly.dropna(subset=["Year", "month", "oni_value"]).copy()
    monthly["date"] = pd.to_datetime(
        {
            "year": monthly["Year"].astype(int),
            "month": monthly["month"].astype(int),
            "day": 1,
        }
    )
    monthly = monthly.sort_values("date").reset_index(drop=True)
    monthly["oni_threshold_phase"] = monthly["oni_value"].map(classify_threshold_phase)
    monthly = mark_event_phase(monthly)
    return monthly[
        [
            "date",
            "Year",
            "month",
            "oni_season",
            "oni_value",
            "oni_threshold_phase",
            "oni_event_phase",
        ]
    ].copy()


def melt_gas_hourly(
    generation_resource: pd.DataFrame,
    gas_catalog: pd.DataFrame,
) -> pd.DataFrame:
    hour_cols = sorted(column for column in generation_resource.columns if column.startswith("Hour"))
    gas_codes = set(gas_catalog["Code"])
    wide = generation_resource[generation_resource["code"].isin(gas_codes)].copy()
    wide["date"] = pd.to_datetime(wide["date"])
    lookup_columns = [
        column
        for column in ["Code", "Name", "Type", "Disp", "RecType", "EnerSource"]
        if column in gas_catalog.columns
    ]
    gas_lookup = gas_catalog[lookup_columns].drop_duplicates(subset=["Code"])
    wide = wide.merge(
        gas_lookup,
        left_on="code",
        right_on="Code",
        how="left",
        validate="many_to_one",
    )

    long = wide.melt(
        id_vars=["date", "code", "Name", "Type", "Disp", "RecType", "EnerSource"],
        value_vars=hour_cols,
        var_name="hour_label",
        value_name="generation_kwh",
    )
    long["generation_kwh"] = pd.to_numeric(long["generation_kwh"], errors="coerce").fillna(0.0)
    long["hour"] = long["hour_label"].str.replace("Hour", "", regex=False).astype(int)
    long["is_online"] = long["generation_kwh"] > ONLINE_THRESHOLD_KWH
    long["is_central_gas"] = long["Disp"].eq("DESPACHADO CENTRALMENTE") & long["Type"].eq("TERMICA")
    long = long.sort_values(["code", "date", "hour"]).reset_index(drop=True)
    long["has_prev"] = long.groupby("code").cumcount() > 0
    long["prev_online"] = long.groupby("code")["is_online"].shift(fill_value=False)
    long["startup"] = long["has_prev"] & long["is_online"] & ~long["prev_online"]
    long["shutdown"] = long["has_prev"] & ~long["is_online"] & long["prev_online"]
    return long


def aggregate_gas_scope(hourly: pd.DataFrame, central_only: bool = False) -> pd.DataFrame:
    frame = hourly[hourly["is_central_gas"]].copy() if central_only else hourly.copy()
    prefix = "central_gas" if central_only else "all_gas"
    if frame.empty:
        return pd.DataFrame(columns=["date"])

    date_level = frame.groupby("date", as_index=False).agg(
        **{
            f"{prefix}_generation_kwh": ("generation_kwh", "sum"),
            f"{prefix}_startup_count": ("startup", "sum"),
            f"{prefix}_shutdown_count": ("shutdown", "sum"),
            f"{prefix}_online_resource_hours": ("is_online", "sum"),
        }
    )
    active_resources = (
        frame.loc[frame["is_online"]]
        .groupby("date")["code"]
        .nunique()
        .rename(f"{prefix}_active_resources")
        .reset_index()
    )
    return date_level.merge(active_resources, on="date", how="left")


def build_resource_summary(hourly: pd.DataFrame) -> pd.DataFrame:
    return (
        hourly.groupby(["code", "Name", "Disp", "RecType"], as_index=False)
        .agg(
            generation_kwh=("generation_kwh", "sum"),
            startup_count=("startup", "sum"),
            shutdown_count=("shutdown", "sum"),
            online_resource_hours=("is_online", "sum"),
        )
        .sort_values(["startup_count", "generation_kwh"], ascending=[False, False])
    )


def build_phase_summary(panel: pd.DataFrame) -> pd.DataFrame:
    summary = (
        panel.groupby("oni_event_phase", dropna=False, as_index=False)
        .agg(
            days=("date", "count"),
            mean_oni_value=("oni_value", "mean"),
            mean_reservoir_pct=("reservoir_pct", "mean"),
            mean_inflows_pct_hist=("inflows_pct_hist", "mean"),
            mean_gas_share_pct=("gas_share_pct", "mean"),
            mean_central_gas_share_pct=("central_gas_share_pct", "mean"),
            mean_weighted_price_cop_kwh=("weighted_price_cop_kwh", "mean"),
            mean_central_gas_startups=("central_gas_startup_count", "mean"),
            scarcity_days=("price_above_scarcity_flag", "sum"),
        )
        .sort_values("oni_event_phase")
    )
    return summary


def render_figure(panel: pd.DataFrame, oni_monthly: pd.DataFrame, output_base: Path) -> None:
    style = apply_paper_style(load_plot_style())
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(mm_to_inch(style["double_column_mm"]), 6.6),
        constrained_layout=True,
    )
    axes = axes.ravel()
    panel_start = panel["date"].min()
    panel_end = panel["date"].max()
    oni_plot = oni_monthly.loc[
        (oni_monthly["date"] >= panel_start - pd.offsets.MonthBegin(1))
        & (oni_monthly["date"] <= panel_end + pd.offsets.MonthBegin(1))
    ].copy()

    oni_line = axes[0].plot(
        oni_plot["date"],
        oni_plot["oni_value"],
        color=style["accent_plum"],
        lw=1.9,
        label="ONI",
    )[0]
    axes[0].axhline(0.5, color=style["accent_terracotta"], ls="--", lw=0.9)
    axes[0].axhline(-0.5, color=style["accent_blue"], ls="--", lw=0.9)
    axes[0].fill_between(
        oni_plot["date"],
        0,
        oni_plot["oni_value"],
        where=oni_plot["oni_value"] >= 0,
        color=style["accent_terracotta"],
        alpha=0.35,
    )
    axes[0].fill_between(
        oni_plot["date"],
        0,
        oni_plot["oni_value"],
        where=oni_plot["oni_value"] <= 0,
        color=style["accent_blue"],
        alpha=0.35,
    )
    axes[0].set_ylabel("ONI")
    axes[0].set_title("When does ENSO move into El Niño territory?")

    hydro_lines = [
        axes[1].plot(
            panel["date"],
            panel["reservoir_pct"],
            label="Reservoirs (%)",
            lw=2.0,
            color=style["ink"],
        )[0],
        axes[1].plot(
            panel["date"],
            panel["inflows_pct_hist"],
            label="Inflows (% of historical mean)",
            lw=1.6,
            color=style["accent_blue"],
        )[0],
    ]
    axes[1].axhline(40, color=style["border"], ls="--", lw=0.9)
    axes[1].axhline(80, color=style["muted_ink"], ls=":", lw=0.9)
    axes[1].set_ylabel("%")
    axes[1].set_title("Does El Niño coincide with weaker hydrology?")

    gas_lines = [
        axes[2].plot(
            panel["date"],
            panel["gas_share_pct"],
            label="All gas share",
            lw=1.7,
            color=style["accent_terracotta"],
        )[0],
        axes[2].plot(
            panel["date"],
            panel["central_gas_share_pct"],
            label="Central gas share",
            lw=2.0,
            color=style["accent_plum"],
        )[0],
    ]
    ax2b = axes[2].twinx()
    startup_bars = ax2b.bar(
        panel["date"],
        panel["central_gas_startup_count"],
        width=1.0,
        alpha=0.18,
        color=style["ink"],
        label="Central-gas daily startups",
    )
    axes[2].set_ylabel("% of generation")
    ax2b.set_ylabel("Startups")
    axes[2].set_title("Does gas rise while startup intensity stays contained?")

    price_lines = [
        axes[3].plot(
            panel["date"],
            panel["weighted_price_cop_kwh"],
            label="Weighted spot price",
            lw=2.0,
            color=style["ink"],
        )[0],
        axes[3].plot(
            panel["date"],
            panel["scarcity_price_cop_kwh"],
            label="Scarcity price",
            lw=1.6,
            color=style["accent_ocre"],
        )[0],
        axes[3].plot(
            panel["date"],
            panel["scarcity_activation_price_cop_kwh"],
            label="Scarcity activation price",
            lw=1.4,
            color=style["accent_green"],
        )[0],
    ]
    axes[3].set_ylabel("COP/kWh")
    axes[3].set_title("How often does price pressure exceed scarcity?")

    for axis in axes:
        axis.set_xlim(panel_start, panel_end)
        axis.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
        axis.tick_params(axis="x", rotation=40)
        axis.grid(True, axis="y")
        axis.set_facecolor(style["panel_bg"])

    handles = [oni_line] + hydro_lines + gas_lines + price_lines + [startup_bars]
    labels = [handle.get_label() if hasattr(handle, "get_label") else "Central-gas daily startups" for handle in handles[:-1]]
    labels.append("Central-gas daily startups")
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=4)

    export_png_pdf(fig, output_base)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    ensure_dirs()

    diagnostic = pd.read_csv(args.diagnostic_path, parse_dates=["date"])
    resource_catalog = pd.read_csv(args.resource_catalog_path)
    generation_path = (
        Path(args.generation_resource_path)
        if args.generation_resource_path
        else pick_latest("gene_recurso_hourly_*.csv.gz")
    )
    generation_resource = pd.read_csv(generation_path)

    oni_monthly = fetch_oni_monthly()
    oni_monthly.to_csv(EXTERNAL_DIR / "oni_monthly.csv", index=False)

    gas_catalog = (
        resource_catalog.loc[resource_catalog["EnerSource"].eq("GAS")]
        .copy()
        .drop_duplicates(subset=["Code"])
    )
    gas_hourly = melt_gas_hourly(generation_resource, gas_catalog)
    gas_hourly.to_csv(INTERIM_XM_DIR / "gas_hourly_long.csv.gz", index=False, compression="gzip")

    all_gas_daily = aggregate_gas_scope(gas_hourly, central_only=False)
    central_gas_daily = aggregate_gas_scope(gas_hourly, central_only=True)
    resource_summary = build_resource_summary(gas_hourly.loc[gas_hourly["is_central_gas"]].copy())

    panel = diagnostic.merge(all_gas_daily, on="date", how="left")
    panel = panel.merge(central_gas_daily, on="date", how="left")
    panel["year_month"] = panel["date"].dt.to_period("M")
    oni_join = oni_monthly.copy()
    oni_join["year_month"] = oni_join["date"].dt.to_period("M")
    oni_join = oni_join.drop(columns=["date"])
    panel = panel.merge(oni_join, on="year_month", how="left")

    fill_zero_columns = [
        "all_gas_generation_kwh",
        "all_gas_startup_count",
        "all_gas_shutdown_count",
        "all_gas_online_resource_hours",
        "all_gas_active_resources",
        "central_gas_generation_kwh",
        "central_gas_startup_count",
        "central_gas_shutdown_count",
        "central_gas_online_resource_hours",
        "central_gas_active_resources",
    ]
    for column in fill_zero_columns:
        if column in panel.columns:
            panel[column] = panel[column].fillna(0)

    panel["central_gas_share_pct"] = (
        100 * panel["central_gas_generation_kwh"] / panel["system_generation_kwh"]
    )
    panel["all_gas_share_pct_derived"] = (
        100 * panel["all_gas_generation_kwh"] / panel["system_generation_kwh"]
    )
    panel["central_gas_online_units_avg"] = panel["central_gas_online_resource_hours"] / 24.0
    panel["all_gas_online_units_avg"] = panel["all_gas_online_resource_hours"] / 24.0
    panel["low_reservoir_flag"] = panel["reservoir_pct"] < 40
    panel["very_low_reservoir_flag"] = panel["reservoir_pct"] < 35
    panel["low_inflows_flag"] = panel["inflows_pct_hist"] < 80

    output_panel_path = PROCESSED_DIR / "hydrothermal_enso_gas_panel_daily.csv"
    panel.to_csv(output_panel_path, index=False)
    resource_summary.to_csv(TABLES_DIR / "central_gas_resource_summary.csv", index=False)

    phase_summary = build_phase_summary(panel)
    phase_summary.to_csv(TABLES_DIR / "oni_phase_summary.csv", index=False)

    render_figure(
        panel,
        oni_monthly,
        FIGURES_DIR / "enso_gas_cycling_diagnostic",
    )

    peak_start_row = panel.loc[panel["central_gas_startup_count"].idxmax()]
    peak_share_row = panel.loc[panel["central_gas_share_pct"].idxmax()]
    summary = {
        "period_start": panel["date"].min().strftime("%Y-%m-%d"),
        "period_end": panel["date"].max().strftime("%Y-%m-%d"),
        "oni_source": ONI_URL,
        "online_threshold_kwh": ONLINE_THRESHOLD_KWH,
        "all_gas_total_startups": int(panel["all_gas_startup_count"].sum()),
        "central_gas_total_startups": int(panel["central_gas_startup_count"].sum()),
        "all_gas_total_shutdowns": int(panel["all_gas_shutdown_count"].sum()),
        "central_gas_total_shutdowns": int(panel["central_gas_shutdown_count"].sum()),
        "peak_central_gas_startups_date": peak_start_row["date"].strftime("%Y-%m-%d"),
        "peak_central_gas_startups_value": int(peak_start_row["central_gas_startup_count"]),
        "peak_central_gas_share_date": peak_share_row["date"].strftime("%Y-%m-%d"),
        "peak_central_gas_share_pct": round(float(peak_share_row["central_gas_share_pct"]), 2),
        "mean_central_gas_startups_low_reservoir": round(
            float(panel.loc[panel["low_reservoir_flag"], "central_gas_startup_count"].mean()),
            2,
        ),
        "mean_central_gas_startups_high_reservoir": round(
            float(panel.loc[~panel["low_reservoir_flag"], "central_gas_startup_count"].mean()),
            2,
        ),
        "mean_central_gas_share_low_reservoir": round(
            float(panel.loc[panel["low_reservoir_flag"], "central_gas_share_pct"].mean()),
            2,
        ),
        "mean_central_gas_share_high_reservoir": round(
            float(panel.loc[~panel["low_reservoir_flag"], "central_gas_share_pct"].mean()),
            2,
        ),
        "mean_central_gas_startups_el_nino_event": round(
            float(
                panel.loc[
                    panel["oni_event_phase"].eq("el_nino_event"),
                    "central_gas_startup_count",
                ].mean()
            ),
            2,
        ),
        "mean_central_gas_startups_neutral_event": round(
            float(
                panel.loc[
                    panel["oni_event_phase"].eq("neutral_event"),
                    "central_gas_startup_count",
                ].mean()
            ),
            2,
        ),
        "price_above_scarcity_days_el_nino_event": int(
            panel.loc[
                panel["oni_event_phase"].eq("el_nino_event"),
                "price_above_scarcity_flag",
            ].sum()
        ),
    }
    (TABLES_DIR / "gas_cycling_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print(f"Wrote {EXTERNAL_DIR / 'oni_monthly.csv'}")
    print(f"Wrote {INTERIM_XM_DIR / 'gas_hourly_long.csv.gz'}")
    print(f"Wrote {output_panel_path}")
    print(f"Wrote {TABLES_DIR / 'oni_phase_summary.csv'}")
    print(f"Wrote {TABLES_DIR / 'central_gas_resource_summary.csv'}")
    print(f"Wrote {TABLES_DIR / 'gas_cycling_summary.json'}")
    print(f"Wrote {FIGURES_DIR / 'enso_gas_cycling_diagnostic.png'}")
    print(f"Wrote {FIGURES_DIR / 'enso_gas_cycling_diagnostic.pdf'}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
