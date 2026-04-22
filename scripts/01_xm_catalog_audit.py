from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from enso_hydro_colombia import XMClient


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "xm_catalog"


def render_markdown(
    created_at: str,
    metrics: pd.DataFrame,
    resources: pd.DataFrame,
    embalses: pd.DataFrame,
) -> str:
    metric_counts = (
        metrics.groupby("Entity")["MetricId"].nunique().sort_values(ascending=False)
    )
    resource_types = resources["Type"].value_counts(dropna=False)
    energy_sources = resources["EnerSource"].value_counts(dropna=False).head(12)
    hydro_regions = embalses["HydroRegion"].value_counts(dropna=False)

    lines = [
        "# XM Catalog Audit",
        "",
        f"Generated at `{created_at}`.",
        "",
        "## Headline Counts",
        "",
        f"- Unique metric/entity pairs: `{metrics[['MetricId', 'Entity']].drop_duplicates().shape[0]}`",
        f"- Resources in official catalog: `{len(resources)}`",
        f"- Reservoirs in official catalog: `{len(embalses)}`",
        "",
        "## Metrics by Entity",
        "",
        "| Entity | Unique Metrics |",
        "|---|---:|",
    ]

    for entity, count in metric_counts.items():
        lines.append(f"| `{entity}` | {int(count)} |")

    lines.extend(
        [
            "",
            "## Resource Types",
            "",
            "| Type | Count |",
            "|---|---:|",
        ]
    )
    for value, count in resource_types.items():
        lines.append(f"| `{value}` | {int(count)} |")

    lines.extend(
        [
            "",
            "## Energy Sources",
            "",
            "| EnerSource | Count |",
            "|---|---:|",
        ]
    )
    for value, count in energy_sources.items():
        lines.append(f"| `{value}` | {int(count)} |")

    lines.extend(
        [
            "",
            "## Reservoir Hydro Regions",
            "",
            "| HydroRegion | Count |",
            "|---|---:|",
        ]
    )
    for value, count in hydro_regions.items():
        lines.append(f"| `{value}` | {int(count)} |")

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- This audit uses the official XM endpoint `https://servapibi.xm.com.co`.",
            "- `ListadoRecursos` includes technology and primary energy source, which is enough for a first-pass gas/hydro/solar/wind classification.",
            "- The official metric catalog is the source of truth for endpoint type and maximum chunk size.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    client = XMClient()
    created_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    metrics = client.fetch_metric_catalog()
    resources = client.fetch_list("ListadoRecursos", entity="Sistema")
    embalses = client.fetch_list("ListadoEmbalses", entity="Sistema")

    metrics.to_csv(OUT_DIR / "metric_catalog.csv", index=False)
    resources.to_csv(OUT_DIR / "resource_catalog.csv", index=False)
    embalses.to_csv(OUT_DIR / "embalse_catalog.csv", index=False)
    (OUT_DIR / "summary.md").write_text(
        render_markdown(created_at, metrics, resources, embalses),
        encoding="utf-8",
    )

    print(f"Wrote {OUT_DIR / 'metric_catalog.csv'}")
    print(f"Wrote {OUT_DIR / 'resource_catalog.csv'}")
    print(f"Wrote {OUT_DIR / 'embalse_catalog.csv'}")
    print(f"Wrote {OUT_DIR / 'summary.md'}")


if __name__ == "__main__":
    main()
