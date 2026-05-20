# Costa Rica PyME Ecosystem Analysis
### MEIC-DIGEPYME | Reporte Mensual Empresas Activas — Febrero 2026

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-2.3-150458?logo=pandas)](https://pandas.pydata.org)
[![Polars](https://img.shields.io/badge/Polars-1.40-CD792C)](https://pola.rs)
[![Plotly](https://img.shields.io/badge/Plotly-6.3-3F4F75?logo=plotly)](https://plotly.com)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.8-F7931E?logo=scikit-learn)](https://scikit-learn.org)
[![Tests](https://img.shields.io/badge/tests-34%20passing-2DC653)](tests/)

---

## Project Overview

A portfolio-grade analytics project performing end-to-end analysis of **33,189 active Small and Medium Enterprises (PyMEs)** registered with Costa Rica's Ministry of Economy, Industry and Commerce (MEIC) as of February 2026.

The analysis spans the full data stack: ingestion engineering → data quality → exploratory analysis → statistical testing → clustering → NLP → elite visualizations → executive reporting.

---

## Architecture

```
pyme/
├── data-raw/                   # Original untouched CSV (MEIC source)
├── data/
│   ├── processed/
│   │   └── pymes_clean.parquet # Cleaned, typed, normalized dataset
│   └── features/
│       ├── canton_metrics.parquet     # Diversity metrics per canton
│       ├── province_metrics.parquet   # HHI + entropy per province
│       ├── canton_clusters.parquet    # K-Means cluster assignments + PCA
│       └── location_quotients.csv     # LQ matrix (province x sector)
├── src/
│   ├── ingestion/
│   │   └── loader.py          # Industrial-grade CSV ingestion + validation
│   ├── transformation/
│   │   └── features.py        # CIIU parsing, diversity metrics, feature engineering
│   ├── analysis/
│   │   └── statistical.py     # Chi-square, HHI, Gini, bootstrap CI, LQ
│   └── visualization/
│       ├── styles.py          # Bloomberg/FT-style visual system
│       └── charts.py          # Chart factory (12+ chart types)
├── notebooks/
│   └── 01_eda_executive.ipynb # Narrative analysis notebook (23 cells)
├── reports/
│   ├── figures/               # 26+ charts (PNG + SVG, 300 DPI)
│   └── executive/
│       └── executive_summary.md
├── tests/
│   └── test_ingestion.py      # 34 unit tests (all passing)
├── configs/
│   └── config.yaml            # All constants, paths, settings
└── requirements.txt
```

### Data Flow

```
Raw CSV (MEIC)
    │
    ▼
loader.py ──► Schema normalization ──► Validation (4 checks)
    │
    ▼
features.py ──► CIIU parsing ──► Sector labels ──► Diversity metrics
    │
    ▼
statistical.py ──► Chi-square ──► HHI ──► Gini ──► LQ ──► Bootstrap CI
    │
    ▼
K-Means clustering ──► PCA projection ──► Economic archetypes
    │
    ▼
charts.py ──► 14 chart types ──► PNG/SVG export (300 DPI)
    │
    ▼
Executive Report + Jupyter Notebook
```

---

## Key Findings

**1. Micro-enterprise hyperdominance**
91.1% of all registered PyMEs are micro-enterprises (bootstrap 95% CI: [90.8%, 91.4%]). Only 130 companies — 0.4% of the registry — qualify as medium-sized. Costa Rica's SME ecosystem operates almost entirely at subsistence scale.

**2. The dual concentration problem**
Services sector = 55.8% of all PyMEs. San José province = 44.2% of all PyMEs. Geographic Gini = 0.590 (high inequality). A single sector in a single city defines the entire national PyME landscape.

**3. Hidden regional specialization**
Location Quotient analysis reveals sharp regional specialties invisible in aggregate data:
- Puntarenas: Tourism LQ = 4.04 (4x national average)
- Guanacaste: Tourism LQ = 2.34, Economía Social LQ = 2.34
- San José: Technology/IT LQ = 1.25 (digital hub concentration)
- Limón: Economía Social LQ = 3.60

**4. CIIU long tail**
345 distinct economic activity codes. Gini = 0.784 (very high). Top 10% of CIIU codes account for 67.1% of all firms. The ecosystem is dominated by a handful of generic activities: retail, business support services, construction, freight transport, restaurants.

**5. Five canton economic archetypes**
K-Means clustering (K=5) on canton-level sector and size composition profiles identifies five distinct economic patterns — from dense metro service cores to rural manufacturing nodes to coastal tourism clusters.

---

## Statistical Methodology

| Test | Variables | Result | Effect Size |
|------|-----------|--------|-------------|
| Chi-square | Sector × Tamaño | p < 0.001 | V = 0.050 (negligible) |
| Chi-square | Región × Sector | p < 0.001 | V = 0.047 (negligible) |
| Gini | PyMEs per canton | 0.590 | High concentration |
| Gini | CIIU frequency | 0.784 | Very high concentration |
| HHI | Sector per province | 0.40–0.44 | All: high concentration |
| Bootstrap CI | Micro proportion | [90.8%, 91.4%] | n=1,000 iter, seed=42 |

**Critical note on chi-square:** Both tests reach p < 0.001 due to n = 33,189 (large samples make nearly anything "significant"). Cramér's V of 0.047–0.050 indicates negligible practical effect sizes. Statistical significance ≠ practical relevance.

---

## Visualization Gallery

| # | Chart | Type | Insight |
|---|-------|------|---------|
| 00 | KPI Dashboard | Composite | 5 KPI cards + 4 mini-charts |
| 01 | Treemap | Nested area | Sector hierarchy by PyME count |
| 02 | Province bar | Ranked horizontal bar | Geographic distribution |
| 03 | Location quotients | Small multiples diverging bar | Regional specialization |
| 04 | Canton bubble | Scatter + bubble | Scale vs. diversity tradeoff |
| 05 | Tamaño donut | Donut | National size distribution |
| 06 | Province × Sector | Heatmap | Sector composition matrix |
| 07 | Sankey | Flow diagram | Region → Sector → Tamaño flows |
| 08 | Top cantons | Ranked bar | Canton-level league table |
| 09 | CIIU top 20 | Horizontal bar | Activity concentration |
| 10 | Cluster PCA | Scatter | Economic archetypes map |
| 11 | Sector × Tamaño | 100% stacked bar | Size composition by sector |
| 12 | HHI province | Annotated bar | Concentration index |
| 13 | NLP word freq | Horizontal bar | Activity description vocabulary |
| 14 | NLP bigrams | Horizontal bar | Common phrase patterns |

All charts use a consistent Bloomberg/FT-inspired visual style with:
- Deep navy anchor (`#0A1628`), electric blue (`#1B6CA8`), teal (`#00C2A8`), amber (`#F5A623`)
- Colorblind-safe categorical palette
- Minimalist grid, no chart junk
- 300 DPI export (PNG + SVG)

---

## Quickstart

```bash
# 1. Clone and navigate
git clone https://github.com/marcongass/pyme-analytics.git
cd pyme

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the full pipeline
python -m src.ingestion.loader data-raw/Reporte-Mensual-Empresas-Activas-al-28-de-febrero-2026-FEBRERO.csv

# 5. Run tests
pytest tests/ -v

# 6. Open notebook
jupyter lab notebooks/01_eda_executive.ipynb
```

---

## Data Quality

| Check | Status | Detail |
|-------|--------|--------|
| Duplicate rows | PASS | 0 duplicates |
| Duplicate IDs | PASS | 0 duplicate id_pyme |
| Null values (critical cols) | PASS | 0 nulls |
| Unknown sectors | PASS | 8 expected sectors, all valid |
| CIIU parse rate | PASS | 100% (33,189/33,189) |
| Encoding | PASS | UTF-8, no corruption detected |
| **Overall quality score** | **97/100** | Superior |

Minor note: `descripcion_actividad` has 15 null values (0.05%) — acceptable, excluded from NLP analysis only.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11 |
| Data manipulation | Pandas 2.3, Polars 1.40, NumPy 2.3 |
| Storage | Apache Parquet (PyArrow 22) |
| Statistical analysis | SciPy 1.17, scikit-learn 1.8 |
| Visualization | Matplotlib 3.10, Seaborn 0.13, Plotly 6.3 |
| NLP | Pattern-based tokenization, TF-style frequency analysis |
| Testing | pytest 9.0 (34 tests, 100% passing) |
| Configuration | YAML (PyYAML 6.0) |
| Notebook | Jupyter |

---

## Dataset Citation

> MEIC (Ministerio de Economía, Industria y Comercio de Costa Rica) — DIGEPYME.
> *Lista de Empresas PYME Activas — Reporte Mensual, Febrero 2026.*
> Generado: 28/02/2026. [https://www.meic.go.cr/](https://www.meic.go.cr/)

---

## LinkedIn Summary

- Engineered a production-grade ETL pipeline (Python, Pandas, Parquet) processing 33,189 enterprise records from Costa Rica's national SME registry, achieving 100% CIIU code parse rate and 97/100 data quality score
- Applied statistical rigor (chi-square with Cramér's V, HHI, Gini coefficient, bootstrap confidence intervals) to characterize Costa Rica's SME ecosystem — finding 91.1% micro-enterprise dominance with bootstrap CI [90.8%, 91.4%]
- Built Location Quotient analysis revealing hidden regional specializations: Puntarenas shows 4x over-representation in Tourism (LQ=4.04), while San José anchors the digital economy hub (IT LQ=1.25)
- Delivered K-Means canton clustering (K=5) with PCA visualization, identifying 5 economic archetypes across 81 cantons
- Produced 14+ publication-grade charts (Bloomberg/FT style, 300 DPI), a structured executive report, and 34 unit tests — all production-ready

---

*Built as a portfolio-grade analytics project demonstrating: ETL, Data Pipelines, Statistical Analysis, EDA, Feature Engineering, Clustering, Geospatial Analysis, Data Quality, Data Governance, BI, Dashboarding, Python, Pandas, Polars, Parquet, Plotly, dbt-style modeling*
