from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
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
RAW_DIR = ROOT / "data" / "raw" / "xm"
INTERIM_DIR = ROOT / "data" / "interim" / "xm"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures"
TABLES_DIR = ROOT / "outputs" / "tables"


def parse_args() -> argparse.Namespace:
    default_end = date.today()
    default_start = date(2024, 1, 1)
    parser = argparse.ArgumentParser(
        description="Build a first daily hydrothermal diagnostic from official XM data."
    )
    parser.add_argument("--start-date", default=default_start.isoformat())
    parser.add_argument("--end-date", default=default_end.isoformat())
    return parser.parse_args()


def ensure_dirs() -> None:
    for path in [RAW_DIR, INTERIM_DIR, PROCESSED_DIR, FIGURES_DIR, TABLES_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def hourly_to_daily_total(frame: pd.DataFrame, value_name: str) -> pd.DataFrame:
    hour_cols = sorted(column for column in frame.columns if column.startswith("Hour"))
    hourly = frame.copy()
    hourly["date"] = pd.to_datetime(hourly["date"])
    for column in hour_cols:
        hourly[column] = pd.to_numeric(hourly[column], errors="coerce")
    hourly[value_name] = hourly[hour_cols].sum(axis=1, min_count=1)
    return hourly


def fetch_daily_value(
    client: XMClient,
    metric_id: str,
    start_date: str,
    end_date: str,
    entity: str = "Sistema",
    column_name: str | None = None,
    multiplier: float = 1.0,
) -> pd.DataFrame:
    frame = client.fetch_series(metric_id, start_date, end_date, entity=entity)
    if frame.empty:
        return pd.DataFrame(columns=["date", column_name or metric_id])

    series = frame.copy()
    series["date"] = pd.to_datetime(series["date"])
    series["value"] = pd.to_numeric(series["value"], errors="coerce") * multiplier
    series = (
        series.groupby("date", as_index=False)["value"]
        .sum(min_count=1)
        .rename(columns={"value": column_name or metric_id})
    )
    return series


def save_csv(frame: pd.DataFrame, path: Path) -> None:
    compression = "gzip" if path.suffix == ".gz" else None
    frame.to_csv(path, index=False, compression=compression)


def build_daily_generation_mix(
    generation_by_resource: pd.DataFrame,
    resource_catalog: pd.DataFrame,
) -> pd.DataFrame:
    resource_daily = hourly_to_daily_total(generation_by_resource, "daily_generation_kwh")
    lookup_columns = [
        column
        for column in [
            "Code",
            "Name",
            "Type",
            "Disp",
            "RecType",
            "CompanyCode",
            "EnerSource",
            "OperStartdate",
            "State",
        ]
        if column in resource_catalog.columns
    ]
    resource_lookup = resource_catalog[lookup_columns].drop_duplicates(subset=["Code"])
    merged = resource_daily.merge(
        resource_lookup,
        left_on="code",
        right_on="Code",
        how="left",
        validate="many_to_one",
    )

    outputs = []

    def total_for(mask: pd.Series, name: str) -> None:
        series = (
            merged.loc[mask]
            .groupby("date")["daily_generation_kwh"]
            .sum(min_count=1)
            .rename(name)
        )
        outputs.append(series)

    total_for(pd.Series(True, index=merged.index), "resource_generation_kwh")
    total_for(merged["Type"].eq("TERMICA"), "thermal_generation_kwh")
    total_for(merged["EnerSource"].eq("GAS"), "gas_generation_kwh")
    total_for(merged["Type"].eq("HIDRAULICA"), "hydro_generation_kwh")
    total_for(merged["Type"].eq("SOLAR"), "solar_generation_kwh")
    total_for(merged["Type"].eq("EOLICA"), "wind_generation_kwh")
    total_for(merged["Type"].eq("COGENERADOR"), "cogen_generation_kwh")

    return pd.concat(outputs, axis=1).reset_index()


def render_figure(diagnostic: pd.DataFrame, output_base: Path) -> None:
    style = apply_paper_style(load_plot_style())
    dates = diagnostic["date"]
    fig, axes = plt.subplots(
        1,
        3,
        figsize=(mm_to_inch(style["double_column_mm"]), 3.8),
        constrained_layout=True,
    )

    hydrology_lines = [
        axes[0].plot(dates, diagnostic["reservoir_pct"], lw=2.0, color=style["ink"], label="Reservoirs (%)")[0],
        axes[0].plot(
            dates,
            diagnostic["inflows_pct_hist"],
            lw=1.6,
            color=style["accent_blue"],
            label="Inflows (% of historical mean)",
        )[0],
    ]
    axes[0].axhline(50, color=style["border"], ls="--", lw=0.9)
    axes[0].axhline(100, color=style["muted_ink"], ls=":", lw=0.9)
    axes[0].set_title("Is hydrology simultaneously under stress?")
    axes[0].set_ylabel("%")

    mix_lines = [
        axes[1].plot(dates, diagnostic["hydro_share_pct"], lw=2.0, color=style["accent_blue"], label="Hydro share")[0],
        axes[1].plot(
            dates,
            diagnostic["thermal_share_pct"],
            lw=1.6,
            color=style["accent_terracotta"],
            label="Thermal share",
        )[0],
        axes[1].plot(
            dates,
            diagnostic["gas_share_pct"],
            lw=1.4,
            color=style["accent_plum"],
            label="Gas share",
        )[0],
    ]
    axes[1].set_title("Does gas rise when hydro weakens?")
    axes[1].set_ylabel("% of generation")

    price_lines = [
        axes[2].plot(
            dates,
            diagnostic["weighted_price_cop_kwh"],
            lw=2.0,
            color=style["ink"],
            label="Weighted spot price",
        )[0],
        axes[2].plot(
            dates,
            diagnostic["scarcity_price_cop_kwh"],
            lw=1.6,
            color=style["accent_ocre"],
            label="Scarcity price",
        )[0],
        axes[2].plot(
            dates,
            diagnostic["scarcity_activation_price_cop_kwh"],
            lw=1.2,
            color=style["accent_green"],
            label="Scarcity activation price",
        )[0],
    ]
    axes[2].set_title("When does market stress breach scarcity?")
    axes[2].set_ylabel("COP/kWh")

    for axis in axes:
        axis.set_xlim(dates.min(), dates.max())
        axis.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
        axis.tick_params(axis="x", rotation=40)
        axis.grid(True, axis="y")

    axes[0].set_xlabel("Date")
    axes[1].set_xlabel("Date")
    axes[2].set_xlabel("Date")

    handles = hydrology_lines + mix_lines + price_lines
    labels = [handle.get_label() for handle in handles]
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.08), ncol=4)

    export_png_pdf(fig, output_base)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    ensure_dirs()
    client = XMClient()

    start_date = args.start_date
    end_date = args.end_date
    stamp = f"{start_date}_to_{end_date}"

    resource_catalog = client.fetch_list("ListadoRecursos", entity="Sistema")
    save_csv(resource_catalog, RAW_DIR / "listado_recursos.csv")

    metric_catalog = client.fetch_metric_catalog()
    save_csv(metric_catalog, RAW_DIR / "listado_metricas.csv")

    generation_system = client.fetch_series("Gene", start_date, end_date, entity="Sistema")
    generation_resource = client.fetch_series("Gene", start_date, end_date, entity="Recurso")
    demand_system = client.fetch_series("DemaReal", start_date, end_date, entity="Sistema")

    save_csv(generation_system, INTERIM_DIR / f"gene_sistema_hourly_{stamp}.csv.gz")
    save_csv(generation_resource, INTERIM_DIR / f"gene_recurso_hourly_{stamp}.csv.gz")
    save_csv(demand_system, INTERIM_DIR / f"dema_real_hourly_{stamp}.csv.gz")

    generation_system_daily = (
        hourly_to_daily_total(generation_system, "system_generation_kwh")
        .groupby("date", as_index=False)["system_generation_kwh"]
        .sum(min_count=1)
    )
    demand_daily = (
        hourly_to_daily_total(demand_system, "demand_kwh")
        .groupby("date", as_index=False)["demand_kwh"]
        .sum(min_count=1)
    )
    mix_daily = build_daily_generation_mix(generation_resource, resource_catalog)

    reservoir_daily = fetch_daily_value(
        client,
        "PorcVoluUtilDiar",
        start_date,
        end_date,
        column_name="reservoir_pct",
        multiplier=100.0,
    )
    inflows_daily = fetch_daily_value(
        client,
        "PorcApor",
        start_date,
        end_date,
        column_name="inflows_pct_hist",
        multiplier=100.0,
    )
    weighted_price_daily = fetch_daily_value(
        client,
        "PPPrecBolsNaci",
        start_date,
        end_date,
        column_name="weighted_price_cop_kwh",
    )
    scarcity_daily = fetch_daily_value(
        client,
        "PrecEsca",
        start_date,
        end_date,
        column_name="scarcity_price_cop_kwh",
    )
    scarcity_activation_daily = fetch_daily_value(
        client,
        "PrecEscaAct",
        start_date,
        end_date,
        column_name="scarcity_activation_price_cop_kwh",
    )

    for name, frame in [
        ("porc_volu_util_diar", reservoir_daily),
        ("porc_apor", inflows_daily),
        ("pp_prec_bols_naci", weighted_price_daily),
        ("prec_esca", scarcity_daily),
        ("prec_esca_act", scarcity_activation_daily),
    ]:
        save_csv(frame, INTERIM_DIR / f"{name}_daily_{stamp}.csv.gz")

    diagnostic = generation_system_daily.merge(mix_daily, on="date", how="left")
    diagnostic = diagnostic.merge(demand_daily, on="date", how="left")
    diagnostic = diagnostic.merge(reservoir_daily, on="date", how="left")
    diagnostic = diagnostic.merge(inflows_daily, on="date", how="left")
    diagnostic = diagnostic.merge(weighted_price_daily, on="date", how="left")
    diagnostic = diagnostic.merge(scarcity_daily, on="date", how="left")
    diagnostic = diagnostic.merge(scarcity_activation_daily, on="date", how="left")
    diagnostic = diagnostic.sort_values("date").reset_index(drop=True)

    share_columns = [
        ("gas_generation_kwh", "gas_share_pct"),
        ("thermal_generation_kwh", "thermal_share_pct"),
        ("hydro_generation_kwh", "hydro_share_pct"),
        ("solar_generation_kwh", "solar_share_pct"),
        ("wind_generation_kwh", "wind_share_pct"),
    ]
    for numerator, target in share_columns:
        diagnostic[target] = 100 * diagnostic[numerator] / diagnostic["system_generation_kwh"]

    diagnostic["price_above_scarcity_flag"] = (
        diagnostic["weighted_price_cop_kwh"] > diagnostic["scarcity_price_cop_kwh"]
    )
    diagnostic["hydro_stress_flag"] = (
        (diagnostic["reservoir_pct"] < 50) | (diagnostic["inflows_pct_hist"] < 100)
    )
    diagnostic["date"] = diagnostic["date"].dt.strftime("%Y-%m-%d")

    processed_path = PROCESSED_DIR / "hydrothermal_diagnostic_daily.csv"
    diagnostic.to_csv(processed_path, index=False)

    figure_base = FIGURES_DIR / "hydrothermal_diagnostic_daily"
    render_figure(pd.read_csv(processed_path, parse_dates=["date"]), figure_base)

    summary = {
        "start_date": start_date,
        "end_date": end_date,
        "n_days": int(len(diagnostic)),
        "latest_reservoir_pct": round(float(diagnostic["reservoir_pct"].dropna().iloc[-1]), 2),
        "min_reservoir_pct": round(float(diagnostic["reservoir_pct"].min()), 2),
        "latest_inflows_pct_hist": round(float(diagnostic["inflows_pct_hist"].dropna().iloc[-1]), 2),
        "peak_gas_share_pct": round(float(diagnostic["gas_share_pct"].max()), 2),
        "peak_thermal_share_pct": round(float(diagnostic["thermal_share_pct"].max()), 2),
        "mean_weighted_price_cop_kwh": round(float(diagnostic["weighted_price_cop_kwh"].mean()), 2),
        "days_price_above_scarcity": int(diagnostic["price_above_scarcity_flag"].sum()),
        "days_hydro_stress_flag": int(diagnostic["hydro_stress_flag"].sum()),
        "corr_reservoir_vs_gas_share": round(
            float(
                pd.to_numeric(diagnostic["reservoir_pct"], errors="coerce").corr(
                    pd.to_numeric(diagnostic["gas_share_pct"], errors="coerce")
                )
            ),
            3,
        ),
        "corr_inflows_vs_gas_share": round(
            float(
                pd.to_numeric(diagnostic["inflows_pct_hist"], errors="coerce").corr(
                    pd.to_numeric(diagnostic["gas_share_pct"], errors="coerce")
                )
            ),
            3,
        ),
    }

    summary_path = TABLES_DIR / "hydrothermal_diagnostic_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote {processed_path}")
    print(f"Wrote {figure_base.with_suffix('.png')}")
    print(f"Wrote {figure_base.with_suffix('.pdf')}")
    print(f"Wrote {summary_path}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
