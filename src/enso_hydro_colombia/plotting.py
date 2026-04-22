from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import yaml


ROOT = Path(__file__).resolve().parents[2]
STYLE_PATH = ROOT / "configs" / "plotting_style.yml"


def load_plot_style(path: Path | None = None) -> dict:
    style_path = path or STYLE_PATH
    return yaml.safe_load(style_path.read_text(encoding="utf-8"))


def mm_to_inch(value_mm: float) -> float:
    return value_mm / 25.4


def apply_paper_style(style: dict | None = None) -> dict:
    cfg = style or load_plot_style()
    mpl.rcParams.update(
        {
            "figure.dpi": cfg["figure_dpi"],
            "savefig.dpi": cfg["figure_dpi"],
            "font.family": cfg["font_family"],
            "font.size": cfg["font_size"],
            "axes.titlesize": cfg["title_size"],
            "axes.labelsize": cfg["label_size"],
            "xtick.labelsize": cfg["tick_size"],
            "ytick.labelsize": cfg["tick_size"],
            "legend.fontsize": cfg["legend_size"],
            "figure.facecolor": cfg["paper_bg"],
            "axes.facecolor": cfg["panel_bg"],
            "axes.edgecolor": cfg["border"],
            "axes.labelcolor": cfg["ink"],
            "text.color": cfg["ink"],
            "xtick.color": cfg["muted_ink"],
            "ytick.color": cfg["muted_ink"],
            "grid.color": cfg["grid"],
            "grid.linestyle": "--",
            "grid.alpha": 0.55,
            "axes.grid": False,
            "legend.frameon": False,
            "legend.borderaxespad": 0.2,
            "axes.titlepad": 8,
            "axes.linewidth": 0.8,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
        }
    )
    return cfg


def export_png_pdf(fig: plt.Figure, base_path: Path) -> tuple[Path, Path]:
    png_path = base_path.with_suffix(".png")
    pdf_path = base_path.with_suffix(".pdf")
    fig.savefig(png_path, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    return png_path, pdf_path
