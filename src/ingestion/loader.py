"""
Data Ingestion Module — Costa Rica MEIC PyME Dataset.

Provides industrial-grade loading, schema validation, and initial
cleaning of the monthly active PyME registry CSV exported by DIGEPYME.

Architecture: Staging layer (raw → typed, normalized schema).
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Final

import pandas as pd
import yaml

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LOGGER: Final = logging.getLogger(__name__)

RAW_TO_CLEAN: Final[dict[str, str]] = {
    "N°": "numero",
    "ID PYME": "id_pyme",
    "NOMBRE": "nombre",
    "IDENTIFICACIÓN": "identificacion",
    "SECTOR": "sector",
    "TAMAÑO": "tamano",
    "CONDICIÓN PYME": "condicion_pyme",
    "DESCRIPCIÓN DE LA ACTIVIDAD": "descripcion_actividad",
    "ACTIVIDAD CIIU": "actividad_ciiu",
    "PROVINCIA": "provincia",
    "CANTÓN": "canton",
    "DISTRITO": "distrito",
    "REGIÓN": "region",
}

TAMANO_DTYPE: Final = pd.CategoricalDtype(
    categories=["Micro", "Pequeña", "Mediana"], ordered=True
)

KNOWN_SECTORS: Final[frozenset[str]] = frozenset(
    [
        "Industria Manufacturera",
        "Servicios que NO son Tec. Inf.",
        "Comercial",
        "Servicios de Tecnologías de Información. Creado el18/05/2012",
        "Turismo. Decreto 39295-MEIC",
        "Artesanía de manufactura",
        "Artesanía de servicios",
        "Economía Social",
    ]
)

KNOWN_PROVINCES: Final[frozenset[str]] = frozenset(
    ["San José", "Heredia", "Cartago", "Alajuela", "Guanacaste", "Puntarenas", "Limón"]
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def load_config(config_path: str | Path) -> dict:
    """Load YAML configuration file.

    Args:
        config_path: Absolute or relative path to the YAML config file.

    Returns:
        Dictionary of configuration values.
    """
    with open(config_path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_raw(raw_path: str | Path, encoding: str = "utf-8") -> pd.DataFrame:
    """Load the raw MEIC PyME CSV with correct header handling.

    The CSV has a two-row header block:
      - Row 0: Report title block (merged cells)
      - Row 1: Actual column names
    skiprows=1 skips the title block so Row 1 becomes the header.

    Args:
        raw_path: Path to the raw CSV file.
        encoding: File encoding (default: utf-8).

    Returns:
        DataFrame with original column names, raw dtypes.

    Raises:
        FileNotFoundError: If the CSV path does not exist.
        ValueError: If required columns are missing from the loaded file.
    """
    path = Path(raw_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw CSV not found: {path}")

    LOGGER.info("Loading raw CSV from %s", path)

    df = pd.read_csv(
        path,
        skiprows=1,
        encoding=encoding,
        low_memory=False,
        dtype=str,  # Load everything as string first — prevents silent coercions
    )

    LOGGER.info("Loaded %d rows × %d columns", *df.shape)

    # Strip whitespace from all column names
    df.columns = df.columns.str.strip()

    # Validate expected columns are present
    expected = set(RAW_TO_CLEAN.keys())
    actual = set(df.columns)
    missing = expected - actual
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    return df


def normalize_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to snake_case and apply correct dtypes.

    Args:
        df: Raw DataFrame from load_raw().

    Returns:
        DataFrame with snake_case columns and appropriate dtypes.
    """
    LOGGER.info("Normalizing schema to snake_case")

    # Rename columns
    df = df.rename(columns=RAW_TO_CLEAN)

    # Strip leading/trailing whitespace from all string columns
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # Numeric casting with error coercion
    df["numero"] = pd.to_numeric(df["numero"], errors="coerce").astype("Int64")
    df["id_pyme"] = pd.to_numeric(df["id_pyme"], errors="coerce").astype("Int64")

    # Ordered categorical for company size
    df["tamano"] = pd.Categorical(
        df["tamano"], categories=["Micro", "Pequeña", "Mediana"], ordered=True
    )

    # Unordered categoricals for low-cardinality string columns
    for col in ["sector", "condicion_pyme", "provincia", "region"]:
        df[col] = df[col].astype("category")

    LOGGER.info("Schema normalized. dtypes applied.")
    return df


def validate_schema(df: pd.DataFrame) -> dict[str, list[str]]:
    """Run schema-level validation checks.

    Args:
        df: Schema-normalized DataFrame.

    Returns:
        Dictionary mapping check_name → list of error messages (empty = pass).
    """
    issues: dict[str, list[str]] = {}

    # Check 1: No fully duplicate rows
    dup_count = df.duplicated().sum()
    issues["duplicate_rows"] = (
        [f"{dup_count} fully duplicate rows found"] if dup_count > 0 else []
    )

    # Check 2: id_pyme uniqueness
    dup_ids = df["id_pyme"].duplicated().sum()
    issues["duplicate_id_pyme"] = (
        [f"{dup_ids} duplicate id_pyme values"] if dup_ids > 0 else []
    )

    # Check 3: Known sector values
    unknown_sectors = set(df["sector"].cat.categories) - KNOWN_SECTORS
    issues["unknown_sectors"] = (
        [f"Unknown sectors: {unknown_sectors}"] if unknown_sectors else []
    )

    # Check 4: Known provinces
    unknown_provs = set(df["provincia"].cat.categories) - KNOWN_PROVINCES
    issues["unknown_provinces"] = (
        [f"Unknown provinces: {unknown_provs}"] if unknown_provs else []
    )

    # Check 5: Null counts in critical columns
    critical_cols = ["id_pyme", "sector", "tamano", "provincia", "canton"]
    for col in critical_cols:
        null_count = df[col].isna().sum()
        if null_count > 0:
            issues.setdefault("critical_nulls", []).append(
                f"{col}: {null_count} nulls"
            )

    # Log results
    passed = sum(1 for v in issues.values() if not v)
    failed = sum(1 for v in issues.values() if v)
    LOGGER.info("Schema validation: %d passed, %d failed", passed, failed)
    for check, errors in issues.items():
        for err in errors:
            LOGGER.warning("VALIDATION FAIL [%s]: %s", check, err)

    return issues


def ingest(
    raw_path: str | Path,
    encoding: str = "utf-8",
) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Full ingestion pipeline: load → normalize → validate.

    Args:
        raw_path: Path to the raw CSV file.
        encoding: File encoding.

    Returns:
        Tuple of (clean DataFrame, validation issues dictionary).
    """
    df_raw = load_raw(raw_path, encoding=encoding)
    df_normalized = normalize_schema(df_raw)
    validation_issues = validate_schema(df_normalized)
    return df_normalized, validation_issues


# ---------------------------------------------------------------------------
# CLI helper (run as a script)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    import sys

    raw = sys.argv[1] if len(sys.argv) > 1 else "data-raw/Reporte-Mensual-Empresas-Activas-al-28-de-febrero-2026-FEBRERO.csv"
    df, issues = ingest(raw)
    print(f"\nLoaded: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"Validation issues: {sum(len(v) for v in issues.values())}")
    print(df.dtypes)
