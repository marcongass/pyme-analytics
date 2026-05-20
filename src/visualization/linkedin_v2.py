#!/usr/bin/env python3
"""
LinkedIn Carousel v2 — Costa Rica PyME Analytics
Editorial design: one accent color, generous whitespace, no decorative chrome.

Inspired by: FT Weekend Data, The Economist, Stripe annual reports.
Every design decision is intentional restraint.

Run: python src/visualization/linkedin_v2.py
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed" / "pymes_clean.parquet"
OUT  = ROOT / "reports" / "linkd"
OUT.mkdir(parents=True, exist_ok=True)

# ── Format ────────────────────────────────────────────────────────────────────
W, H = 12, 12    # 1200x1200 px @ 100 dpi
DPI  = 100

# ── Color System ──────────────────────────────────────────────────────────────
# Principle: one warm accent, everything else in cool blue-gray family.
# Gold is reserved for THE single most important element per slide.

P = {
    # Backgrounds
    "bg"     : "#0B0F14",   # Near-black with warm undertone
    "panel"  : "#111820",   # Subtle panel lift
    "rule"   : "#1C2836",   # Thin dividers

    # Typography — bumped contrast for accessibility (WCAG AA on dark bg)
    "white"  : "#F4F7FA",   # Bright white, primary text
    "hi"     : "#B8C4D1",   # Secondary text — clearly readable
    "lo"     : "#6B7A8A",   # Captions — still meets 4.5:1 contrast

    # THE accent — used once per slide, maximum
    "gold"   : "#C9A44A",   # Warm amber — Bloomberg / WSJ register

    # Data elements
    "data"   : "#4D7FA3",   # Muted steel blue — main chart color
    "data2"  : "#2D5470",   # Darker blue — stacked / secondary
    "muted"  : "#1A2D3E",   # Very dark — background bars
    "neg"    : "#7A3D3D",   # Muted red — negative values / under-represented

    # Cluster palette — same hue family, varied lightness
    "c0"     : "#4D7FA3",
    "c1"     : "#6E9FBF",
    "c2"     : "#2D5470",
    "c3"     : "#8FBDD6",
    "c4"     : "#1C3B52",
}

SOURCE = "Fuente: MEIC-DIGEPYME, Registro Mensual de Empresas Activas, febrero 2026"

# ── Global rcParams ───────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family"        : "sans-serif",
    "font.sans-serif"    : ["Segoe UI", "Arial", "Helvetica Neue", "DejaVu Sans"],
    "figure.facecolor"   : P["bg"],
    "axes.facecolor"     : P["bg"],
    "text.color"         : P["white"],
    "axes.titlecolor"    : P["white"],
    "axes.labelcolor"    : P["hi"],
    "xtick.color"        : P["hi"],
    "ytick.color"        : P["hi"],
    "axes.edgecolor"     : P["rule"],
    "grid.color"         : P["rule"],
    "grid.linewidth"     : 0.6,
    "axes.spines.top"    : False,
    "axes.spines.right"  : False,
    "axes.spines.left"   : False,
    "axes.spines.bottom" : False,
    "legend.frameon"     : False,
    "legend.fontsize"    : 9.5,
    "savefig.facecolor"  : P["bg"],
    "savefig.dpi"        : DPI,
    "xtick.major.size"   : 0,
    "ytick.major.size"   : 0,
})


# ── Layout helpers ────────────────────────────────────────────────────────────

def _new() -> plt.Figure:
    return plt.figure(figsize=(W, H), facecolor=P["bg"])


def _rule(fig: plt.Figure, y: float, x0: float = 0.06,
          x1: float = 0.94, color: str | None = None, lw: float = 0.8) -> None:
    """Draw a thin horizontal rule across the figure."""
    c = color or P["rule"]
    fig.add_artist(mpl.lines.Line2D(
        [x0, x1], [y, y],
        transform=fig.transFigure,
        color=c, linewidth=lw, solid_capstyle="butt"
    ))


def _slide_header(fig: plt.Figure, num: int,
                  title: str, sub: str = "") -> None:
    """Minimal left-aligned header. No colored bar, no badge."""
    # Slide number — top right
    fig.text(0.94, 0.958, f"{num:02d} / 10",
             color=P["hi"], fontsize=11, va="top", ha="right",
             fontweight="bold", transform=fig.transFigure)

    # Thin top rule
    _rule(fig, 0.952, lw=0.6)

    # Title — left-aligned, large and bold
    fig.text(0.06, 0.938, title,
             color=P["white"], fontsize=22, fontweight="bold",
             va="top", ha="left", transform=fig.transFigure,
             linespacing=1.2)

    # Subtitle — bigger, more readable
    if sub:
        fig.text(0.06, 0.902, sub,
                 color=P["hi"], fontsize=13,
                 va="top", ha="left", transform=fig.transFigure)


def _footer(fig: plt.Figure, insight: str = "") -> None:
    """Bottom rule + optional insight + source."""
    _rule(fig, 0.095, lw=0.6)

    if insight:
        fig.text(0.06, 0.082, insight,
                 color=P["white"], fontsize=12,
                 va="top", ha="left", transform=fig.transFigure,
                 wrap=True)

    fig.text(0.06, 0.030, SOURCE,
             color=P["lo"], fontsize=9.5,
             va="top", ha="left", transform=fig.transFigure)


def _ax(fig: plt.Figure, rect: list[float],
        grid: str = "x") -> plt.Axes:
    """Create an axes with consistent dark styling."""
    ax = fig.add_axes(rect)
    ax.set_facecolor(P["bg"])
    if grid == "x":
        ax.xaxis.grid(True, color=P["rule"], lw=0.6)
        ax.yaxis.grid(False)
    elif grid == "y":
        ax.yaxis.grid(True, color=P["rule"], lw=0.6)
        ax.xaxis.grid(False)
    elif grid == "none":
        ax.grid(False)
    ax.set_axisbelow(True)
    return ax


def _save(fig: plt.Figure, name: str) -> None:
    path = OUT / name
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor=P["bg"])
    plt.close(fig)
    print(f"  saved: {name}")


# ── Data ──────────────────────────────────────────────────────────────────────

def _load() -> pd.DataFrame:
    if not DATA.exists():
        raise FileNotFoundError(DATA)
    return pd.read_parquet(DATA)


# ══════════════════════════════ SLIDES ════════════════════════════════════════

# ── 01  Cover ─────────────────────────────────────────────────────────────────

def s01_cover() -> None:
    fig = _new()

    # ── Top kicker ──────────────────────────────────────────────────────────
    _rule(fig, 0.930, color=P["gold"], lw=1.5)
    fig.text(0.5, 0.910, "COSTA RICA, 2026",
             color=P["gold"], fontsize=13, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)

    # ── Title ───────────────────────────────────────────────────────────────
    fig.text(0.5, 0.840, "El mapa de la PyME",
             color=P["white"], fontsize=54, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)
    fig.text(0.5, 0.788, "costarricense",
             color=P["white"], fontsize=54, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)

    # ── Hero number ─────────────────────────────────────────────────────────
    fig.text(0.5, 0.670, "33,189",
             color=P["gold"], fontsize=96, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)
    fig.text(0.5, 0.605, "empresas certificadas en el padrón MEIC",
             color=P["white"], fontsize=17,
             va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.565, lw=0.6)

    # ── Three coverage stats ────────────────────────────────────────────────
    for x, val, lbl in [
        (0.22, "7",   "provincias"),
        (0.50, "81",  "cantones"),
        (0.78, "345", "actividades CIIU"),
    ]:
        fig.text(x, 0.525, val,
                 color=P["white"], fontsize=36, fontweight="bold",
                 va="center", ha="center", transform=fig.transFigure)
        fig.text(x, 0.483, lbl,
                 color=P["hi"], fontsize=13,
                 va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.450, lw=0.6)

    # ── Three preview findings ──────────────────────────────────────────────
    fig.text(0.5, 0.422, "Tres hallazgos",
             color=P["gold"], fontsize=12, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)

    previews = [
        ("91%",     "son microempresas. Solo 131 medianas en todo el país."),
        ("44%",     "del padrón está en San José (Gini cantonal 0.59)."),
        ("4.04",    "es el LQ turístico de Puntarenas: cuatro veces el promedio."),
    ]
    for i, (num, desc) in enumerate(previews):
        y = 0.378 - i * 0.058
        fig.text(0.16, y, num,
                 color=P["gold"], fontsize=20, fontweight="bold",
                 va="center", ha="right", transform=fig.transFigure)
        fig.text(0.19, y, desc,
                 color=P["white"], fontsize=12.5,
                 va="center", ha="left", transform=fig.transFigure)

    _rule(fig, 0.205, lw=0.6)

    # ── GitHub ──────────────────────────────────────────────────────────────
    fig.text(0.5, 0.170, "github.com/marcongass/pyme-analytics",
             color=P["white"], fontsize=14, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure,
             family="monospace")
    fig.text(0.5, 0.135, "Código, datos y notebooks abiertos",
             color=P["hi"], fontsize=11,
             va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.095, lw=0.6)
    fig.text(0.5, 0.060, SOURCE,
             color=P["lo"], fontsize=10,
             va="center", ha="center", transform=fig.transFigure)

    _save(fig, "01_cover.png")


# ── 02  Context ───────────────────────────────────────────────────────────────

def s02_context(df: pd.DataFrame) -> None:
    fig = _new()
    _slide_header(fig, 2,
                  "De dónde salen los datos",
                  "Registro oficial del MEIC actualizado a febrero de 2026")

    # Three big numbers
    stats = [
        (f"{len(df):,}", "empresas activas en el padrón"),
        ("7",            "sectores: industria, servicios, comercio,\n"
                         "TI, turismo, artesanía y economía social"),
        ("3",            "tamaños oficiales:\nmicro, pequeña y mediana"),
    ]
    for i, (val, desc) in enumerate(stats):
        y_top = 0.82 - i * 0.165
        _rule(fig, y_top, lw=0.5)
        fig.text(0.06, y_top - 0.008, val,
                 color=P["gold"], fontsize=42, fontweight="bold",
                 va="top", ha="left", transform=fig.transFigure)
        fig.text(0.36, y_top - 0.018, desc,
                 color=P["white"], fontsize=14,
                 va="top", ha="left", transform=fig.transFigure,
                 linespacing=1.5)

    _rule(fig, 0.39, lw=0.5)

    # Methods list
    fig.text(0.06, 0.370, "Métodos aplicados",
             color=P["white"], fontsize=16, fontweight="bold",
             va="top", transform=fig.transFigure)

    methods = [
        ("LQ",      "Cociente de Localización para medir especialización sectorial."),
        ("HHI",     "Índice Herfindahl-Hirschman para concentración por provincia."),
        ("Shannon", "Entropía de Shannon para diversidad económica por cantón."),
        ("K-Means", "Clustering K=5 para agrupar cantones por perfil sectorial."),
        ("Bootstrap", "1,000 remuestreos para intervalos de confianza al 95%."),
    ]
    for i, (tag, m) in enumerate(methods):
        y = 0.318 - i * 0.046
        fig.text(0.06, y, tag,
                 color=P["gold"], fontsize=12, fontweight="bold",
                 va="top", transform=fig.transFigure, family="monospace")
        fig.text(0.20, y, m,
                 color=P["white"], fontsize=12,
                 va="top", transform=fig.transFigure)

    _footer(fig, "Calidad de datos 97/100. Cero duplicados. 100% de códigos CIIU parseados.")
    _save(fig, "02_context.png")


# ── 03  Tamano Donut ──────────────────────────────────────────────────────────

def s03_tamano(df: pd.DataFrame) -> None:
    # Detect actual category names from data (handles Pequeña / Pequena variants)
    vc = df["tamano"].astype(str).value_counts()
    micro   = next((k for k in vc.index if "icro"  in k), None)
    pequena = next((k for k in vc.index if "eque"  in k), None)
    mediana = next((k for k in vc.index if "edian" in k), None)
    order   = [k for k in [micro, pequena, mediana] if k is not None]
    tamano  = vc.reindex(order).fillna(0)
    total   = int(tamano.sum())

    fig = _new()
    _slide_header(fig, 3,
                  "9 de cada 10 son microempresas",
                  "Tamaño de las PyMEs activas en Costa Rica")

    ax = fig.add_axes([0.06, 0.18, 0.55, 0.68])
    ax.set_facecolor(P["bg"])

    # Colors: gold for Micro (the key finding), muted for others
    vals = list(tamano.values)
    labs = list(tamano.index)
    colors = [P["gold"], P["data2"], P["muted"]]

    wedges, _ = ax.pie(
        vals,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.52, edgecolor=P["bg"], linewidth=5),
    )

    # Center annotation
    ax.text(0, 0.07, f"{total:,}", ha="center", va="center",
            fontsize=30, fontweight="bold", color=P["white"])
    ax.text(0, -0.18, "PyMEs", ha="center", va="center",
            fontsize=14, color=P["hi"])

    # Right panel — three clean stat rows (use actual detected names)
    display_names = ["Micro", "Pequeña", "Mediana"]
    right_data = list(zip(display_names, vals, colors))
    for i, (name, v, col) in enumerate(right_data):
        y = 0.74 - i * 0.165
        # Colored dot
        dot = fig.add_axes([0.63, y - 0.008, 0.012, 0.024])
        dot.set_facecolor(col)
        dot.set_axis_off()
        fig.text(0.66, y, name,
                 color=P["white"], fontsize=16, fontweight="bold",
                 va="center", transform=fig.transFigure)
        fig.text(0.66, y - 0.042, f"{v:,.0f}   ({v/total:.1%})",
                 color=P["hi"], fontsize=13,
                 va="center", transform=fig.transFigure)
        if i < 2:
            _rule(fig, y - 0.072, x0=0.63, x1=0.94, lw=0.4)

    # Large gold number — hero stat
    fig.text(0.94, 0.220, "91%",
             color=P["gold"], fontsize=72, fontweight="bold",
             va="center", ha="right", transform=fig.transFigure)
    fig.text(0.94, 0.165, "son microempresas",
             color=P["white"], fontsize=14,
             va="center", ha="right", transform=fig.transFigure)

    _footer(fig, "Solo hay 131 empresas medianas en todo el país. Intervalo bootstrap 95%: 90.8 a 91.4%.")
    _save(fig, "03_tamano.png")


# ── 04  Provinces ─────────────────────────────────────────────────────────────

def s04_provinces(df: pd.DataFrame) -> None:
    prov  = df["provincia"].value_counts().sort_values(ascending=True)
    total = prov.sum()

    fig = _new()
    _slide_header(fig, 4,
                  "San José concentra el 44% del padrón",
                  "PyMEs activas por provincia")

    ax = _ax(fig, [0.06, 0.15, 0.76, 0.75], grid="x")

    # All bars muted; San Jose in gold
    colors = [P["gold"] if str(p) == "San Jose" or str(p) == "San José"
              else P["data2"] for p in prov.index]

    bars = ax.barh(
        [str(p) for p in prov.index],
        prov.values,
        color=colors,
        edgecolor="none",
        height=0.50,
    )

    # Direct labels — percentage only
    for bar, val in zip(bars, prov.values):
        pct = val / total * 100
        ax.text(
            bar.get_width() + prov.max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{pct:.1f}%",
            va="center", ha="left",
            fontsize=14,
            color=P["gold"] if pct > 30 else P["white"],
            fontweight="bold",
        )

    ax.set_xlim(0, prov.max() * 1.22)
    ax.tick_params(axis="y", labelsize=15, colors=P["white"], pad=10)
    ax.tick_params(axis="x", labelsize=0)
    ax.xaxis.grid(False)

    _footer(fig, "El Gran Área Metropolitana (San José, Alajuela, Heredia y Cartago) suma el 84% del padrón nacional.")
    _save(fig, "04_provinces.png")


# ── 05  Location Quotients — lollipop ─────────────────────────────────────────

def s05_lq(df: pd.DataFrame) -> None:
    ct     = pd.crosstab(df["provincia"], df["sector_short"])
    prov_t = ct.sum(axis=1)
    nat_t  = ct.sum(axis=0)
    grand  = ct.values.sum()
    lq     = ct.div(prov_t, axis=0).div(nat_t / grand, axis=1)

    # Build a flat list of (province-sector, LQ) — top 12 by extremity from 1.0
    lq_flat = (lq.stack()
                 .reset_index()
                 .rename(columns={0: "lq", "provincia": "prov",
                                  "sector_short": "sec"})
                 .assign(dist=lambda d: (d["lq"] - 1.0).abs())
                 .sort_values("dist", ascending=False)
                 .head(12)
                 .sort_values("lq", ascending=True))

    lq_flat["label"] = lq_flat["prov"].astype(str).str[:10] + "  /  " + lq_flat["sec"].astype(str)

    fig = _new()
    _slide_header(fig, 5,
                  "Cada provincia tiene su vocación",
                  "Cociente de Localización (LQ). Un valor mayor que 1 indica sobre-representación frente al promedio nacional.")

    ax = _ax(fig, [0.06, 0.14, 0.88, 0.77], grid="none")
    ax.axvline(1.0, color=P["hi"], lw=1.0, ls="--", alpha=0.6, zorder=2)

    for i, row in enumerate(lq_flat.itertuples()):
        col   = P["gold"] if row.lq >= 1.0 else P["neg"]
        alpha = 1.0 if abs(row.lq - 1.0) > 0.5 else 0.55

        # Lollipop stem
        ax.hlines(i, 1.0, row.lq, color=col, lw=1.8, alpha=alpha)
        # Dot
        ax.scatter(row.lq, i, color=col, s=70, zorder=5, alpha=alpha)

        # Label
        ha  = "right" if row.lq < 1.0 else "left"
        off = -0.06 if row.lq < 1.0 else 0.06
        ax.text(row.lq + off, i, f"  LQ {row.lq:.2f}  ",
                va="center", ha=ha,
                fontsize=12, color=col, fontweight="bold")

    ax.set_yticks(range(len(lq_flat)))
    ax.set_yticklabels(lq_flat["label"].tolist(),
                       fontsize=12.5, color=P["white"])
    ax.set_xlim(
        min(0.1, lq_flat["lq"].min() - 0.4),
        max(5.0, lq_flat["lq"].max() + 0.6),
    )
    ax.tick_params(axis="x", labelsize=0)
    ax.set_xlabel("")

    # Reference label
    ax.text(1.02, -0.6, "LQ = 1\npromedio\nnacional",
            color=P["hi"], fontsize=10, va="top", ha="left",
            transform=ax.transData)

    _footer(fig, "Puntarenas se especializa en turismo (LQ 4.0), Limón en economía social (3.6) y Cartago en manufactura (1.2).")
    _save(fig, "05_lq.png")


# ── 06  Heatmap ───────────────────────────────────────────────────────────────

def s06_heatmap(df: pd.DataFrame) -> None:
    ct      = pd.crosstab(df["provincia"], df["sector_short"])
    ct_norm = ct.div(ct.sum(axis=1), axis=0) * 100
    col_ord = [c for c in df["sector_short"].value_counts().index
               if c in ct_norm.columns]
    ct_norm = ct_norm[col_ord]

    try:
        import seaborn as sns
        import matplotlib.colors as mcolors

        fig = _new()
        _slide_header(fig, 6,
                      "Servicios y comercio dominan en todas partes",
                      "Porcentaje de PyMEs de cada sector dentro de cada provincia")

        ax = fig.add_axes([0.03, 0.14, 0.94, 0.76])
        ax.set_facecolor(P["bg"])

        # Single-hue sequential colormap — much less AI-looking than diverging
        cmap = mcolors.LinearSegmentedColormap.from_list(
            "mono",
            [P["panel"], P["data2"], P["data"], "#8EC4E0"],
            N=256,
        )

        sns.heatmap(
            ct_norm,
            ax=ax,
            cmap=cmap,
            annot=True,
            fmt=".0f",
            annot_kws={"size": 15, "color": P["white"], "fontweight": "bold"},
            linewidths=3.0,
            linecolor=P["bg"],
            cbar=False,
        )

        ax.set_xlabel("", fontsize=0)
        ax.set_ylabel("", fontsize=0)
        ax.tick_params(axis="x", rotation=20, labelsize=12.5, colors=P["white"], pad=8)
        ax.tick_params(axis="y", rotation=0,  labelsize=13.5, colors=P["white"], pad=8)

    except ImportError:
        fig = _new()
        _slide_header(fig, 6, "Heatmap no disponible", "Falta la dependencia seaborn")

    _footer(fig, "Entre servicios y comercio suman el 87% del padrón. La manufactura pesa más en Cartago y Alajuela.")
    _save(fig, "06_heatmap.png")


# ── 07  CIIU top 15 ───────────────────────────────────────────────────────────

def s07_ciiu(df: pd.DataFrame) -> None:
    code_col = next((c for c in df.columns if c == "ciiu_code"), None)
    desc_col = next((c for c in df.columns if "desc" in c and "ciiu" in c), None)
    sec_col  = "sector_short" if "sector_short" in df.columns else "sector"

    if code_col and desc_col:
        agg = (df.groupby([code_col, desc_col], observed=True)
                 .size().reset_index(name="n")
                 .nlargest(15, "n")
                 .sort_values("n", ascending=False))
        agg["label"] = (agg[code_col].astype(str) + "   "
                        + agg[desc_col].str[:44])
    else:
        agg = df[sec_col].value_counts().nlargest(15).reset_index()
        agg.columns = ["label", "n"]
        agg = agg.sort_values("n", ascending=False)

    # Shorten labels cleanly at word boundaries (no mid-word cuts)
    def _shorten(text: str, n: int = 48) -> str:
        text = str(text)
        if len(text) <= n:
            return text
        cut = text[:n].rsplit(" ", 1)[0]
        return cut + "…"

    if code_col and desc_col:
        agg["label"] = (agg[code_col].astype(str) + "   "
                        + agg[desc_col].map(_shorten))

    fig = _new()
    _slide_header(fig, 7,
                  "15 actividades concentran el 41% del padrón",
                  "Top 15 códigos CIIU por número de PyMEs registradas")

    # Wider left margin for labels, bars span the right ~50%
    ax = _ax(fig, [0.42, 0.13, 0.50, 0.78], grid="x")

    # Reverse so largest ends up on top after matplotlib's bottom-up plotting
    agg = agg.iloc[::-1].reset_index(drop=True)
    # Gold for last row (largest, will render on top)
    colors = [P["gold"] if i == len(agg) - 1 else P["data2"]
              for i in range(len(agg))]

    bars = ax.barh(
        agg["label"].tolist(),
        agg["n"].tolist(),
        color=colors,
        edgecolor="none",
        height=0.72,
    )

    for bar, val in zip(bars, agg["n"]):
        ax.text(
            bar.get_width() + agg["n"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{int(val):,}",
            va="center", ha="left",
            fontsize=12, color=P["white"], fontweight="bold",
        )

    ax.set_xlim(0, agg["n"].max() * 1.22)
    ax.tick_params(axis="y", labelsize=11.5, colors=P["white"], pad=10)
    ax.tick_params(axis="x", labelsize=0)
    ax.xaxis.grid(True, color=P["rule"], lw=0.5)

    _footer(fig, "El 10% de los códigos CIIU agrupa al 67% de las empresas. Restaurantes lidera con 2,227 negocios.")
    _save(fig, "07_ciiu.png")


# ── 08  Clusters PCA ──────────────────────────────────────────────────────────

def s08_clusters(df: pd.DataFrame) -> None:
    try:
        from sklearn.preprocessing import StandardScaler
        from sklearn.cluster import KMeans
        from sklearn.decomposition import PCA
    except ImportError:
        fig = _new()
        _slide_header(fig, 8, "Clustering (sklearn no disponible)", "")
        _save(fig, "08_clusters.png")
        return

    sec_col    = "sector_short" if "sector_short" in df.columns else "sector"
    canton_col = "canton"
    tamano_col = "tamano"

    ct_s   = pd.crosstab(df[canton_col], df[sec_col])
    ct_t   = pd.crosstab(df[canton_col], df[tamano_col])
    totals = df.groupby(canton_col, observed=True).size().rename("total")

    matrix = pd.concat([
        ct_s.div(ct_s.sum(axis=1), axis=0),
        ct_t.div(ct_t.sum(axis=1), axis=0),
    ], axis=1).fillna(0)
    matrix = matrix.loc[matrix.index.isin(totals[totals >= 20].index)]

    X      = StandardScaler().fit_transform(matrix)
    labels = KMeans(n_clusters=5, random_state=42, n_init=10).fit_predict(X)
    pca    = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X)
    var    = pca.explained_variance_ratio_

    pca_df = pd.DataFrame({
        "pc1"    : coords[:, 0],
        "pc2"    : coords[:, 1],
        "cluster": labels,
        "canton" : matrix.index,
        "total"  : totals.reindex(matrix.index).fillna(0),
    })

    # Remap cluster IDs to meaningful names by size
    cluster_totals = pca_df.groupby("cluster")["total"].sum().sort_values(ascending=False)
    names = [
        "Megalópolis\nde Servicios",
        "Economía Mixta\nRegional",
        "Nodos\nManufactureros",
        "Costa Turística",
        "Frontera\nComercial",
    ]
    id_to_name = {cid: name for cid, name in zip(cluster_totals.index, names)}
    cluster_colors = [P["c0"], P["c1"], P["c2"], P["c3"], P["c4"]]
    id_to_color    = {cid: cluster_colors[i]
                      for i, cid in enumerate(cluster_totals.index)}

    fig = _new()
    _slide_header(fig, 8,
                  "Los 81 cantones se agrupan en 5 perfiles",
                  "K-Means sobre composición sectorial y de tamaño, proyectado en 2D con PCA")

    # Scatter on the left, legend panel on the right — no overlap possible
    ax = _ax(fig, [0.06, 0.14, 0.60, 0.77], grid="none")
    ax.axhline(0, color=P["rule"], lw=0.7, ls="--")
    ax.axvline(0, color=P["rule"], lw=0.7, ls="--")

    try:
        from scipy.spatial import ConvexHull
        _hull = True
    except ImportError:
        _hull = False

    cluster_sizes = {}  # for legend (n cantones per cluster)

    for k in cluster_totals.index:
        sub = pca_df[pca_df["cluster"] == k]
        col = id_to_color[k]
        sz  = np.clip(sub["total"] / 12, 60, 700)
        cluster_sizes[k] = len(sub)

        ax.scatter(sub["pc1"], sub["pc2"],
                   s=sz, c=col, alpha=0.85,
                   edgecolors=P["bg"], linewidths=1.0, zorder=5)

        if _hull and len(sub) >= 3:
            try:
                pts  = sub[["pc1", "pc2"]].values
                hull = ConvexHull(pts)
                poly = plt.Polygon(pts[hull.vertices], closed=True,
                                   alpha=0.10, facecolor=col,
                                   edgecolor=col, lw=1.0,
                                   ls="-", zorder=2)
                ax.add_patch(poly)
            except Exception:
                pass

    # Label only the 6 largest cantons (less crowding) with a tiny leader dot
    for _, row in pca_df.nlargest(6, "total").iterrows():
        ax.annotate(
            str(row["canton"]),
            xy=(row["pc1"], row["pc2"]),
            xytext=(7, 7), textcoords="offset points",
            fontsize=9, color=P["white"], fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18",
                      facecolor=P["bg"], edgecolor="none", alpha=0.75),
        )

    ax.set_xlabel(f"PC1  ({var[0]:.1%} varianza)",
                  fontsize=10.5, color=P["hi"], labelpad=8)
    ax.set_ylabel(f"PC2  ({var[1]:.1%} varianza)",
                  fontsize=10.5, color=P["hi"], labelpad=8)
    ax.tick_params(labelsize=0)

    # ── Right-side legend panel ────────────────────────────────────────────
    fig.text(0.70, 0.870, "Los 5 perfiles",
             color=P["white"], fontsize=15, fontweight="bold",
             va="top", transform=fig.transFigure)
    _rule(fig, 0.850, x0=0.70, x1=0.94, lw=0.5)

    for i, k in enumerate(cluster_totals.index):
        y    = 0.815 - i * 0.140
        col  = id_to_color[k]
        name = id_to_name[k].replace("\n", " ")
        n_c  = cluster_sizes[k]
        n_e  = int(cluster_totals[k])

        chip = fig.add_axes([0.70, y - 0.028, 0.022, 0.042])
        chip.set_facecolor(col)
        chip.set_axis_off()

        fig.text(0.730, y, name,
                 color=P["white"], fontsize=13, fontweight="bold",
                 va="top", transform=fig.transFigure)
        fig.text(0.730, y - 0.040, f"{n_c} cantones, {n_e:,} PyMEs",
                 color=P["hi"], fontsize=11.5,
                 va="top", transform=fig.transFigure)
        if i < len(cluster_totals) - 1:
            _rule(fig, y - 0.075, x0=0.70, x1=0.94, lw=0.3)

    _footer(fig, "Lo que distingue a cada cantón no es un sector dominante, sino su combinación particular de actividades.")
    _save(fig, "08_clusters.png")


# ── 09  Architecture ──────────────────────────────────────────────────────────

def s09_architecture(df: pd.DataFrame) -> None:
    fig = _new()
    _slide_header(fig, 9,
                  "Cómo se construyó",
                  "Pipeline reproducible en Python, con datos abiertos y tests automatizados")

    # Four pipeline stages as text columns — no colored boxes
    stages = [
        ("1. Ingesta",        "loader.py", [
            "CSV crudo a Parquet",
            "Detección de encoding",
            "4 contratos de validación",
            "Normalización de esquema",
        ]),
        ("2. Transformación", "features.py", [
            "Parseo de códigos CIIU",
            "HHI por provincia",
            "LQ por región y sector",
            "Entropía de Shannon",
        ]),
        ("3. Análisis",       "statistical.py", [
            "Chi-cuadrado y Cramér V",
            "Bootstrap con 1,000 réplicas",
            "Gini CIIU y cantonal",
            "K-Means K=5 con PCA",
        ]),
        ("4. Visualización",  "charts.py", [
            "15 figuras PNG y SVG",
            "Tema oscuro editorial",
            "Sankey HTML interactivo",
            "Carrusel LinkedIn",
        ]),
    ]

    for i, (stage, module, items) in enumerate(stages):
        x = 0.06 + i * 0.235
        _rule(fig, 0.84, x0=x, x1=x + 0.19, color=P["gold"], lw=1.5)
        fig.text(x, 0.828, stage,
                 color=P["gold"], fontsize=12, fontweight="bold",
                 va="top", transform=fig.transFigure)
        fig.text(x, 0.795, module,
                 color=P["hi"], fontsize=10,
                 va="top", transform=fig.transFigure,
                 family="monospace")
        for j, item in enumerate(items):
            fig.text(x, 0.758 - j * 0.040, item,
                     color=P["white"], fontsize=10.5,
                     va="top", transform=fig.transFigure)

    _rule(fig, 0.60, lw=0.5)

    # KPIs
    kpis = [
        (f"{len(df):,}", "PyMEs analizadas"),
        ("97/100",       "Calidad de datos"),
        ("0",            "Duplicados"),
        ("34",           "Tests automáticos"),
    ]
    for i, (val, lbl) in enumerate(kpis):
        x = 0.06 + i * 0.235
        fig.text(x, 0.575, val,
                 color=P["white"], fontsize=30, fontweight="bold",
                 va="top", transform=fig.transFigure)
        fig.text(x, 0.520, lbl,
                 color=P["hi"], fontsize=11.5,
                 va="top", transform=fig.transFigure)

    _rule(fig, 0.475, lw=0.5)

    # Tech stack
    fig.text(0.06, 0.456, "Stack técnico",
             color=P["white"], fontsize=14, fontweight="bold",
             va="top", transform=fig.transFigure)

    stack = [
        "Python 3.11", "Pandas 2.3", "Scikit-learn 1.8",
        "Matplotlib", "Seaborn", "Plotly 6.3", "SciPy", "Pytest",
    ]
    for i, s in enumerate(stack):
        col_i = i % 4
        row_i = i // 4
        x = 0.06 + col_i * 0.235
        y = 0.410 - row_i * 0.050
        fig.text(x, y, s,
                 color=P["data"], fontsize=12, fontweight="bold",
                 va="top", transform=fig.transFigure,
                 family="monospace")

    _rule(fig, 0.290, lw=0.5)

    # Deliverables
    fig.text(0.06, 0.275, "Entregables",
             color=P["white"], fontsize=14, fontweight="bold",
             va="top", transform=fig.transFigure)
    for i, d in enumerate([
        "Dataset limpio en Parquet (2.8 MB)",
        "15 figuras estáticas y un Sankey interactivo",
        "Notebook ejecutivo de 23 celdas, listo para publicar",
        "Resumen, README y documentación completa",
    ]):
        fig.text(0.06, 0.232 - i * 0.038, d,
                 color=P["white"], fontsize=11,
                 va="top", transform=fig.transFigure)

    _footer(fig)
    _save(fig, "09_architecture.png")


# ── 10  CTA ───────────────────────────────────────────────────────────────────

def s10_cta() -> None:
    fig = _new()

    _rule(fig, 0.895, color=P["gold"], lw=1.5)

    # Main call
    fig.text(0.5, 0.840, "Gracias por leer hasta acá",
             color=P["white"], fontsize=32, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)
    fig.text(0.5, 0.795, "Si te sirvió, dejá un comentario con la cifra que más te sorprendió.",
             color=P["hi"], fontsize=14,
             va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.750, lw=0.5)

    # GitHub
    fig.text(0.5, 0.715, "Todo el proyecto está abierto",
             color=P["gold"], fontsize=15, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure)
    fig.text(0.5, 0.675, "github.com/marcongass/pyme-analytics",
             color=P["white"], fontsize=17, fontweight="bold",
             va="center", ha="center", transform=fig.transFigure,
             family="monospace")
    fig.text(0.5, 0.638, "Código, dataset limpio, notebooks y documentación",
             color=P["hi"], fontsize=12,
             va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.595, lw=0.5)

    # Findings recap
    fig.text(0.06, 0.575, "Resumen en cinco cifras",
             color=P["white"], fontsize=16, fontweight="bold",
             va="top", transform=fig.transFigure)

    findings = [
        ("91%",     "del padrón son microempresas. Solo hay 131 medianas."),
        ("44%",     "del total se concentra en la provincia de San José."),
        ("4.04",    "es el LQ turístico de Puntarenas, cuatro veces el promedio."),
        ("0.78",    "es el Gini de los códigos CIIU: actividades muy concentradas."),
        ("5",       "perfiles de cantón emergen al agrupar por composición sectorial."),
    ]
    for i, (num, desc) in enumerate(findings):
        y = 0.520 - i * 0.064
        _rule(fig, y + 0.052, x0=0.06, x1=0.94, lw=0.35)
        fig.text(0.06, y + 0.030, num,
                 color=P["gold"], fontsize=20, fontweight="bold",
                 va="top", transform=fig.transFigure)
        fig.text(0.22, y + 0.030, desc,
                 color=P["white"], fontsize=12.5,
                 va="top", transform=fig.transFigure)

    _rule(fig, 0.195, lw=0.5)

    # Hashtags
    fig.text(0.5, 0.165,
             "#DataScience   #Python   #CostaRica   #OpenData   #PyMEs",
             color=P["hi"], fontsize=12,
             va="center", ha="center", transform=fig.transFigure)

    _rule(fig, 0.095, lw=0.6)
    fig.text(0.5, 0.060, SOURCE,
             color=P["lo"], fontsize=10,
             va="center", ha="center", transform=fig.transFigure)

    _save(fig, "10_cta.png")


# ════════════════════════════════ MAIN ════════════════════════════════════════

def main() -> None:
    print("-" * 48)
    print("  LinkedIn Carousel v2  --  Editorial Design")
    print("  Costa Rica PyME Analytics")
    print("-" * 48)

    print("Loading data...")
    df = _load()
    print(f"  {len(df):,} rows  /  {df.shape[1]} columns\n")
    print(f"Output: {OUT}\n")

    s01_cover()
    s02_context(df)
    s03_tamano(df)
    s04_provinces(df)
    s05_lq(df)
    s06_heatmap(df)
    s07_ciiu(df)
    s08_clusters(df)
    s09_architecture(df)
    s10_cta()

    n = len(list(OUT.glob("*.png")))
    print(f"\n{'-'*48}")
    print(f"  Done -- {n} slides in {OUT.name}/")
    print(f"{'-'*48}\n")


if __name__ == "__main__":
    main()
