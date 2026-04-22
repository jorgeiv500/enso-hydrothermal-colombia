from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from enso_hydro_colombia import (
    XMClient,
    apply_paper_style,
    export_png_pdf,
    load_plot_style,
    mm_to_inch,
)
RAW_XM_DIR = ROOT / "data" / "raw" / "xm"
INTERIM_XM_DIR = ROOT / "data" / "interim" / "xm"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures"
TABLES_DIR = ROOT / "outputs" / "tables"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a daily central-gas cost proxy panel using official XM metrics."
    )
    parser.add_argument(
        "--panel-path",
        default=str(PROCESSED_DIR / "hydrothermal_enso_gas_panel_daily.csv"),
    )
    parser.add_argument(
        "--resource-catalog-path",
        default=str(RAW_XM_DIR / "listado_recursos.csv"),
    )
    parser.add_argument(
        "--gas-hourly-path",
        default=str(INTERIM_XM_DIR / "gas_hourly_long.csv.gz"),
    )
    return parser.parse_args()


def ensure_dirs() -> None:
    for path in [INTERIM_XM_DIR, PROCESSED_DIR, FIGURES_DIR, TABLES_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def melt_hourly_metric(frame: pd.DataFrame, value_name: str) -> pd.DataFrame:
    hour_cols = sorted(column for column in frame.columns if column.startswith("Hour"))
    id_cols = [column for column in frame.columns if column not in hour_cols]
    long = frame.melt(
        id_vars=id_cols,
        value_vars=hour_cols,
        var_name="hour_label",
        value_name=value_name,
    )
    long["hour"] = long["hour_label"].str.replace("Hour", "", regex=False).astype(int)
    long["date"] = pd.to_datetime(long["date"])
    long[value_name] = pd.to_numeric(long[value_name], errors="coerce").fillna(0.0)
    return long


def fetch_daily_series(
    client: XMClient,
    metric_id: str,
    start_date: str,
    end_date: str,
    column_name: str,
) -> pd.DataFrame:
    frame = client.fetch_series(metric_id, start_date, end_date, entity="Sistema")
    frame["date"] = pd.to_datetime(frame["date"])
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    return frame[["date", "value"]].rename(columns={"value": column_name})


def render_figure(panel: pd.DataFrame, output_base: Path) -> None:
    style = apply_paper_style(load_plot_style())
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(mm_to_inch(style["double_column_mm"]), 6.4),
        constrained_layout=True,
    )
    axes = axes.ravel()

    hydro_lines = [
        axes[0].plot(panel["date"], panel["reservoir_pct"], label="Reservoirs (%)", lw=2.0, color=style["ink"])[0],
        axes[0].plot(
            panel["date"],
            panel["inflows_pct_hist"],
            label="Inflows (% of historical mean)",
            lw=1.6,
            color=style["accent_blue"],
        )[0],
    ]
    axes[0].axhline(40, color=style["border"], ls="--", lw=0.9)
    axes[0].set_ylabel("%")
    axes[0].set_title("Does low hydrology precede higher gas exposure?")

    gas_line = axes[1].plot(
        panel["date"],
        panel["central_gas_share_pct"],
        label="Central gas share",
        lw=2.0,
        color=style["accent_plum"],
    )[0]
    ax1b = axes[1].twinx()
    startup_bars = ax1b.bar(
        panel["date"],
        panel["central_gas_startup_count"],
        width=1.0,
        alpha=0.18,
        color=style["ink"],
        label="Central-gas daily startups",
    )
    axes[1].set_ylabel("% of generation")
    ax1b.set_ylabel("Startups")
    axes[1].set_title("Is higher gas use the same as more startups?")

    cost_lines = [
        axes[2].plot(
            panel["date"],
            panel["central_gas_offer_cost_bcop"],
            label="Central-gas offer cost proxy",
            lw=2.0,
            color=style["accent_terracotta"],
        )[0],
    ]
    ax2b = axes[2].twinx()
    startup_cost_line = ax2b.plot(
        panel["date"],
        panel["system_startup_purchase_bcop"],
        label="System startup/shutdown purchases",
        lw=1.4,
        color=style["accent_ocre"],
    )[0]
    axes[2].set_ylabel("BCOP")
    ax2b.set_ylabel("BCOP")
    axes[2].set_title("Which cost signal rises under hydro stress?")

    low_group = panel.loc[panel["low_reservoir_flag"]].copy()
    high_group = panel.loc[~panel["low_reservoir_flag"]].copy()
    ratio_map = {
        "Offer cost": low_group["central_gas_offer_cost_bcop"].mean() / high_group["central_gas_offer_cost_bcop"].mean(),
        "Startup purchases": low_group["system_startup_purchase_mcop"].mean() / high_group["system_startup_purchase_mcop"].mean(),
        "Fuel intensity": low_group["central_gas_mmbtu_per_mwh"].mean() / high_group["central_gas_mmbtu_per_mwh"].mean(),
    }
    metric_labels = list(ratio_map.keys())
    metric_values = list(ratio_map.values())
    metric_colors = [style["accent_terracotta"], style["accent_ocre"], style["accent_green"]]
    axes[3].barh(metric_labels, metric_values, color=metric_colors)
    axes[3].axvline(1.0, color=style["border"], ls="--", lw=0.9)
    axes[3].set_xlabel("Low-reservoir mean / high-reservoir mean")
    axes[3].set_title("How different are low-reservoir days?")

    for axis in axes:
        axis.set_xlim(panel["date"].min(), panel["date"].max()) if axis is not axes[3] else None
        if axis is not axes[3]:
            axis.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
            axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
            axis.tick_params(axis="x", rotation=40)
        axis.grid(True, axis="y")
        axis.set_facecolor(style["panel_bg"])

    handles = hydro_lines + [gas_line, startup_bars, *cost_lines, startup_cost_line]
    labels = [
        "Reservoirs (%)",
        "Inflows (% of historical mean)",
        "Central gas share",
        "Central-gas daily startups",
        "Central-gas offer cost proxy",
        "System startup/shutdown purchases",
    ]
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.03), ncol=3)

    export_png_pdf(fig, output_base)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    ensure_dirs()

    panel = pd.read_csv(args.panel_path, parse_dates=["date"])
    resource_catalog = pd.read_csv(args.resource_catalog_path)
    gas_hourly = pd.read_csv(args.gas_hourly_path, parse_dates=["date"])

    start_date = panel["date"].min().strftime("%Y-%m-%d")
    end_date = panel["date"].max().strftime("%Y-%m-%d")

    gas_lookup = (
        resource_catalog.loc[
            resource_catalog["EnerSource"].eq("GAS")
            & resource_catalog["Disp"].eq("DESPACHADO CENTRALMENTE")
        ]
        .copy()
        .drop_duplicates(subset=["Code"])
    )
    central_codes = set(gas_lookup["Code"])

    client = XMClient()
    offer_wide = client.fetch_series("PrecOferDesp", start_date, end_date, entity="Recurso")
    offer_wide.to_csv(INTERIM_XM_DIR / "prec_ofer_desp_recurso_hourly.csv.gz", index=False, compression="gzip")

    fuel_wide = client.fetch_series("ConsCombustibleMBTU", start_date, end_date, entity="Recurso")
    fuel_wide.to_csv(INTERIM_XM_DIR / "cons_combustible_recurso_hourly.csv.gz", index=False, compression="gzip")

    startup_purchase_daily = fetch_daily_series(
        client,
        "CompNetArranPara",
        start_date,
        end_date,
        "system_startup_purchase_cop",
    )
    startup_purchase_daily.to_csv(
        INTERIM_XM_DIR / "comp_net_arran_para_daily.csv.gz",
        index=False,
        compression="gzip",
    )

    offer_long = melt_hourly_metric(offer_wide, "offer_price_cop_kwh")
    offer_long = offer_long[offer_long["code"].isin(central_codes)].copy()

    fuel_long = melt_hourly_metric(fuel_wide, "fuel_mmbtu")
    fuel_long = fuel_long.rename(columns={"Name": "FuelName"})
    fuel_long = fuel_long[fuel_long["code"].isin(central_codes)].copy()
    fuel_long = (
        fuel_long.groupby(["date", "code", "hour"], as_index=False)["fuel_mmbtu"]
        .sum(min_count=1)
    )

    central_hourly = gas_hourly.loc[gas_hourly["is_central_gas"]].copy()
    central_hourly = central_hourly.merge(
        offer_long[["date", "code", "hour", "offer_price_cop_kwh"]],
        on=["date", "code", "hour"],
        how="left",
    )
    central_hourly = central_hourly.merge(
        fuel_long,
        on=["date", "code", "hour"],
        how="left",
    )
    central_hourly["offer_price_cop_kwh"] = central_hourly["offer_price_cop_kwh"].fillna(0.0)
    central_hourly["fuel_mmbtu"] = central_hourly["fuel_mmbtu"].fillna(0.0)
    central_hourly["offer_cost_cop"] = (
        central_hourly["generation_kwh"] * central_hourly["offer_price_cop_kwh"]
    )
    central_hourly["generation_mwh"] = central_hourly["generation_kwh"] / 1000.0

    central_hourly.to_csv(
        INTERIM_XM_DIR / "central_gas_cost_hourly_long.csv.gz",
        index=False,
        compression="gzip",
    )

    cost_daily = (
        central_hourly.groupby("date", as_index=False)
        .agg(
            central_gas_offer_cost_cop=("offer_cost_cop", "sum"),
            central_gas_offer_price_avg_cop_kwh=("offer_price_cop_kwh", "mean"),
            central_gas_fuel_mmbtu=("fuel_mmbtu", "sum"),
            central_gas_generation_mwh_cost_panel=("generation_mwh", "sum"),
            central_gas_hourly_records=("code", "count"),
        )
    )
    cost_daily["central_gas_offer_cost_bcop"] = cost_daily["central_gas_offer_cost_cop"] / 1e9
    cost_daily["central_gas_fuel_mmbtu_per_mwh"] = (
        cost_daily["central_gas_fuel_mmbtu"] / cost_daily["central_gas_generation_mwh_cost_panel"]
    )
    cost_daily["central_gas_mmbtu_per_mwh"] = cost_daily["central_gas_fuel_mmbtu_per_mwh"]

    startup_purchase_daily["system_startup_purchase_mcop"] = (
        startup_purchase_daily["system_startup_purchase_cop"] / 1e6
    )
    startup_purchase_daily["system_startup_purchase_bcop"] = (
        startup_purchase_daily["system_startup_purchase_cop"] / 1e9
    )

    output = panel.merge(cost_daily, on="date", how="left")
    output = output.merge(startup_purchase_daily, on="date", how="left")
    output["startup_purchase_per_central_gas_start_cop"] = (
        output["system_startup_purchase_cop"] / output["central_gas_startup_count"].replace(0, pd.NA)
    )
    output["central_gas_offer_cost_per_mwh_cop"] = (
        output["central_gas_offer_cost_cop"] / output["central_gas_generation_mwh_cost_panel"].replace(0, pd.NA)
    )
    output["low_reservoir_flag"] = output["reservoir_pct"] < 40

    output_path = PROCESSED_DIR / "hydrothermal_enso_gas_cost_panel_daily.csv"
    output.to_csv(output_path, index=False)

    scope_summary = (
        output.groupby("low_reservoir_flag", as_index=False)
        .agg(
            days=("date", "count"),
            mean_reservoir_pct=("reservoir_pct", "mean"),
            mean_central_gas_share_pct=("central_gas_share_pct", "mean"),
            mean_central_gas_startups=("central_gas_startup_count", "mean"),
            mean_central_gas_offer_cost_bcop=("central_gas_offer_cost_bcop", "mean"),
            mean_system_startup_purchase_mcop=("system_startup_purchase_mcop", "mean"),
            mean_central_gas_mmbtu_per_mwh=("central_gas_mmbtu_per_mwh", "mean"),
            mean_weighted_price_cop_kwh=("weighted_price_cop_kwh", "mean"),
        )
    )
    scope_summary.to_csv(TABLES_DIR / "gas_cost_scope_summary.csv", index=False)

    peak_cost_row = output.loc[output["central_gas_offer_cost_cop"].idxmax()]
    peak_startup_cost_row = output.loc[output["system_startup_purchase_cop"].idxmax()]

    summary = {
        "period_start": start_date,
        "period_end": end_date,
        "total_central_gas_offer_cost_bcop": round(float(output["central_gas_offer_cost_bcop"].sum()), 2),
        "total_system_startup_purchase_bcop": round(
            float(output["system_startup_purchase_cop"].sum() / 1e9),
            2,
        ),
        "mean_central_gas_offer_cost_bcop_low_reservoir": round(
            float(output.loc[output["low_reservoir_flag"], "central_gas_offer_cost_bcop"].mean()),
            3,
        ),
        "mean_central_gas_offer_cost_bcop_high_reservoir": round(
            float(output.loc[~output["low_reservoir_flag"], "central_gas_offer_cost_bcop"].mean()),
            3,
        ),
        "mean_system_startup_purchase_mcop_low_reservoir": round(
            float(output.loc[output["low_reservoir_flag"], "system_startup_purchase_mcop"].mean()),
            2,
        ),
        "mean_system_startup_purchase_mcop_high_reservoir": round(
            float(output.loc[~output["low_reservoir_flag"], "system_startup_purchase_mcop"].mean()),
            2,
        ),
        "mean_central_gas_mmbtu_per_mwh_low_reservoir": round(
            float(output.loc[output["low_reservoir_flag"], "central_gas_mmbtu_per_mwh"].mean()),
            3,
        ),
        "mean_central_gas_mmbtu_per_mwh_high_reservoir": round(
            float(output.loc[~output["low_reservoir_flag"], "central_gas_mmbtu_per_mwh"].mean()),
            3,
        ),
        "peak_central_gas_offer_cost_date": peak_cost_row["date"].strftime("%Y-%m-%d"),
        "peak_central_gas_offer_cost_bcop": round(float(peak_cost_row["central_gas_offer_cost_bcop"]), 3),
        "peak_system_startup_purchase_date": peak_startup_cost_row["date"].strftime("%Y-%m-%d"),
        "peak_system_startup_purchase_mcop": round(float(peak_startup_cost_row["system_startup_purchase_mcop"]), 3),
        "corr_reservoir_vs_central_gas_offer_cost": round(
            float(output["reservoir_pct"].corr(output["central_gas_offer_cost_bcop"])),
            3,
        ),
        "corr_central_gas_startups_vs_system_startup_purchase": round(
            float(output["central_gas_startup_count"].corr(output["system_startup_purchase_mcop"])),
            3,
        ),
    }
    (TABLES_DIR / "gas_cost_proxy_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    render_figure(output, FIGURES_DIR / "gas_cost_proxy_diagnostic")

    print(f"Wrote {INTERIM_XM_DIR / 'prec_ofer_desp_recurso_hourly.csv.gz'}")
    print(f"Wrote {INTERIM_XM_DIR / 'cons_combustible_recurso_hourly.csv.gz'}")
    print(f"Wrote {INTERIM_XM_DIR / 'comp_net_arran_para_daily.csv.gz'}")
    print(f"Wrote {INTERIM_XM_DIR / 'central_gas_cost_hourly_long.csv.gz'}")
    print(f"Wrote {output_path}")
    print(f"Wrote {TABLES_DIR / 'gas_cost_scope_summary.csv'}")
    print(f"Wrote {TABLES_DIR / 'gas_cost_proxy_summary.json'}")
    print(f"Wrote {FIGURES_DIR / 'gas_cost_proxy_diagnostic.png'}")
    print(f"Wrote {FIGURES_DIR / 'gas_cost_proxy_diagnostic.pdf'}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
