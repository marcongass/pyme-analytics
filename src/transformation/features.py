"""
Feature Engineering Module — Costa Rica MEIC PyME Dataset.

Intermediate transformation layer: raw-normalized data → analytical features.
Follows dbt-style staging → intermediate → mart pattern.

Key transformations:
- CIIU code parsing (4-digit code + 2-digit division)
- Sector label shortening for visual readability
- Geographic feature engineering
- Economic diversity metrics per canton/province
"""

from __future__ import annotations

import logging
import re
from typing import Final

import numpy as np
import pandas as pd

LOGGER: Final = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Sector label mapping (short labels for charts)
# ---------------------------------------------------------------------------

SECTOR_SHORT: Final[dict[str, str]] = {
    "Servicios que NO son Tec. Inf.": "Servicios",
    "Servicios de Tecnologías de Información. Creado el18/05/2012": "Tecnología Inf.",
    "Industria Manufacturera": "Manufactura",
    "Comercial": "Comercio",
    "Turismo. Decreto 39295-MEIC": "Turismo",
    "Artesanía de manufactura": "Artesanía Manuf.",
    "Artesanía de servicios": "Artesanía Serv.",
    "Economía Social": "Economía Social",
}

SECTOR_COLOR_KEY: Final[dict[str, str]] = {
    "Servicios": "#1B6CA8",
    "Tecnología Inf.": "#00C2A8",
    "Manufactura": "#F5A623",
    "Comercio": "#E63946",
    "Turismo": "#8338EC",
    "Artesanía Manuf.": "#2DC653",
    "Artesanía Serv.": "#FF6B6B",
    "Economía Social": "#4ECDC4",
}


# ---------------------------------------------------------------------------
# CIIU Parsing
# ---------------------------------------------------------------------------

_CIIU_PATTERN: Final = re.compile(r"^(\d{4})\s*[-–]\s*(.+)$", re.UNICODE)
_CIIU_SHORT_PATTERN: Final = re.compile(r"^(\d+)\s*[-–]?\s*(.*)$", re.UNICODE)


def parse_ciiu_code(ciiu_str: str | None) -> tuple[str | None, int | None, int | None, str | None]:
    """Parse CIIU activity string into its components.

    The raw string format is: "NNNN - Description text"
    e.g.: "2220 - Fabricación de productos de plástico"

    Args:
        ciiu_str: Raw ACTIVIDAD CIIU string value.

    Returns:
        Tuple of (ciiu_4digit_str, ciiu_division_2digit_int, ciiu_4digit_int, description).
    """
    if not ciiu_str or pd.isna(ciiu_str):
        return None, None, None, None

    ciiu_str = str(ciiu_str).strip()
    match = _CIIU_PATTERN.match(ciiu_str)
    if match:
        code_str = match.group(1)
        description = match.group(2).strip().rstrip(".")
        code_int = int(code_str)
        division = int(code_str[:2])
        return code_str, division, code_int, description

    # Fallback: try to extract leading digits
    fallback = _CIIU_SHORT_PATTERN.match(ciiu_str)
    if fallback:
        digits = fallback.group(1)
        if len(digits) >= 2:
            code_str = digits[:4].zfill(4) if len(digits) >= 4 else digits
            try:
                code_int = int(digits)
                division = int(digits[:2])
                return code_str, division, code_int, ciiu_str
            except ValueError:
                pass

    LOGGER.debug("Could not parse CIIU: %r", ciiu_str)
    return None, None, None, ciiu_str


def add_ciiu_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add CIIU code breakdown columns to the DataFrame.

    Args:
        df: Normalized DataFrame with 'actividad_ciiu' column.

    Returns:
        DataFrame with added CIIU feature columns.
    """
    LOGGER.info("Parsing CIIU codes...")
    parsed = df["actividad_ciiu"].apply(
        lambda x: pd.Series(parse_ciiu_code(x), index=["ciiu_code", "ciiu_division", "ciiu_int", "ciiu_description"])
    )
    df = pd.concat([df, parsed], axis=1)
    df["ciiu_code"] = df["ciiu_code"].astype("category")
    df["ciiu_division"] = pd.to_numeric(df["ciiu_division"], errors="coerce").astype("Int64")
    success_rate = df["ciiu_code"].notna().mean() * 100
    LOGGER.info("CIIU parse success: %.1f%%", success_rate)
    return df


# ---------------------------------------------------------------------------
# Sector label engineering
# ---------------------------------------------------------------------------


def add_sector_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Add shortened sector labels for visualization.

    Args:
        df: DataFrame with 'sector' column.

    Returns:
        DataFrame with added 'sector_short' column.
    """
    df["sector_short"] = df["sector"].map(SECTOR_SHORT).fillna(df["sector"].astype(str))
    df["sector_short"] = df["sector_short"].astype("category")
    return df


# ---------------------------------------------------------------------------
# Geographic features
# ---------------------------------------------------------------------------


def add_geographic_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add composite geographic key columns.

    Args:
        df: DataFrame with provincia, canton, distrito columns.

    Returns:
        DataFrame with added geo keys.
    """
    df["geo_province_canton"] = df["provincia"].astype(str) + " | " + df["canton"].astype(str)
    df["geo_full"] = (
        df["provincia"].astype(str)
        + " | "
        + df["canton"].astype(str)
        + " | "
        + df["distrito"].astype(str)
    )
    return df


# ---------------------------------------------------------------------------
# Diversity metrics (Shannon entropy per geographic unit)
# ---------------------------------------------------------------------------


def shannon_entropy(series: pd.Series) -> float:
    """Compute Shannon entropy of a categorical distribution.

    H = -sum(p_i * log2(p_i)) for p_i > 0

    Args:
        series: Series of categorical values.

    Returns:
        Shannon entropy in bits. Returns 0.0 for empty or uniform series.
    """
    counts = series.value_counts(normalize=True)
    counts = counts[counts > 0]
    if len(counts) == 0:
        return 0.0
    return float(-np.sum(counts * np.log2(counts)))


def herfindahl_hirschman_index(shares: np.ndarray) -> float:
    """Compute Herfindahl-Hirschman Index (HHI) for market concentration.

    HHI = sum(s_i^2) where s_i are market shares in [0, 1].
    HHI = 1.0 means monopoly; HHI ≈ 0 means highly diversified.

    Args:
        shares: Array of market shares (must sum to 1).

    Returns:
        HHI value in [0, 1].
    """
    shares = np.array(shares, dtype=float)
    shares = shares[shares > 0]
    if len(shares) == 0:
        return 0.0
    return float(np.sum(shares**2))


def compute_canton_diversity(df: pd.DataFrame) -> pd.DataFrame:
    """Compute economic diversity metrics aggregated by canton.

    Metrics per canton:
    - total_pymes: total count
    - sector_entropy: Shannon entropy of sector distribution (higher = more diverse)
    - hhi: Herfindahl-Hirschman Index of sector concentration (higher = more concentrated)
    - micro_pct, pequena_pct, mediana_pct: size distribution
    - n_sectors: number of distinct sectors present
    - dominant_sector: most common sector

    Args:
        df: Clean, feature-enriched DataFrame.

    Returns:
        DataFrame aggregated by canton with diversity metrics.
    """
    LOGGER.info("Computing canton-level diversity metrics...")

    def canton_stats(grp: pd.DataFrame) -> pd.Series:
        total = len(grp)
        sector_shares = grp["sector_short"].value_counts(normalize=True)
        hhi = herfindahl_hirschman_index(sector_shares.values)
        entropy = shannon_entropy(grp["sector_short"])
        tamano_pct = grp["tamano"].value_counts(normalize=True)

        return pd.Series(
            {
                "total_pymes": total,
                "sector_entropy": entropy,
                "hhi": hhi,
                "n_sectors": grp["sector"].nunique(),
                "dominant_sector": grp["sector_short"].mode().iloc[0] if len(grp) > 0 else None,
                "micro_pct": tamano_pct.get("Micro", 0.0),
                "pequena_pct": tamano_pct.get("Pequeña", 0.0),
                "mediana_pct": tamano_pct.get("Mediana", 0.0),
                "provincia": grp["provincia"].mode().iloc[0] if len(grp) > 0 else None,
                "region": grp["region"].mode().iloc[0] if len(grp) > 0 else None,
            }
        )

    canton_df = df.groupby("canton", observed=True).apply(canton_stats).reset_index()
    LOGGER.info("Canton diversity computed for %d cantons", len(canton_df))
    return canton_df


def compute_province_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute province-level aggregations including HHI and sector mix.

    Args:
        df: Clean, feature-enriched DataFrame.

    Returns:
        DataFrame aggregated by province.
    """
    LOGGER.info("Computing province-level metrics...")

    def province_stats(grp: pd.DataFrame) -> pd.Series:
        total = len(grp)
        sector_shares = grp["sector_short"].value_counts(normalize=True)
        hhi = herfindahl_hirschman_index(sector_shares.values)
        entropy = shannon_entropy(grp["sector_short"])
        tamano_pct = grp["tamano"].value_counts(normalize=True)

        return pd.Series(
            {
                "total_pymes": total,
                "sector_entropy": entropy,
                "hhi_sector": hhi,
                "n_cantons": grp["canton"].nunique(),
                "n_sectors": grp["sector"].nunique(),
                "micro_pct": tamano_pct.get("Micro", 0.0),
                "pequena_pct": tamano_pct.get("Pequeña", 0.0),
                "mediana_pct": tamano_pct.get("Mediana", 0.0),
            }
        )

    prov_df = df.groupby("provincia", observed=True).apply(province_stats).reset_index()
    LOGGER.info("Province metrics computed for %d provinces", len(prov_df))
    return prov_df


# ---------------------------------------------------------------------------
# Location Quotient
# ---------------------------------------------------------------------------


def compute_location_quotients(df: pd.DataFrame, geo_col: str = "provincia") -> pd.DataFrame:
    """Compute Location Quotients (LQ) for sector specialization by geography.

    LQ = (sector_share_local / sector_share_national)
    LQ > 1: sector over-represented locally vs. national baseline
    LQ < 1: sector under-represented

    Args:
        df: Clean DataFrame with 'sector_short' and geo_col columns.
        geo_col: Geographic grouping column.

    Returns:
        Pivot DataFrame (geo × sector) of LQ values.
    """
    LOGGER.info("Computing Location Quotients by %s × sector_short", geo_col)

    # Local shares: sector count within each geo unit
    local = (
        df.groupby([geo_col, "sector_short"], observed=True)
        .size()
        .reset_index(name="count")
    )
    local["local_share"] = local.groupby(geo_col, observed=True)["count"].transform(
        lambda x: x / x.sum()
    )

    # National shares
    national = df["sector_short"].value_counts(normalize=True).reset_index()
    national.columns = ["sector_short", "national_share"]

    merged = local.merge(national, on="sector_short")
    merged["lq"] = merged["local_share"] / merged["national_share"].clip(lower=1e-9)

    lq_pivot = merged.pivot(index=geo_col, columns="sector_short", values="lq").fillna(0)
    return lq_pivot


# ---------------------------------------------------------------------------
# Full feature engineering pipeline
# ---------------------------------------------------------------------------


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Run full feature engineering pipeline.

    Args:
        df: Normalized DataFrame from ingestion layer.

    Returns:
        Feature-enriched DataFrame ready for analysis.
    """
    LOGGER.info("Starting feature engineering pipeline...")
    df = add_ciiu_features(df)
    df = add_sector_labels(df)
    df = add_geographic_features(df)
    LOGGER.info("Feature engineering complete. Shape: %s", df.shape)
    return df
