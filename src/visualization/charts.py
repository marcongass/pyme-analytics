"""
Chart Factory Module — Costa Rica MEIC PyME Analytics.

Produces publication-grade visualizations for the PyME analysis project.
All charts use the Bloomberg/FT-inspired style from styles.py.

Each factory function:
- Accepts a DataFrame + optional parameters
- Returns (fig, ax) tuple
- Is fully self-contained (no side effects)
- Saves at 300 DPI if output_path is provided
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Final, Optional

import matplotlib as mpl
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec

from src.visualization.styles import (
    CATEGORICAL_PALETTE,
    COLORS,
    FONT,
    SECTOR_COLORS,
    TAMANO_COLORS,
    PROVINCE_COLORS,
    add_title_block,
    add_value_labels,
    apply_style,
    despine,
    format_percent_axis,
    format_thousands_axis,
)

LOGGER: Final = logging.getLogger(__name__)


def save_figure(fig: plt.Figure, output_path: str | Path, formats: list[str] = ["png", "svg"]) -> None:
    """Save figure in multiple formats at 300 DPI.

    Args:
        fig: Matplotlib figure to save.
        output_path: Base path (without extension).
        formats: List of format extensions to save.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for fmt in formats:
        out = path.with_suffix(f".{fmt}")
        fig.savefig(out, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
        LOGGER.info("Saved: %s", out)


# ---------------------------------------------------------------------------
# Chart 1: Treemap — PyMEs by Sector → Tamaño
# ---------------------------------------------------------------------------


def chart_treemap_sector_tamano(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Treemap showing PyME count hierarchy: Sector → Tamaño.

    Args:
        df: Feature-enriched DataFrame with 'sector_short' and 'tamano'.
        output_path: Optional path to save figure.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    try:
        import squarify
    except ImportError:
        LOGGER.warning("squarify not installed; using bar chart fallback for treemap")
        return chart_sector_bar(df, output_path)

    # Aggregate
    agg = df.groupby(["sector_short", "tamano"], observed=True).size().reset_index(name="count")
    sector_totals = agg.groupby("sector_short", observed=True)["count"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(16, 10), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    # Build treemap data
    sizes = sector_totals.values
    labels = [f"{s}\n{v:,}" for s, v in sector_totals.items()]
    colors_list = [SECTOR_COLORS.get(s, CATEGORICAL_PALETTE[i % len(CATEGORICAL_PALETTE)])
                   for i, s in enumerate(sector_totals.index)]

    squarify.plot(
        sizes=sizes,
        label=labels,
        color=colors_list,
        alpha=0.85,
        ax=ax,
        text_kwargs={
            "fontsize": 11,
            "fontweight": "bold",
            "color": COLORS["white"],
            "wrap": True,
        },
    )

    ax.set_axis_off()
    add_title_block(
        ax,
        "Distribución de PyMEs por Sector Económico",
        subtitle=f"Total: {len(df):,} empresas activas | Área proporcional al número de PyMEs",
        fig=fig,
    )

    plt.tight_layout(pad=1.5)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 2: Ranked bar — PyMEs by Province (horizontal)
# ---------------------------------------------------------------------------


def chart_province_bar(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Ranked horizontal bar chart of PyME count by province.

    Args:
        df: DataFrame with 'provincia' column.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    prov_counts = df["provincia"].value_counts().sort_values(ascending=True)
    national_avg = prov_counts.mean()

    fig, ax = plt.subplots(figsize=(12, 7), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    colors = [
        PROVINCE_COLORS.get(str(p), COLORS["primary"]) for p in prov_counts.index
    ]

    bars = ax.barh(
        [str(p) for p in prov_counts.index],
        prov_counts.values,
        color=colors,
        edgecolor="none",
        height=0.65,
    )

    # Value labels
    for bar, val in zip(bars, prov_counts.values):
        pct = val / len(df) * 100
        ax.text(
            bar.get_width() + 80,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,}  ({pct:.1f}%)",
            va="center",
            ha="left",
            fontsize=FONT["annotation_size"],
            color=COLORS["dark"],
        )

    # National average reference line
    ax.axvline(
        national_avg,
        color=COLORS["accent"],
        linestyle="--",
        linewidth=1.5,
        alpha=0.8,
        label=f"Promedio: {national_avg:,.0f}",
    )

    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlabel("Número de PyMEs Activas", fontsize=FONT["axis_label_size"])
    ax.set_xlim(0, prov_counts.max() * 1.18)
    format_thousands_axis(ax, "x")
    despine(ax, left=True)
    ax.grid(axis="x", alpha=0.5)
    ax.grid(axis="y", alpha=0)

    add_title_block(
        ax,
        "PyMEs Activas por Provincia — Febrero 2026",
        subtitle="Concentración evidente en la Gran Área Metropolitana",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 3: Diverging bar — Location Quotients
# ---------------------------------------------------------------------------


def chart_location_quotients(
    lq_pivot: pd.DataFrame,
    output_path: str | Path | None = None,
    top_sectors: int = 5,
) -> tuple[plt.Figure, plt.Axes]:
    """Diverging bar chart of Location Quotients by province.

    LQ > 1 = sector over-represented (right side, blue)
    LQ < 1 = sector under-represented (left side, red)

    Args:
        lq_pivot: Province × sector LQ pivot table.
        output_path: Optional save path.
        top_sectors: Number of top sectors to show.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    # Select sectors with largest spread
    sector_std = lq_pivot.std()
    top_sec = sector_std.nlargest(top_sectors).index.tolist()
    plot_data = lq_pivot[top_sec].copy()

    n_prov = len(plot_data)
    n_sec = len(top_sec)
    fig, axes = plt.subplots(
        1, n_sec, figsize=(4 * n_sec, max(6, n_prov * 0.8)), facecolor=COLORS["bg"], sharey=True
    )
    if n_sec == 1:
        axes = [axes]

    for ax, sector in zip(axes, top_sec):
        values = plot_data[sector].sort_values()
        provinces = [str(p) for p in values.index]
        vals = values.values
        bar_colors = [COLORS["primary"] if v >= 1.0 else COLORS["danger"] for v in vals]

        ax.barh(
            provinces,
            vals - 1.0,  # Center at 0 (LQ - 1)
            color=bar_colors,
            edgecolor="none",
            height=0.6,
            left=1.0,
        )

        # LQ = 1 reference line
        ax.axvline(1.0, color=COLORS["dark"], linewidth=1.2, linestyle="-", alpha=0.6)
        ax.set_title(sector, fontsize=10, fontweight="bold", color=COLORS["dark"], pad=8)
        ax.set_xlabel("Cociente de Localización", fontsize=8)
        ax.grid(axis="x", alpha=0.4)
        despine(ax, left=True)

        # Value annotations
        for y_pos, val in enumerate(vals):
            ax.text(
                val + 0.02,
                y_pos,
                f"{val:.2f}",
                va="center",
                ha="left",
                fontsize=7,
                color=COLORS["dark"],
            )

    fig.suptitle(
        "Cociente de Localización (LQ) por Provincia y Sector",
        fontsize=FONT["title_size"],
        fontweight="bold",
        color=COLORS["dark"],
        y=1.01,
    )
    fig.text(
        0.5, -0.02,
        "LQ > 1: sector sobre-representado localmente vs. promedio nacional  |  LQ < 1: sub-representado",
        ha="center", fontsize=9, color=COLORS["slate"], style="italic"
    )
    fig.text(
        0.01, -0.04,
        "Fuente: MEIC-DIGEPYME, Reporte Mensual Febrero 2026",
        ha="left", fontsize=FONT["source_size"], color=COLORS["slate"], style="italic"
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, axes


# ---------------------------------------------------------------------------
# Chart 4: Bubble chart — Canton diversity
# ---------------------------------------------------------------------------


def chart_canton_bubble(
    canton_df: pd.DataFrame,
    output_path: str | Path | None = None,
    min_pymes: int = 30,
) -> tuple[plt.Figure, plt.Axes]:
    """Bubble chart: total PyMEs (x) vs sector entropy (y), bubble size = Micro %.

    Args:
        canton_df: Canton-level diversity metrics DataFrame.
        output_path: Optional save path.
        min_pymes: Minimum PyME count to include canton.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    data = canton_df[canton_df["total_pymes"] >= min_pymes].copy()

    fig, ax = plt.subplots(figsize=(14, 9), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    # Color by dominant sector
    unique_sectors = data["dominant_sector"].unique()
    sector_color_map = {
        s: SECTOR_COLORS.get(str(s), CATEGORICAL_PALETTE[i % len(CATEGORICAL_PALETTE)])
        for i, s in enumerate(unique_sectors)
    }
    point_colors = data["dominant_sector"].map(sector_color_map)

    # Bubble size proportional to micro %
    bubble_sizes = (data["micro_pct"] * 600).clip(lower=30)

    scatter = ax.scatter(
        data["total_pymes"],
        data["sector_entropy"],
        s=bubble_sizes,
        c=point_colors,
        alpha=0.75,
        edgecolors="white",
        linewidths=0.6,
        zorder=5,
    )

    # Label top cantons by size
    top_cantons = data.nlargest(10, "total_pymes")
    for _, row in top_cantons.iterrows():
        ax.annotate(
            str(row["canton"]),
            xy=(row["total_pymes"], row["sector_entropy"]),
            xytext=(8, 4),
            textcoords="offset points",
            fontsize=7.5,
            color=COLORS["dark"],
            fontweight="bold",
        )

    ax.set_xlabel("Total PyMEs Activas", fontsize=FONT["axis_label_size"])
    ax.set_ylabel("Entropía de Diversidad Sectorial (bits)", fontsize=FONT["axis_label_size"])
    format_thousands_axis(ax, "x")

    # Legend for dominant sectors
    legend_patches = [
        mpatches.Patch(color=color, label=sector)
        for sector, color in sector_color_map.items()
    ]
    ax.legend(
        handles=legend_patches,
        title="Sector Dominante",
        loc="upper left",
        fontsize=8,
        title_fontsize=9,
        frameon=True,
        framealpha=0.8,
    )

    # Bubble size legend
    for size_pct, label in [(0.7, "70% Micro"), (0.85, "85% Micro"), (1.0, "100% Micro")]:
        ax.scatter([], [], s=size_pct * 600, c=COLORS["slate"], alpha=0.5, label=label)
    ax.legend(
        handles=legend_patches + [
            mpatches.Patch(color=COLORS["slate"], alpha=0.5, label="● Tamaño = % Micro")
        ],
        loc="upper left",
        fontsize=8,
        frameon=True,
        framealpha=0.8,
    )

    add_title_block(
        ax,
        "Cantonés: Tamaño de Mercado vs. Diversidad Económica",
        subtitle=f"Tamaño burbuja = % empresas Micro | n={len(data)} cantones con ≥{min_pymes} PyMEs",
        fig=fig,
    )

    despine(ax)
    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 5: Donut — national Tamaño distribution
# ---------------------------------------------------------------------------


def chart_tamano_donut(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Donut chart showing national distribution of PyME size categories.

    Args:
        df: DataFrame with 'tamano' column.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    tamano_counts = df["tamano"].value_counts()
    # Order: Micro, Pequeña, Mediana
    ordered = pd.Series({
        k: tamano_counts.get(k, 0)
        for k in ["Micro", "Pequeña", "Mediana"]
    })

    fig, ax = plt.subplots(figsize=(10, 8), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    colors = [TAMANO_COLORS[k] for k in ordered.index]
    total = ordered.sum()

    wedges, texts, autotexts = ax.pie(
        ordered.values,
        labels=None,
        colors=colors,
        startangle=90,
        wedgeprops=dict(width=0.55, edgecolor=COLORS["bg"], linewidth=3),
        autopct=lambda p: f"{p:.1f}%",
        pctdistance=0.75,
    )

    for at in autotexts:
        at.set_fontsize(13)
        at.set_fontweight("bold")
        at.set_color(COLORS["white"])

    # Center text
    ax.text(
        0, 0,
        f"{total:,}\nPyMEs",
        ha="center", va="center",
        fontsize=14, fontweight="bold",
        color=COLORS["dark"],
    )

    # Custom legend
    legend_labels = [
        f"{name}  —  {count:,} ({count/total:.1%})"
        for name, count in ordered.items()
    ]
    legend_patches = [
        mpatches.Patch(color=TAMANO_COLORS[k], label=label)
        for k, label in zip(ordered.index, legend_labels)
    ]
    ax.legend(
        handles=legend_patches,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.08),
        ncol=1,
        fontsize=11,
        frameon=False,
    )

    add_title_block(
        ax,
        "Distribución Nacional por Tamaño de Empresa",
        subtitle="Perfil del ecosistema PyME de Costa Rica — Febrero 2026",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 6: Heatmap — Province × Sector intensity
# ---------------------------------------------------------------------------


def chart_province_sector_heatmap(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Heatmap of PyME density: Province (rows) × Sector (columns), row-normalized.

    Args:
        df: DataFrame with 'provincia' and 'sector_short'.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    import seaborn as sns

    ct = pd.crosstab(df["provincia"], df["sector_short"])
    # Row-normalize: show sector composition within each province
    ct_norm = ct.div(ct.sum(axis=1), axis=0)

    # Sort columns by national total
    col_order = df["sector_short"].value_counts().index
    col_order = [c for c in col_order if c in ct_norm.columns]
    ct_norm = ct_norm[col_order]

    fig, ax = plt.subplots(figsize=(14, 7), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    cmap = sns.light_palette(COLORS["primary"], as_cmap=True)

    sns.heatmap(
        ct_norm,
        ax=ax,
        cmap=cmap,
        annot=True,
        fmt=".1%",
        annot_kws={"size": 9, "color": COLORS["dark"]},
        linewidths=0.5,
        linecolor=COLORS["bg"],
        cbar_kws={"label": "Participación dentro de la Provincia", "shrink": 0.8},
    )

    ax.set_xlabel("Sector Económico", fontsize=FONT["axis_label_size"], labelpad=10)
    ax.set_ylabel("Provincia", fontsize=FONT["axis_label_size"], labelpad=10)
    ax.tick_params(axis="x", rotation=30)
    ax.tick_params(axis="y", rotation=0)

    add_title_block(
        ax,
        "Composición Sectorial por Provincia",
        subtitle="Porcentaje de PyMEs en cada sector, normalizado por provincia",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 7: Sankey — Región → Sector → Tamaño
# ---------------------------------------------------------------------------


def chart_sankey(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Sankey diagram: REGIÓN → SECTOR → TAMAÑO flows using Plotly.

    Falls back to stacked bar if Plotly unavailable.

    Args:
        df: DataFrame with 'region', 'sector_short', 'tamano'.
        output_path: Optional save path (saved as PNG via kaleido).

    Returns:
        (fig, ax) — ax is None for Plotly figures.
    """
    try:
        import plotly.graph_objects as go

        # Build node lists and link lists
        regions = df["region"].astype(str).unique().tolist()
        sectors = df["sector_short"].astype(str).unique().tolist()
        sizes = ["Micro", "Pequeña", "Mediana"]

        all_nodes = regions + sectors + sizes
        node_idx = {n: i for i, n in enumerate(all_nodes)}

        # Colors
        node_colors = (
            [COLORS["primary"]] * len(regions)
            + [SECTOR_COLORS.get(s, COLORS["secondary"]) for s in sectors]
            + [TAMANO_COLORS.get(s, COLORS["accent"]) for s in sizes]
        )

        links_source, links_target, links_value, links_color = [], [], [], []

        # Region → Sector
        rs = df.groupby(["region", "sector_short"], observed=True).size().reset_index(name="n")
        for _, row in rs.iterrows():
            links_source.append(node_idx[str(row["region"])])
            links_target.append(node_idx[str(row["sector_short"])])
            links_value.append(int(row["n"]))
            links_color.append(SECTOR_COLORS.get(str(row["sector_short"]), "#AAAAAA") + "88")

        # Sector → Tamaño
        st = df.groupby(["sector_short", "tamano"], observed=True).size().reset_index(name="n")
        for _, row in st.iterrows():
            tam = str(row["tamano"])
            if tam in node_idx:
                links_source.append(node_idx[str(row["sector_short"])])
                links_target.append(node_idx[tam])
                links_value.append(int(row["n"]))
                links_color.append(TAMANO_COLORS.get(tam, "#AAAAAA") + "88")

        fig_plotly = go.Figure(
            data=[
                go.Sankey(
                    node=dict(
                        pad=15,
                        thickness=20,
                        line=dict(color="white", width=0.5),
                        label=all_nodes,
                        color=node_colors,
                    ),
                    link=dict(
                        source=links_source,
                        target=links_target,
                        value=links_value,
                        color=links_color,
                    ),
                )
            ]
        )

        fig_plotly.update_layout(
            title=dict(
                text="<b>Flujo de PyMEs: Región → Sector → Tamaño</b><br>"
                     "<sup>Ancho proporcional al número de empresas</sup>",
                font=dict(size=18, color=COLORS["dark"]),
            ),
            font=dict(family="Arial", size=11, color=COLORS["dark"]),
            paper_bgcolor=COLORS["bg"],
            plot_bgcolor=COLORS["bg"],
            height=700,
            width=1400,
            margin=dict(l=30, r=30, t=80, b=40),
            annotations=[dict(
                text="Fuente: MEIC-DIGEPYME, Reporte Mensual Febrero 2026",
                showarrow=False, x=0, y=-0.05, xref="paper", yref="paper",
                font=dict(size=9, color=COLORS["slate"]),
            )],
        )

        if output_path:
            p = Path(output_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            try:
                fig_plotly.write_image(str(p.with_suffix(".png")), width=1400, height=700, scale=2)
                LOGGER.info("Sankey saved: %s", p.with_suffix(".png"))
            except Exception as e:
                LOGGER.warning("Kaleido export failed (%s); saving as HTML", e)
                fig_plotly.write_html(str(p.with_suffix(".html")))
            try:
                fig_plotly.write_html(str(p.with_suffix(".html")))
            except Exception:
                pass

        return fig_plotly, None

    except ImportError:
        LOGGER.warning("Plotly not available; using stacked bar fallback")
        return _sankey_fallback(df, output_path)


def _sankey_fallback(df: pd.DataFrame, output_path=None):
    """Stacked bar fallback for Sankey when Plotly unavailable."""
    apply_style()
    fig, ax = plt.subplots(figsize=(14, 8), facecolor=COLORS["bg"])
    ct = pd.crosstab(df["region"], df["sector_short"])
    ct_norm = ct.div(ct.sum(axis=1), axis=0)
    ct_norm.plot(kind="bar", stacked=True, ax=ax, color=CATEGORICAL_PALETTE, edgecolor="none")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=25, ha="right")
    add_title_block(ax, "Composición Sectorial por Región", fig=fig)
    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 8: Top cantons ranked bar
# ---------------------------------------------------------------------------


def chart_top_cantons(
    canton_df: pd.DataFrame,
    df: pd.DataFrame,
    top_n: int = 15,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Ranked horizontal bar: top N cantons by PyME count, colored by province.

    Args:
        canton_df: Canton-level metrics DataFrame.
        df: Full PyME DataFrame (for province lookup).
        top_n: Number of cantons to show.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    top = canton_df.nlargest(top_n, "total_pymes").sort_values("total_pymes")

    fig, ax = plt.subplots(figsize=(13, 9), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    colors = [
        PROVINCE_COLORS.get(str(row.get("provincia", "")), COLORS["primary"])
        for _, row in top.iterrows()
    ]

    bars = ax.barh(
        top["canton"].astype(str),
        top["total_pymes"],
        color=colors,
        edgecolor="none",
        height=0.65,
    )

    for bar, val in zip(bars, top["total_pymes"]):
        ax.text(
            bar.get_width() + 30,
            bar.get_y() + bar.get_height() / 2,
            f"{int(val):,}",
            va="center", ha="left",
            fontsize=FONT["annotation_size"],
            color=COLORS["dark"],
        )

    # Province legend
    province_patches = [
        mpatches.Patch(color=color, label=prov)
        for prov, color in PROVINCE_COLORS.items()
        if prov in str(top.get("provincia", ""))
    ]

    format_thousands_axis(ax, "x")
    ax.set_xlabel("Número de PyMEs Activas", fontsize=FONT["axis_label_size"])
    ax.set_xlim(0, top["total_pymes"].max() * 1.15)
    despine(ax, left=True)
    ax.grid(axis="x", alpha=0.5)
    ax.grid(axis="y", alpha=0)

    add_title_block(
        ax,
        f"Top {top_n} Cantones por Número de PyMEs Activas",
        subtitle="San José concentra la mayoría de la actividad empresarial del país",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 9: CIIU top 20 activities
# ---------------------------------------------------------------------------


def chart_ciiu_top20(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
    top_n: int = 20,
) -> tuple[plt.Figure, plt.Axes]:
    """Horizontal bar chart of top CIIU activities by count.

    Args:
        df: DataFrame with 'ciiu_code', 'ciiu_description', 'sector_short'.
        output_path: Optional save path.
        top_n: Number of activities to show.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    if "ciiu_description" not in df.columns:
        LOGGER.warning("ciiu_description not in DataFrame; using actividad_ciiu")
        df = df.copy()
        df["ciiu_description"] = df["actividad_ciiu"].str[:60]

    top_ciiu = (
        df.groupby(["ciiu_code", "ciiu_description", "sector_short"], observed=True)
        .size()
        .reset_index(name="count")
        .nlargest(top_n, "count")
        .sort_values("count")
    )

    # Truncate long descriptions
    top_ciiu["label"] = (
        top_ciiu["ciiu_code"].astype(str)
        + " — "
        + top_ciiu["ciiu_description"].str[:55]
    )

    fig, ax = plt.subplots(figsize=(15, 11), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    colors = [
        SECTOR_COLORS.get(str(s), COLORS["primary"])
        for s in top_ciiu["sector_short"]
    ]

    bars = ax.barh(
        top_ciiu["label"],
        top_ciiu["count"],
        color=colors,
        edgecolor="none",
        height=0.65,
    )

    for bar, val in zip(bars, top_ciiu["count"]):
        ax.text(
            bar.get_width() + 20,
            bar.get_y() + bar.get_height() / 2,
            f"{int(val):,}",
            va="center", ha="left",
            fontsize=FONT["annotation_size"],
            color=COLORS["dark"],
        )

    # Sector legend
    legend_patches = [
        mpatches.Patch(color=color, label=sector)
        for sector, color in SECTOR_COLORS.items()
        if sector in top_ciiu["sector_short"].values
    ]
    ax.legend(
        handles=legend_patches,
        title="Sector",
        loc="lower right",
        fontsize=8,
        title_fontsize=9,
        frameon=True,
        framealpha=0.85,
    )

    format_thousands_axis(ax, "x")
    ax.set_xlabel("Número de PyMEs", fontsize=FONT["axis_label_size"])
    ax.set_xlim(0, top_ciiu["count"].max() * 1.18)
    despine(ax, left=True)
    ax.grid(axis="x", alpha=0.5)
    ax.grid(axis="y", alpha=0)

    add_title_block(
        ax,
        f"Top {top_n} Actividades CIIU por Número de PyMEs",
        subtitle="Código CIIU — Descripción de la Actividad Económica",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart 10: Cluster visualization (PCA scatter)
# ---------------------------------------------------------------------------


def chart_cluster_pca(
    df_pca: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Scatter plot of cantons in PCA space, colored by cluster.

    Args:
        df_pca: DataFrame with 'pc1', 'pc2', 'cluster', 'canton', 'total_pymes'.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    fig, ax = plt.subplots(figsize=(13, 9), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    n_clusters = df_pca["cluster"].nunique()
    cluster_colors = CATEGORICAL_PALETTE[:n_clusters]
    cluster_labels = {
        0: "Cluster A",
        1: "Cluster B",
        2: "Cluster C",
        3: "Cluster D",
        4: "Cluster E",
    }

    for cluster_id, color in zip(sorted(df_pca["cluster"].unique()), cluster_colors):
        mask = df_pca["cluster"] == cluster_id
        subset = df_pca[mask]
        sizes = np.clip(subset["total_pymes"] / 8, 30, 500)
        ax.scatter(
            subset["pc1"],
            subset["pc2"],
            s=sizes,
            c=color,
            alpha=0.75,
            edgecolors="white",
            linewidths=0.5,
            label=cluster_labels.get(cluster_id, f"Cluster {cluster_id}"),
            zorder=5,
        )

    # Label top cantons by size
    top_points = df_pca.nlargest(12, "total_pymes")
    for _, row in top_points.iterrows():
        ax.annotate(
            str(row["canton"]),
            xy=(row["pc1"], row["pc2"]),
            xytext=(6, 4),
            textcoords="offset points",
            fontsize=7,
            color=COLORS["dark"],
            fontweight="bold",
        )

    ax.set_xlabel("Componente Principal 1", fontsize=FONT["axis_label_size"])
    ax.set_ylabel("Componente Principal 2", fontsize=FONT["axis_label_size"])
    ax.legend(
        title="Arquetipo Económico",
        loc="upper right",
        fontsize=9,
        title_fontsize=10,
        frameon=True,
        framealpha=0.9,
    )
    ax.axhline(0, color=COLORS["slate_light"], linewidth=0.8, linestyle="--")
    ax.axvline(0, color=COLORS["slate_light"], linewidth=0.8, linestyle="--")

    despine(ax)
    add_title_block(
        ax,
        "Arquetipos Económicos de Cantones — K-Means + PCA",
        subtitle="Burbuja proporcional al total de PyMEs | Agrupación basada en composición sectorial",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart: Sector bar (used as fallback)
# ---------------------------------------------------------------------------


def chart_sector_bar(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Horizontal bar chart of PyME count by sector.

    Args:
        df: DataFrame with 'sector_short' column.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    sector_counts = df["sector_short"].value_counts().sort_values(ascending=True)
    colors = [SECTOR_COLORS.get(str(s), COLORS["primary"]) for s in sector_counts.index]

    fig, ax = plt.subplots(figsize=(13, 7), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    bars = ax.barh(
        [str(s) for s in sector_counts.index],
        sector_counts.values,
        color=colors,
        edgecolor="none",
        height=0.6,
    )

    for bar, val in zip(bars, sector_counts.values):
        pct = val / len(df) * 100
        ax.text(
            bar.get_width() + 40,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,}  ({pct:.1f}%)",
            va="center", ha="left",
            fontsize=FONT["annotation_size"],
            color=COLORS["dark"],
        )

    format_thousands_axis(ax, "x")
    ax.set_xlabel("Número de PyMEs Activas", fontsize=FONT["axis_label_size"])
    ax.set_xlim(0, sector_counts.max() * 1.22)
    despine(ax, left=True)
    ax.grid(axis="x", alpha=0.5)
    ax.grid(axis="y", alpha=0)

    add_title_block(
        ax,
        "PyMEs Activas por Sector Económico — Costa Rica",
        subtitle="El sector Servicios domina el ecosistema PyME nacional",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart: Stacked bar sector × tamaño
# ---------------------------------------------------------------------------


def chart_sector_tamano_stacked(
    df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Stacked bar chart: sector (x) × tamaño (stacked), normalized to 100%.

    Args:
        df: DataFrame with 'sector_short' and 'tamano'.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    ct = pd.crosstab(df["sector_short"], df["tamano"])
    # Keep Micro / Pequeña / Mediana order
    order = [c for c in ["Micro", "Pequeña", "Mediana"] if c in ct.columns]
    ct = ct[order]
    ct_norm = ct.div(ct.sum(axis=1), axis=0) * 100

    # Sort by Mediana % descending (most mature sectors first)
    if "Mediana" in ct_norm.columns:
        ct_norm = ct_norm.sort_values("Mediana", ascending=False)

    fig, ax = plt.subplots(figsize=(14, 8), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    bottoms = np.zeros(len(ct_norm))
    for tamano in order:
        if tamano not in ct_norm.columns:
            continue
        values = ct_norm[tamano].values
        ax.bar(
            ct_norm.index.astype(str),
            values,
            bottom=bottoms,
            color=TAMANO_COLORS[tamano],
            label=tamano,
            edgecolor=COLORS["bg"],
            linewidth=1.0,
            width=0.6,
        )
        # Add % labels inside bars if bar is large enough
        for i, (val, bot) in enumerate(zip(values, bottoms)):
            if val > 5:
                ax.text(
                    i, bot + val / 2,
                    f"{val:.0f}%",
                    ha="center", va="center",
                    fontsize=9, color="white", fontweight="bold",
                )
        bottoms += values

    ax.set_xticklabels(
        [str(s) for s in ct_norm.index],
        rotation=20, ha="right", fontsize=10,
    )
    ax.set_ylabel("Porcentaje (%)", fontsize=FONT["axis_label_size"])
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.legend(
        title="Tamaño Empresa",
        loc="upper right",
        fontsize=10,
        title_fontsize=11,
        frameon=True,
    )
    despine(ax)

    add_title_block(
        ax,
        "Composición por Tamaño dentro de cada Sector",
        subtitle="Porcentaje de Micro / Pequeña / Mediana empresa por sector económico",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax


# ---------------------------------------------------------------------------
# Chart: HHI by province
# ---------------------------------------------------------------------------


def chart_hhi_province(
    hhi_df: pd.DataFrame,
    output_path: str | Path | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Bar chart of HHI (sector concentration) per province.

    Args:
        hhi_df: DataFrame from sector_hhi_by_province() with 'provincia', 'hhi'.
        output_path: Optional save path.

    Returns:
        (fig, ax) tuple.
    """
    apply_style()

    data = hhi_df.sort_values("hhi", ascending=True)

    fig, ax = plt.subplots(figsize=(11, 6), facecolor=COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    colors = [
        COLORS["danger"] if h > 0.25 else (COLORS["accent"] if h > 0.15 else COLORS["success"])
        for h in data["hhi"]
    ]

    bars = ax.barh(
        data["provincia"].astype(str),
        data["hhi"],
        color=colors,
        edgecolor="none",
        height=0.55,
    )

    for bar, (_, row) in zip(bars, data.iterrows()):
        ax.text(
            bar.get_width() + 0.002,
            bar.get_y() + bar.get_height() / 2,
            f"HHI={row['hhi']:.3f}  |  {row['dominant_sector']}",
            va="center", ha="left",
            fontsize=8.5, color=COLORS["dark"],
        )

    # Threshold lines
    ax.axvline(0.15, color=COLORS["accent"], linestyle="--", linewidth=1.2, alpha=0.8, label="Moderado (0.15)")
    ax.axvline(0.25, color=COLORS["danger"], linestyle="--", linewidth=1.2, alpha=0.8, label="Alto (0.25)")
    ax.legend(loc="lower right", fontsize=9)

    ax.set_xlabel("Índice Herfindahl-Hirschman (HHI)", fontsize=FONT["axis_label_size"])
    ax.set_xlim(0, data["hhi"].max() * 1.5)
    despine(ax, left=True)
    ax.grid(axis="x", alpha=0.5)
    ax.grid(axis="y", alpha=0)

    add_title_block(
        ax,
        "Concentración Sectorial por Provincia (Índice HHI)",
        subtitle="HHI bajo = economía diversificada | HHI alto = dependencia de pocos sectores",
        fig=fig,
    )

    plt.tight_layout(pad=2.0)
    if output_path:
        save_figure(fig, output_path)
    return fig, ax
