"""
Visualization Style Configuration — Costa Rica MEIC PyME Analytics.

Implements Bloomberg/FT-inspired professional visual style with:
- Dark navy anchored color palette
- Clean minimalist grid
- Strong typographic hierarchy
- Colorblind-safe palette options
- Consistent annotation standards

All chart factories should call apply_style() before rendering.
"""

from __future__ import annotations

from typing import Final

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ---------------------------------------------------------------------------
# Color System
# ---------------------------------------------------------------------------

COLORS: Final[dict[str, str]] = {
    "primary": "#1B6CA8",       # Electric blue — primary data color
    "secondary": "#00C2A8",     # Teal — secondary highlights
    "accent": "#F5A623",        # Amber — accent / warning signals
    "dark": "#0A1628",          # Deep navy — backgrounds, titles
    "dark_2": "#1A2B45",        # Slightly lighter navy
    "slate": "#8492A6",         # Slate — muted labels, gridlines
    "slate_light": "#C4CDD8",   # Light slate — subtle borders
    "bg": "#F8F9FB",            # Near-white background
    "white": "#FFFFFF",
    "danger": "#E63946",        # Red — warnings / high values
    "success": "#2DC653",       # Green — positive indicators
    "purple": "#8338EC",        # Purple — cluster/group
    "pink": "#FF6B6B",          # Coral pink — additional category
    "teal_dark": "#00897B",     # Darker teal
}

# Sector-specific colors (consistent across all charts)
SECTOR_COLORS: Final[dict[str, str]] = {
    "Servicios": "#1B6CA8",
    "Tecnología Inf.": "#00C2A8",
    "Manufactura": "#F5A623",
    "Comercio": "#E63946",
    "Turismo": "#8338EC",
    "Artesanía Manuf.": "#2DC653",
    "Artesanía Serv.": "#FF6B6B",
    "Economía Social": "#4ECDC4",
}

# Ordered categorical palette (8 colors, colorblind-tested)
CATEGORICAL_PALETTE: Final[list[str]] = [
    "#1B6CA8",  # Blue
    "#E63946",  # Red
    "#2DC653",  # Green
    "#F5A623",  # Amber
    "#8338EC",  # Purple
    "#00C2A8",  # Teal
    "#FF6B6B",  # Coral
    "#4ECDC4",  # Light teal
]

# Size-specific colors
TAMANO_COLORS: Final[dict[str, str]] = {
    "Micro": "#1B6CA8",
    "Pequeña": "#00C2A8",
    "Mediana": "#F5A623",
}

# Province colors
PROVINCE_COLORS: Final[dict[str, str]] = {
    "San José": "#1B6CA8",
    "Alajuela": "#E63946",
    "Heredia": "#2DC653",
    "Cartago": "#F5A623",
    "Guanacaste": "#8338EC",
    "Puntarenas": "#00C2A8",
    "Limón": "#FF6B6B",
}

# ---------------------------------------------------------------------------
# Typography
# ---------------------------------------------------------------------------

FONT: Final[dict[str, object]] = {
    "family": "DejaVu Sans",
    "title_size": 18,
    "subtitle_size": 13,
    "axis_label_size": 11,
    "tick_size": 10,
    "annotation_size": 9,
    "source_size": 8,
}

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------

FIGURE: Final[dict[str, object]] = {
    "dpi": 300,
    "width": 14,
    "height": 8,
    "bg_color": "#F8F9FB",
}


# ---------------------------------------------------------------------------
# Global matplotlib style application
# ---------------------------------------------------------------------------


def apply_style() -> None:
    """Apply Bloomberg/FT-inspired matplotlib rcParams globally.

    Call once at the start of any visualization script or notebook.
    """
    mpl.rcParams.update(
        {
            # Figure
            "figure.facecolor": COLORS["bg"],
            "figure.edgecolor": COLORS["bg"],
            "figure.dpi": 150,  # Screen; bump to 300 for export
            # Axes
            "axes.facecolor": COLORS["bg"],
            "axes.edgecolor": COLORS["slate_light"],
            "axes.labelcolor": COLORS["dark"],
            "axes.labelsize": FONT["axis_label_size"],
            "axes.titlesize": FONT["title_size"],
            "axes.titleweight": "bold",
            "axes.titlecolor": COLORS["dark"],
            "axes.titlepad": 12,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": True,
            "axes.spines.bottom": True,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.prop_cycle": mpl.cycler(color=CATEGORICAL_PALETTE),
            # Grid
            "grid.color": COLORS["slate_light"],
            "grid.linewidth": 0.6,
            "grid.linestyle": "-",
            "grid.alpha": 0.7,
            # Ticks
            "xtick.color": COLORS["slate"],
            "ytick.color": COLORS["slate"],
            "xtick.labelsize": FONT["tick_size"],
            "ytick.labelsize": FONT["tick_size"],
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            # Text
            "text.color": COLORS["dark"],
            "font.family": "sans-serif",
            "font.size": 11,
            # Legend
            "legend.frameon": False,
            "legend.fontsize": 9,
            "legend.labelcolor": COLORS["dark"],
            # Lines
            "lines.linewidth": 1.8,
            "patch.linewidth": 0.5,
            # Saving
            "savefig.bbox": "tight",
            "savefig.dpi": 300,
            "savefig.facecolor": COLORS["bg"],
            "savefig.transparent": False,
        }
    )


# ---------------------------------------------------------------------------
# Chart annotation helpers
# ---------------------------------------------------------------------------


def add_title_block(
    ax: plt.Axes,
    title: str,
    subtitle: str = "",
    source: str = "Fuente: MEIC-DIGEPYME, Reporte Mensual Febrero 2026",
    fig: plt.Figure | None = None,
) -> None:
    """Add a professional title block with title, subtitle, and source note.

    Args:
        ax: The matplotlib Axes object.
        title: Main chart title (bold, large).
        subtitle: Descriptive subtitle (smaller, slate).
        source: Source attribution text shown at figure bottom.
        fig: Figure object; needed to place the source note at figure level.
    """
    ax.set_title(title, fontsize=FONT["title_size"], fontweight="bold", color=COLORS["dark"], pad=16)

    if subtitle:
        ax.annotate(
            subtitle,
            xy=(0.0, 1.01),
            xycoords="axes fraction",
            ha="left",
            va="bottom",
            fontsize=FONT["subtitle_size"],
            color=COLORS["slate"],
            fontweight="normal",
        )

    if fig and source:
        fig.text(
            0.01,
            -0.01,
            source,
            ha="left",
            va="top",
            fontsize=FONT["source_size"],
            color=COLORS["slate"],
            style="italic",
        )


def add_value_labels(
    ax: plt.Axes,
    fmt: str = "{:,.0f}",
    color: str | None = None,
    fontsize: int | None = None,
    offset: float = 0.01,
    ha: str = "center",
    va: str = "bottom",
    horizontal: bool = False,
) -> None:
    """Add value labels to bar chart patches.

    Args:
        ax: Axes with bar patches.
        fmt: Python format string for values.
        color: Label text color.
        fontsize: Font size override.
        offset: Fractional offset from bar edge.
        ha: Horizontal alignment.
        va: Vertical alignment.
        horizontal: If True, label horizontal bars.
    """
    color = color or COLORS["dark"]
    fontsize = fontsize or FONT["annotation_size"]

    for patch in ax.patches:
        if horizontal:
            w = patch.get_width()
            if np.isnan(w) or w == 0:
                continue
            x = w + offset * ax.get_xlim()[1]
            y = patch.get_y() + patch.get_height() / 2
            ax.text(x, y, fmt.format(w), ha="left", va="center", fontsize=fontsize, color=color)
        else:
            h = patch.get_height()
            if np.isnan(h) or h == 0:
                continue
            x = patch.get_x() + patch.get_width() / 2
            y = h + offset * ax.get_ylim()[1]
            ax.text(x, y, fmt.format(h), ha=ha, va=va, fontsize=fontsize, color=color)


def format_thousands_axis(ax: plt.Axes, axis: str = "y") -> None:
    """Apply thousands-comma formatter to axis tick labels.

    Args:
        ax: Axes to format.
        axis: 'x' or 'y'.
    """
    formatter = mticker.FuncFormatter(lambda x, _: f"{x:,.0f}")
    if axis == "y":
        ax.yaxis.set_major_formatter(formatter)
    else:
        ax.xaxis.set_major_formatter(formatter)


def format_percent_axis(ax: plt.Axes, axis: str = "y") -> None:
    """Apply percentage formatter to axis tick labels.

    Args:
        ax: Axes to format.
        axis: 'x' or 'y'.
    """
    formatter = mticker.FuncFormatter(lambda x, _: f"{x:.0%}")
    if axis == "y":
        ax.yaxis.set_major_formatter(formatter)
    else:
        ax.xaxis.set_major_formatter(formatter)


def despine(ax: plt.Axes, left: bool = False, bottom: bool = False) -> None:
    """Remove chart spines for cleaner look.

    Args:
        ax: Axes to despine.
        left: If True, also remove left spine.
        bottom: If True, also remove bottom spine.
    """
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if left:
        ax.spines["left"].set_visible(False)
    if bottom:
        ax.spines["bottom"].set_visible(False)
