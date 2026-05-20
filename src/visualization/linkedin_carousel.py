#!/usr/bin/env python3
"""
LinkedIn Carousel Generator -- Costa Rica PyME Ecosystem Analytics
Produces 10 premium dark-theme slides for LinkedIn carousel.

Format : 1200×1200 px square
Theme  : Deep Navy -- Bloomberg/FT grade
Output : reports/linkd/

Run from project root:
    python src/visualization/linkedin_carousel.py
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")                          # must be before pyplot import

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed" / "pymes_clean.parquet"
OUT  = ROOT / "reports" / "linkd"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 12, 12       # figsize -> 1200×1200 @ 100 dpi
DPI  = 100
SOURCE = "Fuente: MEIC-DIGEPYME . Reporte Mensual Empresas Activas . Febrero 2026"

# ── Palette ───────────────────────────────────────────────────────────────────
C = {
    "bg"    : "#0A1628",
    "surf"  : "#0F2040",
    "border": "#1B3060",
    "blue"  : "#2196F3",
    "teal"  : "#00BFA5",
    "amber" : "#FFB300",
    "red"   : "#EF5350",
    "purple": "#AB47BC",
    "green" : "#43A047",
    "orange": "#FF7043",
    "cyan"  : "#26C6DA",
    "white" : "#FFFFFF",
    "g1"    : "#B0BEC5",
    "g2"    : "#546E7A",
    "grid"  : "#101F38",
}

SECTOR_C = {
    "Servicios"        : "#2196F3",
    "Tecnología Inf."  : "#00BFA5",
    "Manufactura"      : "#FFB300",
    "Comercio"         : "#EF5350",
    "Turismo"          : "#AB47BC",
    "Artesanía Manuf." : "#43A047",
    "Artesanía Serv."  : "#FF7043",
    "Economía Social"  : "#26C6DA",
}

TAMANO_C = {
    "Micro"  : "#2196F3",
    "Pequeña": "#00BFA5",
    "Mediana": "#FFB300",
}

PROV_C = {
    "San José"  : "#2196F3",
    "Alajuela"  : "#EF5350",
    "Heredia"   : "#43A047",
    "Cartago"   : "#FFB300",
    "Guanacaste": "#AB47BC",
    "Puntarenas": "#00BFA5",
    "Limón"     : "#FF7043",
}

CLUST_C    = ["#2196F3", "#00BFA5", "#FFB300", "#EF5350", "#AB47BC"]
CLUST_NAME = {
    0: "Megalópolis de Servicios",
    1: "Economía Mixta Regional",
    2: "Nodos Manufactureros",
    3: "Costa Turística",
    4: "Frontera Comercial",
}

# ── Global rcParams ───────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family"     : "sans-serif",
    "font.sans-serif" : ["Segoe UI", "Arial", "DejaVu Sans"],
    "text.color"      : C["white"],
    "axes.titlecolor" : C["white"],
    "axes.labelcolor" : C["g1"],
    "xtick.color"     : C["g1"],
    "ytick.color"     : C["g1"],
    "axes.facecolor"  : C["bg"],
    "figure.facecolor": C["bg"],
    "axes.edgecolor"  : C["border"],
    "grid.color"      : C["grid"],
    "grid.linewidth"  : 0.8,
    "axes.spines.top" : False,
    "axes.spines.right": False,
    "legend.frameon"  : False,
    "legend.labelcolor": C["g1"],
    "savefig.facecolor": C["bg"],
    "savefig.dpi"     : DPI,
})

# ── Base helpers ──────────────────────────────────────────────────────────────

def _fig() -> tuple[plt.Figure, plt.Axes]:
    fig, ax = plt.subplots(figsize=(W, H), facecolor=C["bg"])
    ax.set_facecolor(C["bg"])
    return fig, ax


def _style_ax(ax: plt.Axes, grid: str = "y") -> None:
    ax.spines["left"].set_color(C["border"])
    ax.spines["bottom"].set_color(C["border"])
    if grid:
        ax.grid(axis=grid, color=C["grid"], lw=0.8, ls="-")
        ax.set_axisbelow(True)


def _header(fig: plt.Figure, num: int, title: str, sub: str = "",
            hero: str = "", hero_lbl: str = "") -> None:
    """Top blue accent bar + slide number + title + optional hero KPI."""
    bar = fig.add_axes([0, 0.945, 1, 0.055])
    bar.set_facecolor(C["blue"])
    bar.set_axis_off()

    fig.text(0.048, 0.971, f"{num:02d}",
             color=C["white"], fontsize=13, fontweight="bold",
             va="center", ha="center")
    fig.text(0.082, 0.971, title,
             color=C["white"], fontsize=13.5, fontweight="bold",
             va="center", ha="left")
    if sub:
        fig.text(0.082, 0.949, sub,
                 color=C["g1"], fontsize=9, va="top", ha="left")
    if hero:
        fig.text(0.957, 0.971, hero,
                 color=C["amber"], fontsize=22, fontweight="bold",
                 va="center", ha="right")
    if hero_lbl:
        fig.text(0.957, 0.949, hero_lbl,
                 color=C["g1"], fontsize=8.5, va="top", ha="right")

    fig.text(0.04, 0.013, SOURCE,
             color=C["g2"], fontsize=7.5, style="italic", va="bottom")


def _insight_box(fig: plt.Figure, italic_text: str, bold_text: str,
                 y_box: float = 0.075) -> None:
    """Bottom insight panel: italic context + bold punchline."""
    bx = fig.add_axes([0.04, y_box - 0.01, 0.92, 0.085])
    bx.set_facecolor(C["surf"])
    bx.set_axis_off()
    strip = fig.add_axes([0.04, y_box + 0.074, 0.92, 0.005])
    strip.set_facecolor(C["blue"])
    strip.set_axis_off()

    fig.text(0.5, y_box + 0.058, italic_text,
             color=C["g1"], fontsize=9.5, style="italic",
             va="center", ha="center")
    fig.text(0.5, y_box + 0.025, bold_text,
             color=C["white"], fontsize=11, fontweight="bold",
             va="center", ha="center")


def _save(fig: plt.Figure, name: str) -> None:
    path = OUT / name
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor=C["bg"])
    plt.close(fig)
    print(f"  [OK]  {name}")


# ── Data ──────────────────────────────────────────────────────────────────────

def _load() -> pd.DataFrame:
    if not DATA.exists():
        raise FileNotFoundError(f"Parquet not found at {DATA}")
    df = pd.read_parquet(DATA)
    return df


# ============================== SLIDE GENERATORS ==============================

# ── Slide 01 -- Cover ─────────────────────────────────────────────────────────

def slide_01_cover() -> None:
    fig = plt.figure(figsize=(W, H), facecolor=C["bg"])

    # Hero blue block
    top = fig.add_axes([0, 0.74, 1, 0.26])
    top.set_facecolor(C["blue"])
    top.set_axis_off()

    fig.text(0.5, 0.935, "ECOSISTEMA PyME",
             color=C["white"], fontsize=36, fontweight="bold",
             va="center", ha="center")
    fig.text(0.5, 0.878, "de Costa Rica",
             color=C["white"], fontsize=22,
             va="center", ha="center")
    fig.text(0.5, 0.824, "Análisis de datos exhaustivo . Registro oficial MEIC-DIGEPYME",
             color=C["white"], fontsize=11, va="center", ha="center",
             style="italic", alpha=0.88)

    # Main KPI
    fig.text(0.5, 0.705, "33,189",
             color=C["amber"], fontsize=80, fontweight="bold",
             va="center", ha="center")
    fig.text(0.5, 0.655, "empresas analizadas",
             color=C["g1"], fontsize=16, va="center", ha="center")

    # Three mini-stats
    for x, val, lbl in zip(
        [0.20, 0.50, 0.80],
        ["7", "81", "345"],
        ["Provincias", "Cantones", "Actividades CIIU"],
    ):
        fig.text(x, 0.565, val, color=C["teal"], fontsize=40, fontweight="bold",
                 va="center", ha="center")
        fig.text(x, 0.524, lbl, color=C["g1"], fontsize=11,
                 va="center", ha="center")

    # Divider line
    div = fig.add_axes([0.08, 0.505, 0.84, 0.003])
    div.set_facecolor(C["border"])
    div.set_axis_off()

    # Methods tags
    fig.text(0.5, 0.466,
             "Location Quotients  .  HHI  .  K-Means Clustering  .  Bootstrap CI  .  Shannon Entropy",
             color=C["g2"], fontsize=9.5, va="center", ha="center")
    fig.text(0.5, 0.436,
             "Python  .  Pandas  .  Scikit-learn  .  Plotly  .  Matplotlib",
             color=C["g2"], fontsize=9.5, va="center", ha="center")

    # Attribution
    fig.text(0.5, 0.335, "Datos abiertos:",
             color=C["g2"], fontsize=10.5, va="center", ha="center")
    fig.text(0.5, 0.305, "MEIC . DIGEPYME . Reporte Mensual Empresas Activas . Febrero 2026",
             color=C["g1"], fontsize=10.5, va="center", ha="center")

    # Bottom bar
    bot = fig.add_axes([0, 0, 1, 0.065])
    bot.set_facecolor(C["surf"])
    bot.set_axis_off()
    strip_bot = fig.add_axes([0, 0.063, 1, 0.004])
    strip_bot.set_facecolor(C["teal"])
    strip_bot.set_axis_off()
    fig.text(0.5, 0.033, "Swipe -> para ver los hallazgos",
             color=C["g1"], fontsize=11.5, va="center", ha="center")

    _save(fig, "01_cover.png")


# ── Slide 02 -- Context ───────────────────────────────────────────────────────

def slide_02_context(df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(W, H), facecolor=C["bg"])
    _header(fig, 2, "¿Qué analizamos?",
            "El padrón oficial de PyMEs certificadas . Costa Rica . Febrero 2026")

    fig.text(0.5, 0.875, "Lista de Empresas PyME Activas",
             color=C["white"], fontsize=22, fontweight="bold",
             va="center", ha="center")
    fig.text(0.5, 0.845, "MEIC . DIGEPYME . Registro Oficial Mensual",
             color=C["g1"], fontsize=12, va="center", ha="center")

    # Three KPI cards
    cards = [
        (C["blue"],   f"{len(df):,}",   "PyMEs certificadas\nen el padrón activo"),
        (C["teal"],   "7 sectores",     "Industria . Servicios . Comercio\nTI . Turismo . Artesanía . Ec. Social"),
        (C["amber"],  "3 tamaños",      "Micro  .  Pequeña  .  Mediana\nClasificación oficial MEIC"),
    ]
    for i, (col, val, desc) in enumerate(cards):
        x = 0.06 + i * 0.313
        bx = fig.add_axes([x, 0.65, 0.27, 0.165])
        bx.set_facecolor(C["surf"])
        bx.set_axis_off()
        top_strip = fig.add_axes([x, 0.808, 0.27, 0.007])
        top_strip.set_facecolor(col)
        top_strip.set_axis_off()
        fig.text(x + 0.135, 0.757, val,
                 color=col, fontsize=22, fontweight="bold",
                 va="center", ha="center")
        fig.text(x + 0.135, 0.693, desc,
                 color=C["g1"], fontsize=9.5, va="center", ha="center")

    # What we computed
    fig.text(0.5, 0.615, "Técnicas analíticas aplicadas",
             color=C["white"], fontsize=14, fontweight="bold",
             va="center", ha="center")

    methods = [
        (C["blue"],   "Cociente de Localización (LQ)",      "Especialización sectorial relativa por región"),
        (C["teal"],   "Índice Herfindahl-Hirschman (HHI)",  "Concentración sectorial por provincia"),
        (C["amber"],  "Entropía de Shannon",                "Diversidad económica por cantón"),
        (C["red"],    "K-Means Clustering  K=5",            "Arquetipos económicos . 81 cantones"),
        (C["purple"], "Bootstrap CI  n=1,000 iteraciones",  "Intervalos de confianza en proporciones clave"),
    ]
    for i, (col, name, desc) in enumerate(methods):
        y = 0.56 - i * 0.075
        dot = fig.add_axes([0.075, y - 0.012, 0.012, 0.025])
        dot.set_facecolor(col)
        dot.set_axis_off()
        fig.text(0.108, y, name, color=C["white"], fontsize=11,
                 fontweight="bold", va="center")
        fig.text(0.108, y - 0.032, desc, color=C["g1"], fontsize=9.5,
                 va="center")

    _insight_box(fig,
                 "Dataset público . datos.go.cr . 33,189 filas . Score de calidad: 97/100",
                 "Toda la metodología y el código están disponibles en GitHub",
                 y_box=0.075)
    _save(fig, "02_context.png")


# ── Slide 03 -- Tamaño donut ──────────────────────────────────────────────────

def slide_03_tamano(df: pd.DataFrame) -> None:
    tamano = (df["tamano"].value_counts()
                .reindex(["Micro", "Pequeña", "Mediana"])
                .fillna(0))
    total = int(tamano.sum())

    fig, ax = _fig()
    _header(fig, 3,
            "El ecosistema PyME opera en el estrato más pequeño",
            "Distribución nacional por tamaño de empresa",
            hero="91.1%", hero_lbl="son Microempresas")

    ax.set_position([0.08, 0.17, 0.84, 0.72])

    colors = [TAMANO_C[k] for k in tamano.index]
    wedges, _ = ax.pie(
        tamano.values,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.58, edgecolor=C["bg"], linewidth=5),
    )

    # Center label
    ax.text(0, 0.08, f"{total:,}", ha="center", va="center",
            fontsize=28, fontweight="bold", color=C["white"])
    ax.text(0, -0.14, "PyMEs Activas", ha="center", va="center",
            fontsize=12, color=C["g1"])

    # Callout annotations
    cumsum = 0
    for k, col in zip(["Micro", "Pequeña", "Mediana"], colors):
        v    = tamano[k]
        mid  = 90 - (cumsum + v / 2) / total * 360
        rad  = np.radians(mid)
        r_out = 0.88
        r_txt = 1.18
        ax.annotate(
            f"{k}\n{v:,.0f}  ({v/total:.1%})",
            xy=(np.cos(rad)*r_out, np.sin(rad)*r_out),
            xytext=(np.cos(rad)*r_txt, np.sin(rad)*r_txt),
            ha="left" if np.cos(rad) > 0 else "right",
            va="center",
            fontsize=12, fontweight="bold", color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=1.3, alpha=0.6),
        )
        cumsum += v

    _insight_box(fig,
                 "Solo 130 empresas medianas en todo el país  .  IC Bootstrap 95%: [90.8%, 91.4%]",
                 "No es un ecosistema de crecimiento -- es un ecosistema de supervivencia.")
    _save(fig, "03_tamano.png")


# ── Slide 04 -- Provinces bar ─────────────────────────────────────────────────

def slide_04_provinces(df: pd.DataFrame) -> None:
    prov  = df["provincia"].value_counts().sort_values(ascending=True)
    total = prov.sum()

    fig, ax = _fig()
    _header(fig, 4,
            "San José absorbe el 44.2% de todo el ecosistema PyME",
            "Distribución geográfica por provincia -- Costa Rica",
            hero="0.590", hero_lbl="Gini de concentración cantonal")

    ax.set_position([0.04, 0.18, 0.86, 0.72])
    _style_ax(ax, grid="x")
    ax.spines["left"].set_visible(False)

    colors = [C["blue"] if str(p) == "San José" else C["g2"]
              for p in prov.index]

    bars = ax.barh([str(p) for p in prov.index], prov.values,
                   color=colors, edgecolor="none", height=0.60)

    for bar, val in zip(bars, prov.values):
        pct = val / total * 100
        ax.text(bar.get_width() + prov.max() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{val:,}  ({pct:.1f}%)",
                va="center", ha="left",
                fontsize=11,
                color=C["white"] if pct > 15 else C["g1"],
                fontweight="bold" if pct > 30 else "normal")

    ax.set_xlim(0, prov.max() * 1.24)
    ax.tick_params(axis="y", labelsize=12, colors=C["white"])
    ax.tick_params(axis="x", labelsize=9)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_xlabel("Número de PyMEs Activas", fontsize=10, color=C["g1"], labelpad=8)

    _insight_box(fig,
                 "GAM (San José + Alajuela + Heredia + Cartago) = 83.8% del total nacional",
                 "Una perturbación en el corredor capitalino afecta a casi la mitad del tejido PyME formal")
    _save(fig, "04_provinces.png")


# ── Slide 05 -- Location Quotients heatmap ────────────────────────────────────

def slide_05_lq(df: pd.DataFrame) -> None:
    ct      = pd.crosstab(df["provincia"], df["sector_short"])
    prov_t  = ct.sum(axis=1)
    nat_t   = ct.sum(axis=0)
    grand   = ct.values.sum()
    lq      = ct.div(prov_t, axis=0).div(nat_t / grand, axis=1)

    top_sec = lq.std().nlargest(6).index.tolist()
    lq_plot = lq[top_sec].round(2)

    try:
        import seaborn as sns
        import matplotlib.colors as mcolors

        fig, ax = _fig()
        _header(fig, 5,
                "Especialización Regional Oculta -- Cociente de Localización",
                "LQ > 1 = sector sobre-representado vs. promedio nacional",
                hero="LQ 4.04", hero_lbl="Puntarenas . Turismo")

        ax.set_position([0.04, 0.18, 0.92, 0.73])

        cmap = mcolors.LinearSegmentedColormap.from_list(
            "lq",
            ["#EF5350", "#1B3060", C["bg"], "#1565C0", "#64B5F6"],
            N=256,
        )

        g = sns.heatmap(
            lq_plot,
            ax=ax,
            cmap=cmap,
            center=1.0,
            vmin=0,
            vmax=max(4.0, float(lq_plot.values.max())),
            annot=True,
            fmt=".2f",
            annot_kws={"size": 14, "fontweight": "bold", "color": C["white"]},
            linewidths=2.5,
            linecolor=C["bg"],
            cbar_kws={"shrink": 0.65},
        )

        cbar = ax.collections[0].colorbar
        if cbar:
            cbar.ax.yaxis.set_tick_params(color=C["g1"], labelcolor=C["g1"])
            cbar.ax.set_ylabel("Cociente de Localización (LQ)",
                               color=C["g1"], fontsize=9)
            cbar.ax.set_facecolor(C["bg"])
            for spine in cbar.ax.spines.values():
                spine.set_color(C["border"])

        ax.set_xlabel("Sector Económico", fontsize=11, color=C["g1"], labelpad=10)
        ax.set_ylabel("Provincia", fontsize=11, color=C["g1"], labelpad=10)
        ax.tick_params(axis="x", rotation=20, labelsize=10, colors=C["g1"])
        ax.tick_params(axis="y", rotation=0,  labelsize=11, colors=C["white"])

        _insight_box(fig,
                     "Puntarenas LQ=4.04 . Guanacaste LQ=2.34 en Turismo  |  San José LQ=1.25 en TI  |  Cartago LQ=1.20 en Manufactura",
                     "La geografía económica de CR es más heterogénea de lo que sugieren las cifras agregadas")
    except ImportError:
        fig, ax = _fig()
        _header(fig, 5, "Location Quotients", "seaborn no disponible")

    _save(fig, "05_lq.png")


# ── Slide 06 -- Province × Sector heatmap ─────────────────────────────────────

def slide_06_heatmap(df: pd.DataFrame) -> None:
    ct      = pd.crosstab(df["provincia"], df["sector_short"])
    ct_norm = ct.div(ct.sum(axis=1), axis=0) * 100
    col_ord = [c for c in df["sector_short"].value_counts().index
               if c in ct_norm.columns]
    ct_norm = ct_norm[col_ord]

    try:
        import seaborn as sns
        import matplotlib.colors as mcolors

        fig, ax = _fig()
        _header(fig, 6,
                "Composición Sectorial por Provincia",
                "Porcentaje de PyMEs en cada sector -- normalizado por provincia",
                hero="55.8%", hero_lbl="Servicios . Nacional")

        ax.set_position([0.04, 0.18, 0.92, 0.73])

        cmap = mcolors.LinearSegmentedColormap.from_list(
            "heat",
            [C["bg"], "#0D2B52", "#1565C0", C["blue"], "#64B5F6", C["teal"]],
            N=256,
        )

        sns.heatmap(
            ct_norm,
            ax=ax,
            cmap=cmap,
            annot=True,
            fmt=".1f",
            annot_kws={"size": 13, "fontweight": "bold", "color": C["white"]},
            linewidths=2.5,
            linecolor=C["bg"],
            cbar_kws={"shrink": 0.65},
        )

        cbar = ax.collections[0].colorbar
        if cbar:
            cbar.ax.yaxis.set_tick_params(color=C["g1"], labelcolor=C["g1"])
            cbar.ax.set_ylabel("% dentro de la Provincia",
                               color=C["g1"], fontsize=9)
            cbar.ax.set_facecolor(C["bg"])
            for spine in cbar.ax.spines.values():
                spine.set_color(C["border"])

        ax.set_xlabel("Sector Económico", fontsize=11, color=C["g1"], labelpad=10)
        ax.set_ylabel("Provincia", fontsize=11, color=C["g1"], labelpad=10)
        ax.tick_params(axis="x", rotation=22, labelsize=10, colors=C["g1"])
        ax.tick_params(axis="y", rotation=0,  labelsize=11, colors=C["white"])

        _insight_box(fig,
                     "Servicios domina todas las provincias . Manufactura más fuerte en Cartago y Alajuela",
                     "Servicios + Comercio = 86.7% del padrón -- concentración dual sectorial y geográfica")
    except ImportError:
        fig, ax = _fig()
        _header(fig, 6, "Heatmap Provincia × Sector", "seaborn no disponible")

    _save(fig, "06_heatmap.png")


# ── Slide 07 -- CIIU top 20 ───────────────────────────────────────────────────

def slide_07_ciiu(df: pd.DataFrame) -> None:
    # Identify available columns
    code_col = next((c for c in df.columns if c == "ciiu_code"), None)
    desc_col = next((c for c in df.columns
                     if "desc" in c and "ciiu" in c), None)
    sec_col  = "sector_short" if "sector_short" in df.columns else "sector"

    if code_col and desc_col and sec_col in df.columns:
        agg = (df.groupby([code_col, desc_col, sec_col], observed=True)
                 .size().reset_index(name="n")
                 .nlargest(20, "n")
                 .sort_values("n"))
        agg["label"] = (agg[code_col].astype(str) + "  --  "
                        + agg[desc_col].str[:48])
        col_series = agg[sec_col].map(SECTOR_C).fillna(C["blue"])
    else:
        agg = df[sec_col].value_counts().nlargest(20).reset_index()
        agg.columns = ["label", "n"]
        agg = agg.sort_values("n")
        col_series = pd.Series(
            [C["blue"]] * len(agg), index=agg.index
        )

    fig, ax = _fig()
    _header(fig, 7,
            "Pocas actividades concentran la mayoría de empresas",
            "Top 20 actividades por código CIIU",
            hero="0.784", hero_lbl="Gini CIIU")

    # wide left margin for long CIIU labels
    ax.set_position([0.40, 0.10, 0.55, 0.82])
    _style_ax(ax, grid="x")
    ax.spines["left"].set_visible(False)

    bars = ax.barh(
        agg["label"],
        agg["n"],
        color=list(col_series),
        edgecolor="none",
        height=0.70,
    )

    for bar, val in zip(bars, agg["n"]):
        ax.text(bar.get_width() + agg["n"].max() * 0.012,
                bar.get_y() + bar.get_height() / 2,
                f"{int(val):,}",
                va="center", ha="left", fontsize=9, color=C["white"])

    ax.set_xlim(0, agg["n"].max() * 1.20)
    ax.tick_params(axis="y", labelsize=8.5, colors=C["g1"])
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_xlabel("Número de PyMEs", fontsize=9.5, color=C["g1"])

    # Sector legend
    present = set(agg[sec_col]) if sec_col in agg.columns else set()
    patches = [
        mpatches.Patch(color=col, label=sec)
        for sec, col in SECTOR_C.items()
        if sec in present
    ]
    if patches:
        ax.legend(handles=patches, loc="lower right", fontsize=8,
                  facecolor=C["surf"], edgecolor="none")

    _insight_box(fig,
                 "Top 10% de los 345 códigos CIIU = 67.1% de todas las empresas",
                 "Bajo umbral de entrada . márgenes comprimidos . alta competencia directa",
                 y_box=0.04)
    _save(fig, "07_ciiu.png")


# ── Slide 08 -- Cluster PCA ───────────────────────────────────────────────────

def slide_08_clusters(df: pd.DataFrame) -> None:
    try:
        from sklearn.preprocessing import StandardScaler
        from sklearn.cluster import KMeans
        from sklearn.decomposition import PCA
    except ImportError:
        fig, ax = _fig()
        _header(fig, 8, "Clustering (sklearn no disponible)", "")
        _save(fig, "08_clusters.png")
        return

    sec_col    = "sector_short" if "sector_short" in df.columns else "sector"
    canton_col = "canton"
    tamano_col = "tamano"

    ct_s = pd.crosstab(df[canton_col], df[sec_col])
    ct_t = pd.crosstab(df[canton_col], df[tamano_col])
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

    fig, ax = _fig()
    _header(fig, 8,
            "5 Arquetipos -- No existe 'la PyME costarricense'",
            "K-Means sobre perfil sectorial de 81 cantones . PCA 2D",
            hero="K=5", hero_lbl="Arquetipos detectados")

    ax.set_position([0.06, 0.18, 0.88, 0.73])
    _style_ax(ax, grid=None)
    ax.axhline(0, color=C["border"], lw=0.8, ls="--", alpha=0.6)
    ax.axvline(0, color=C["border"], lw=0.8, ls="--", alpha=0.6)

    # Convex hulls
    try:
        from scipy.spatial import ConvexHull
        from matplotlib.patches import Polygon as MplPolygon
        _has_hull = True
    except ImportError:
        _has_hull = False

    for k in sorted(pca_df["cluster"].unique()):
        sub = pca_df[pca_df["cluster"] == k]
        col = CLUST_C[k % len(CLUST_C)]
        sz  = np.clip(sub["total"] / 10, 50, 700)
        ax.scatter(sub["pc1"], sub["pc2"],
                   s=sz, c=col, alpha=0.88,
                   edgecolors="white", linewidths=0.6, zorder=5,
                   label=CLUST_NAME.get(k, f"Cluster {k}"))
        if _has_hull and len(sub) >= 3:
            try:
                pts  = sub[["pc1", "pc2"]].values
                hull = ConvexHull(pts)
                poly = plt.Polygon(pts[hull.vertices], closed=True,
                                   alpha=0.09, facecolor=col,
                                   edgecolor=col, lw=1.5, ls="--", zorder=3)
                ax.add_patch(poly)
            except Exception:
                pass

    # Label 12 largest cantons
    for _, row in pca_df.nlargest(12, "total").iterrows():
        ax.annotate(
            str(row["canton"]),
            xy=(row["pc1"], row["pc2"]),
            xytext=(6, 4), textcoords="offset points",
            fontsize=8, color=C["white"], fontweight="bold",
        )

    ax.set_xlabel(f"PC1  ({var[0]:.1%} varianza explicada)",
                  fontsize=10, color=C["g1"], labelpad=8)
    ax.set_ylabel(f"PC2  ({var[1]:.1%} varianza explicada)",
                  fontsize=10, color=C["g1"], labelpad=8)
    ax.legend(title="Arquetipo", title_fontsize=10, fontsize=9.5,
              facecolor=C["surf"], edgecolor="none", loc="upper right")

    _insight_box(fig,
                 "Burbuja proporcional al total de PyMEs . Polígono = convex hull del cluster",
                 "La diferenciación ocurre por combinación sectorial, no por sector dominante")
    _save(fig, "08_clusters.png")


# ── Slide 09 -- Architecture ──────────────────────────────────────────────────

def slide_09_architecture(df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(W, H), facecolor=C["bg"])
    _header(fig, 9, "Arquitectura del Proyecto",
            "Pipeline end-to-end . Open Data . Python . Production Grade")

    # KPI cards
    kpis = [
        (f"{len(df):,}",  "PyMEs analizadas", C["teal"]),
        ("97/100",        "Calidad de datos",  C["blue"]),
        ("0",             "Duplicados",        C["green"]),
        ("34",            "Tests unitarios",   C["amber"]),
    ]
    for i, (val, lbl, col) in enumerate(kpis):
        x = 0.05 + i * 0.24
        bx = fig.add_axes([x, 0.796, 0.205, 0.115])
        bx.set_facecolor(C["surf"])
        bx.set_axis_off()
        ts = fig.add_axes([x, 0.908, 0.205, 0.006])
        ts.set_facecolor(col)
        ts.set_axis_off()
        fig.text(x + 0.1025, 0.868, val, color=col, fontsize=20,
                 fontweight="bold", va="center", ha="center")
        fig.text(x + 0.1025, 0.813, lbl, color=C["g1"], fontsize=9.5,
                 va="center", ha="center")

    # Pipeline stages
    stages = [
        (C["blue"],   "INGESTA",         "loader.py\nCSV -> Parquet\n4 contratos validación"),
        (C["teal"],   "TRANSFORMACIÓN",  "features.py\nHHI . LQ . Entropía\nParseo CIIU regex"),
        (C["amber"],  "ANÁLISIS",        "statistical.py\nChi² . Bootstrap CI\nGini . K-Means"),
        (C["purple"], "VISUALIZACIÓN",   "charts.py\n15 gráficos\nDark theme premium"),
    ]
    for i, (col, stage, detail) in enumerate(stages):
        x = 0.04 + i * 0.244
        bx = fig.add_axes([x, 0.55, 0.21, 0.215])
        bx.set_facecolor(C["surf"])
        bx.set_axis_off()
        ts = fig.add_axes([x, 0.760, 0.21, 0.005])
        ts.set_facecolor(col)
        ts.set_axis_off()
        fig.text(x + 0.105, 0.742, stage, color=col, fontsize=11,
                 fontweight="bold", va="center", ha="center")
        fig.text(x + 0.105, 0.660, detail, color=C["g1"], fontsize=9.5,
                 va="center", ha="center")
        if i < 3:
            fig.text(x + 0.224, 0.662, "->", color=C["g2"], fontsize=22,
                     va="center", ha="center")

    # Tech stack
    fig.text(0.5, 0.515, "Stack Técnico", color=C["white"], fontsize=13,
             fontweight="bold", va="center", ha="center")

    stack = [
        ("Python 3.11",         C["blue"]),
        ("Pandas 2.3",          C["blue"]),
        ("Scikit-learn 1.8",    C["teal"]),
        ("Plotly 6.3",          C["teal"]),
        ("Matplotlib",          C["amber"]),
        ("Seaborn",             C["amber"]),
        ("Scipy",               C["purple"]),
        ("Pytest . 34 tests [OK]", C["green"]),
    ]
    for i, (item, col) in enumerate(stack):
        row_i = i // 4
        col_i = i %  4
        x = 0.06 + col_i * 0.23
        y = 0.455 - row_i * 0.075
        bx = fig.add_axes([x, y - 0.027, 0.192, 0.048])
        bx.set_facecolor(C["surf"])
        bx.set_axis_off()
        fig.text(x + 0.096, y - 0.003, item, color=col, fontsize=9.5,
                 fontweight="bold", va="center", ha="center")

    # Deliverables
    fig.text(0.5, 0.328, "Entregables", color=C["white"], fontsize=13,
             fontweight="bold", va="center", ha="center")

    for i, d in enumerate([
        "pymes_clean.parquet . 2.8 MB",
        "15 visualizaciones PNG + SVG + Sankey HTML interactivo",
        "Notebook EDA ejecutivo . 23 celdas . listo para publicar",
        "Executive Summary . README . Documentación completa",
    ]):
        fig.text(0.10, 0.292 - i * 0.048, f"[OK]  {d}",
                 color=C["g1"], fontsize=9.5, va="center")

    _save(fig, "09_architecture.png")


# ── Slide 10 -- CTA ───────────────────────────────────────────────────────────

def slide_10_cta() -> None:
    fig = plt.figure(figsize=(W, H), facecolor=C["bg"])

    # Hero block
    top = fig.add_axes([0, 0.70, 1, 0.30])
    top.set_facecolor(C["blue"])
    top.set_axis_off()
    fig.text(0.5, 0.915, "¿Te resultó útil este análisis?",
             color=C["white"], fontsize=24, fontweight="bold",
             va="center", ha="center")
    fig.text(0.5, 0.858, "Comparte . Comenta . Conecta",
             color=C["white"], fontsize=15, va="center", ha="center")
    fig.text(0.5, 0.800, "Tu comentario hace crecer el alcance del análisis",
             color=C["white"], fontsize=11, style="italic",
             va="center", ha="center", alpha=0.85)

    # GitHub box
    gh = fig.add_axes([0.08, 0.535, 0.84, 0.145])
    gh.set_facecolor(C["surf"])
    gh.set_axis_off()
    ts = fig.add_axes([0.08, 0.679, 0.84, 0.006])
    ts.set_facecolor(C["teal"])
    ts.set_axis_off()
    fig.text(0.5, 0.665, "Código abierto en GitHub",
             color=C["teal"], fontsize=17, fontweight="bold",
             va="center", ha="center")
    fig.text(0.5, 0.618, "github.com/[tu-usuario]/pyme-analytics",
             color=C["g1"], fontsize=12.5, va="center", ha="center",
             family="monospace")
    fig.text(0.5, 0.577, "Pipeline . Tests . Notebooks . Documentación",
             color=C["g2"], fontsize=10.5, va="center", ha="center")

    # Findings recap
    fig.text(0.5, 0.505, "En 10 slides encontramos:",
             color=C["white"], fontsize=13, fontweight="bold",
             va="center", ha="center")

    findings = [
        ("91.1%",   "microempresas -- solo 130 medianas en todo el país"),
        ("44.2%",   "del ecosistema PyME concentrado en San José"),
        ("LQ 4.04", "especialización turística en Puntarenas"),
        ("0.784",   "Gini CIIU -- pocas actividades, muchas empresas"),
        ("K=5",     "arquetipos económicos distintos entre los 81 cantones"),
    ]
    for i, (num, desc) in enumerate(findings):
        y = 0.455 - i * 0.058
        fig.text(0.23, y, num, color=C["amber"], fontsize=13,
                 fontweight="bold", va="center", ha="right")
        fig.text(0.255, y, desc, color=C["g1"], fontsize=11,
                 va="center", ha="left")

    # Bottom bar
    bot = fig.add_axes([0, 0, 1, 0.075])
    bot.set_facecolor(C["surf"])
    bot.set_axis_off()
    ts2 = fig.add_axes([0, 0.073, 1, 0.004])
    ts2.set_facecolor(C["blue"])
    ts2.set_axis_off()
    fig.text(0.5, 0.053, SOURCE,
             color=C["g2"], fontsize=8.5, va="center", ha="center",
             style="italic")
    fig.text(0.5, 0.022,
             "#DataScience  .  #Analytics  .  #Python  .  #CostaRica  .  #OpenData  .  #LATAM",
             color=C["blue"], fontsize=10, va="center", ha="center")

    _save(fig, "10_cta.png")


# ================================ MAIN ========================================

def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    print("\n" + "-"*46)
    print("  LinkedIn Carousel Generator")
    print("  Costa Rica PyME Analytics")
    print("-"*46 + "\n")

    print("Loading dataset...")
    df = _load()
    print(f"  {len(df):,} rows . {df.shape[1]} columns")
    print(f"  Columns: {', '.join(df.columns.tolist()[:8])}...\n")
    print(f"Output -> {OUT}\n")
    print("Generating slides:")

    slide_01_cover()
    slide_02_context(df)
    slide_03_tamano(df)
    slide_04_provinces(df)
    slide_05_lq(df)
    slide_06_heatmap(df)
    slide_07_ciiu(df)
    slide_08_clusters(df)
    slide_09_architecture(df)
    slide_10_cta()

    print(f"\n{'-'*46}")
    print(f"  Done -- {len(list(OUT.glob('*.png')))} slides saved")
    print(f"{'-'*46}\n")


if __name__ == "__main__":
    main()
