---
name: Costa Rica PyME Analytics Project
description: Complete portfolio-grade analytics project on MEIC-DIGEPYME SME registry — schema, findings, architecture, and technical decisions
type: project
---

## Project: Costa Rica PyME Ecosystem Analysis

**Status:** Complete — all deliverables produced and validated  
**Dataset:** `data-raw/Reporte-Mensual-Empresas-Activas-al-28-de-febrero-2026-FEBRERO.csv`  
**Root:** `C:\Users\marco\Desktop\claude\pyme\`

**Why:** Portfolio project demonstrating full-stack data engineering + analytics + visualization skills.  
**How to apply:** Reference this memory to continue analysis or extend any module without re-reading all files.

---

## Schema (cleaned — snake_case)

| Column | Type | Notes |
|--------|------|-------|
| numero | Int64 | Row number |
| id_pyme | Int64 | Unique ID, 0 duplicates |
| nombre | object | Company name (uppercase) |
| identificacion | object | Tax ID |
| sector | category | 8 sectors (see mapping below) |
| tamano | ordered category | Micro < Pequeña < Mediana |
| condicion_pyme | category | All rows = "Aprobado" |
| descripcion_actividad | object | Free text, 15 nulls (0.05%) |
| actividad_ciiu | object | Raw: "NNNN - Description" |
| provincia | category | 7 provinces |
| canton | object | 81 unique cantons |
| distrito | object | ~475 districts |
| region | category | 7 regions |

**Derived columns (features.py):**
- `ciiu_code`: 4-digit string code
- `ciiu_division`: 2-digit int division
- `ciiu_int`: 4-digit int
- `ciiu_description`: text after dash
- `sector_short`: shortened label for charts
- `geo_province_canton`, `geo_full`: composite keys

---

## Key Statistics

- **Total rows:** 33,189
- **Load:** skiprows=1, encoding=utf-8, no BOM
- **CIIU parse success:** 100%
- **Data quality score:** 97/100

| Metric | Value |
|--------|-------|
| Micro % | 91.1% (95% CI [90.8%, 91.4%]) |
| Top sector | Servicios (55.8%) |
| Top province | San José (44.2%) |
| Canton Gini | 0.590 |
| CIIU Gini | 0.784 |
| HHI all provinces | 0.40–0.44 (high) |

---

## Sector Mapping (raw → short)

| Raw | Short |
|-----|-------|
| Servicios que NO son Tec. Inf. | Servicios |
| Servicios de Tecnologías de Información. Creado el18/05/2012 | Tecnología Inf. |
| Industria Manufacturera | Manufactura |
| Comercial | Comercio |
| Turismo. Decreto 39295-MEIC | Turismo |
| Artesanía de manufactura | Artesanía Manuf. |
| Artesanía de servicios | Artesanía Serv. |
| Economía Social | Economía Social |

---

## Architecture

- **Ingestion:** `src/ingestion/loader.py` — load_raw → normalize_schema → validate_schema → ingest()
- **Features:** `src/transformation/features.py` — parse_ciiu_code, shannon_entropy, herfindahl_hirschman_index, compute_canton_diversity, compute_location_quotients
- **Analysis:** `src/analysis/statistical.py` — chi_square_independence, gini_coefficient, bootstrap_proportion_ci, sector_hhi_by_province
- **Viz styles:** `src/visualization/styles.py` — apply_style(), color constants, annotation helpers
- **Charts:** `src/visualization/charts.py` — 12+ chart factory functions
- **Config:** `configs/config.yaml` — all constants, paths, settings
- **Tests:** `tests/test_ingestion.py` — 34 tests, all passing

---

## Clustering Results (K=5, seed=42)

Clustering on canton-level sector % + tamano % features (StandardScaler → KMeans):
- Cluster 2 (27 cantons, 19,069 PyMEs): GAM metro core, micro=89.8%
- Cluster 3 (32 cantons, 12,282 PyMEs): Metro periphery + regional cities, micro=94.2%
- Cluster 4 (14 cantons, 798 PyMEs): Manufacturing nodes, micro=95.2%, highest Manufactura %
- Cluster 1 (6 cantons, 910 PyMEs): Tourism hubs, Turismo over-represented
- Cluster 0 (2 cantons, 130 PyMEs): Frontier commerce (Bagaces, Guatuso)

Silhouette score ~0.17 — soft boundaries, gradients not hard categories.
PCA 2-component variance explained: 42.1%.

---

## Location Quotients (LQ) — Key Values

| Province | Tourism LQ | TI LQ | Manufactura LQ |
|----------|-----------|-------|----------------|
| Puntarenas | 4.04 | 0.28 | 0.84 |
| Guanacaste | 2.34 | 0.46 | 0.94 |
| Limón | 1.00 | 0.37 | 0.90 |
| San José | 0.51 | 1.25 | 0.92 |
| Cartago | 0.66 | 1.09 | 1.20 |

---

## Figures Produced

`reports/figures/` — 15 PNG + 14 SVG + 1 HTML Sankey:
00_kpi_dashboard, 01_treemap_sector, 02_province_bar, 03_location_quotients,
04_canton_bubble, 05_tamano_donut, 06_province_sector_heatmap,
07_sankey_region_sector_tamano, 08_top_cantons, 09_ciiu_top20,
10_cluster_pca, 11_sector_tamano_stacked, 12_hhi_province,
13_nlp_top_words, 14_nlp_bigrams

---

## Technical Decisions

1. **skiprows=1 not 0**: Row 0 is title block. Row 1 is actual header.
2. **UTF-8 confirmed**: No BOM. Terminal display issues were cp1252 terminal encoding, not data corruption.
3. **K=5 chosen over K=7**: K=7 produced two single-canton degenerate clusters. K=5 gives cleaner narrative.
4. **Kaleido for Sankey PNG**: Works in this environment. HTML also saved as fallback.
5. **Chi-square assumption violated**: Many expected cells < 5 for rare sector × region combos. Flagged in output. Cramér's V still reported.
6. **Squarify available**: Treemap uses squarify, not bar chart fallback.
