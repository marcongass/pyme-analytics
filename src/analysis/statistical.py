"""
Statistical Analysis Module — Costa Rica MEIC PyME Dataset.

Implements all statistical tests with proper assumption checking,
effect size reporting, and methodologically sound interpretations.

Principles:
- Never report p-values without effect sizes
- Always check test assumptions before applying parametric tests
- Distinguish correlation / association / causation / speculation explicitly
- Bootstrap CIs where parametric assumptions fail
"""

from __future__ import annotations

import logging
import warnings
from dataclasses import dataclass, field
from typing import Final, Optional

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import chi2_contingency, kruskal, shapiro, spearmanr
from sklearn.preprocessing import StandardScaler

LOGGER: Final = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------


@dataclass
class ChiSquareResult:
    """Result container for chi-square test of independence."""
    chi2: float
    p_value: float
    dof: int
    cramers_v: float
    effect_size_label: str
    expected_min: float
    assumption_met: bool  # All expected cells >= 5
    interpretation: str


@dataclass
class KruskalResult:
    """Result container for Kruskal-Wallis test."""
    statistic: float
    p_value: float
    eta_squared: float
    effect_size_label: str
    n_groups: int
    group_medians: dict[str, float]
    interpretation: str


@dataclass
class BootstrapCI:
    """Bootstrap confidence interval result."""
    statistic: float
    ci_lower: float
    ci_upper: float
    confidence_level: float
    n_iterations: int
    method: str


@dataclass
class GiniResult:
    """Gini coefficient of concentration."""
    gini: float
    interpretation: str
    top_10_pct_share: float


# ---------------------------------------------------------------------------
# Effect size helpers
# ---------------------------------------------------------------------------


def cramers_v(chi2: float, n: int, dof: int) -> float:
    """Compute Cramér's V effect size for chi-square tests.

    V = sqrt(chi2 / (n * min(r-1, c-1)))
    where dof for Cramér's V = min(rows-1, cols-1)

    Args:
        chi2: Chi-square statistic.
        n: Total sample size.
        dof: Degrees of freedom = min(r-1, c-1).

    Returns:
        Cramér's V in [0, 1].
    """
    return float(np.sqrt(chi2 / (n * max(dof, 1))))


def label_cramers_v(v: float) -> str:
    """Label effect size from Cramér's V (Cohen, 1988 thresholds).

    For df=1: small=0.10, medium=0.30, large=0.50
    We use general thresholds applicable across df.
    """
    if v < 0.10:
        return "negligible"
    if v < 0.30:
        return "small"
    if v < 0.50:
        return "medium"
    return "large"


def eta_squared_kruskal(h_stat: float, n: int, k: int) -> float:
    """Estimate eta-squared from Kruskal-Wallis H statistic.

    eta^2 = (H - k + 1) / (n - k)
    An approximate effect size measure for Kruskal-Wallis.

    Args:
        h_stat: Kruskal-Wallis H statistic.
        n: Total sample size.
        k: Number of groups.

    Returns:
        Eta-squared estimate, clamped to [0, 1].
    """
    result = (h_stat - k + 1) / (n - k)
    return float(np.clip(result, 0.0, 1.0))


def label_eta_squared(eta2: float) -> str:
    """Label effect size from eta-squared (Cohen, 1988)."""
    if eta2 < 0.01:
        return "negligible"
    if eta2 < 0.06:
        return "small"
    if eta2 < 0.14:
        return "medium"
    return "large"


# ---------------------------------------------------------------------------
# Statistical tests
# ---------------------------------------------------------------------------


def chi_square_independence(
    df: pd.DataFrame,
    col_a: str,
    col_b: str,
    alpha: float = 0.05,
) -> ChiSquareResult:
    """Test independence between two categorical variables.

    Assumption check: all expected cell counts >= 5.
    If assumption fails, result is flagged but still reported.

    Args:
        df: DataFrame containing both columns.
        col_a: First categorical column.
        col_b: Second categorical column.
        alpha: Significance threshold.

    Returns:
        ChiSquareResult with statistic, p-value, effect size, and interpretation.
    """
    LOGGER.info("Chi-square test: %s × %s", col_a, col_b)

    ct = pd.crosstab(df[col_a], df[col_b])
    chi2_stat, p_val, dof, expected = chi2_contingency(ct)

    n = int(ct.values.sum())
    # For Cramér's V, dof = min(r-1, c-1)
    cv_dof = min(ct.shape[0] - 1, ct.shape[1] - 1)
    v = cramers_v(chi2_stat, n, cv_dof)
    effect_label = label_cramers_v(v)

    expected_min = float(expected.min())
    assumption_met = expected_min >= 5.0

    if not assumption_met:
        LOGGER.warning(
            "Chi-square assumption violated: min expected cell = %.2f (should be >= 5)",
            expected_min,
        )

    sig = p_val < alpha
    interp = (
        f"{'Statistically significant' if sig else 'No significant'} association "
        f"between {col_a} and {col_b} "
        f"(chi2={chi2_stat:.2f}, p={p_val:.4f}, V={v:.3f}, effect={effect_label}). "
        f"{'Assumption violated: some expected cells < 5.' if not assumption_met else ''}"
    )

    return ChiSquareResult(
        chi2=chi2_stat,
        p_value=p_val,
        dof=dof,
        cramers_v=v,
        effect_size_label=effect_label,
        expected_min=expected_min,
        assumption_met=assumption_met,
        interpretation=interp,
    )


def kruskal_wallis_test(
    df: pd.DataFrame,
    value_col: str,
    group_col: str,
    alpha: float = 0.05,
) -> KruskalResult:
    """Kruskal-Wallis H test for group differences in a continuous variable.

    Non-parametric alternative to one-way ANOVA.
    Used because normality is rarely satisfied in large real-world datasets.

    Args:
        df: DataFrame with value and grouping columns.
        value_col: Numeric column to compare across groups.
        group_col: Categorical grouping column.
        alpha: Significance threshold.

    Returns:
        KruskalResult with statistic, p-value, eta-squared, and interpretation.
    """
    LOGGER.info("Kruskal-Wallis test: %s by %s", value_col, group_col)

    groups = [
        grp[value_col].dropna().values
        for _, grp in df.groupby(group_col, observed=True)
    ]
    groups = [g for g in groups if len(g) > 0]

    if len(groups) < 2:
        raise ValueError(f"Need at least 2 groups; got {len(groups)}")

    h_stat, p_val = kruskal(*groups)
    n = sum(len(g) for g in groups)
    k = len(groups)
    eta2 = eta_squared_kruskal(h_stat, n, k)
    effect_label = label_eta_squared(eta2)

    group_medians = {
        str(name): float(grp[value_col].median())
        for name, grp in df.groupby(group_col, observed=True)
        if len(grp) > 0
    }

    sig = p_val < alpha
    interp = (
        f"{'Significant' if sig else 'No significant'} difference in {value_col} "
        f"across {k} groups of {group_col} "
        f"(H={h_stat:.2f}, p={p_val:.4f}, eta2={eta2:.3f}, effect={effect_label}). "
        f"Note: Kruskal-Wallis detects distributional differences, not only means."
    )

    return KruskalResult(
        statistic=h_stat,
        p_value=p_val,
        eta_squared=eta2,
        effect_size_label=effect_label,
        n_groups=k,
        group_medians=group_medians,
        interpretation=interp,
    )


def bootstrap_proportion_ci(
    successes: int,
    n: int,
    confidence: float = 0.95,
    n_iter: int = 1000,
    seed: int = 42,
) -> BootstrapCI:
    """Bootstrap confidence interval for a proportion.

    Args:
        successes: Number of successes.
        n: Total trials.
        confidence: Confidence level (e.g., 0.95).
        n_iter: Number of bootstrap iterations.
        seed: Random seed for reproducibility.

    Returns:
        BootstrapCI with statistic, lower, upper bounds.
    """
    rng = np.random.default_rng(seed)
    p_hat = successes / n
    boot_samples = rng.binomial(n, p_hat, size=n_iter) / n
    alpha = 1 - confidence
    ci_lower = float(np.percentile(boot_samples, 100 * alpha / 2))
    ci_upper = float(np.percentile(boot_samples, 100 * (1 - alpha / 2)))

    return BootstrapCI(
        statistic=p_hat,
        ci_lower=ci_lower,
        ci_upper=ci_upper,
        confidence_level=confidence,
        n_iterations=n_iter,
        method="percentile bootstrap",
    )


# ---------------------------------------------------------------------------
# Concentration metrics
# ---------------------------------------------------------------------------


def gini_coefficient(values: np.ndarray) -> GiniResult:
    """Compute Gini coefficient for a distribution of counts.

    Gini = 0: perfect equality (all units have same count)
    Gini = 1: perfect concentration (all count in one unit)

    Args:
        values: Array of non-negative counts (e.g., PyMEs per canton).

    Returns:
        GiniResult with coefficient and interpretation.
    """
    values = np.array(values, dtype=float)
    values = values[values >= 0]
    values = np.sort(values)
    n = len(values)
    if n == 0 or values.sum() == 0:
        return GiniResult(gini=0.0, interpretation="No data", top_10_pct_share=0.0)

    # Standard Gini formula
    index = np.arange(1, n + 1)
    gini = float((2 * np.sum(index * values)) / (n * values.sum()) - (n + 1) / n)
    gini = float(np.clip(gini, 0.0, 1.0))

    # Top 10% share
    top_10_count = max(1, int(np.ceil(n * 0.10)))
    top_10_share = float(values[-top_10_count:].sum() / values.sum())

    if gini < 0.30:
        label = "low concentration (relatively uniform distribution)"
    elif gini < 0.50:
        label = "moderate concentration"
    elif gini < 0.70:
        label = "high concentration"
    else:
        label = "very high concentration (extreme inequality)"

    interp = f"Gini={gini:.3f}: {label}. Top 10% of units hold {top_10_share:.1%} of total."

    return GiniResult(gini=gini, interpretation=interp, top_10_pct_share=top_10_share)


def sector_hhi_by_province(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Herfindahl-Hirschman Index of sector concentration per province.

    Args:
        df: Clean DataFrame with 'sector_short' and 'provincia' columns.

    Returns:
        DataFrame with province, HHI, dominant sector, and interpretation.
    """
    from src.transformation.features import herfindahl_hirschman_index

    rows = []
    for prov, grp in df.groupby("provincia", observed=True):
        shares = grp["sector_short"].value_counts(normalize=True)
        hhi = herfindahl_hirschman_index(shares.values)
        dominant = shares.index[0] if len(shares) > 0 else None
        rows.append(
            {
                "provincia": str(prov),
                "hhi": hhi,
                "dominant_sector": dominant,
                "n_sectors": int(grp["sector"].nunique()),
                "total_pymes": len(grp),
            }
        )

    result = pd.DataFrame(rows).sort_values("hhi", ascending=False)
    result["hhi_label"] = result["hhi"].apply(
        lambda h: "low" if h < 0.15 else ("moderate" if h < 0.25 else "high")
    )
    return result


# ---------------------------------------------------------------------------
# Summary stats
# ---------------------------------------------------------------------------


def compute_summary_statistics(df: pd.DataFrame) -> dict[str, object]:
    """Compute key descriptive statistics for the executive summary.

    Args:
        df: Feature-enriched DataFrame.

    Returns:
        Dictionary of key statistics.
    """
    total = len(df)
    sector_dist = df["sector_short"].value_counts()
    tamano_dist = df["tamano"].value_counts()
    province_dist = df["provincia"].value_counts()

    # National micro-enterprise proportion with bootstrap CI
    micro_count = int((df["tamano"] == "Micro").sum())
    micro_ci = bootstrap_proportion_ci(micro_count, total)

    # Most concentrated sector (by % of total)
    top_sector = sector_dist.index[0]
    top_sector_pct = sector_dist.iloc[0] / total

    # Most active province
    top_province = province_dist.index[0]
    top_province_pct = province_dist.iloc[0] / total

    # Number of distinct cantons and sectors
    n_cantons = df["canton"].nunique()
    n_sectors = df["sector"].nunique()
    n_ciiu_codes = df["ciiu_code"].nunique() if "ciiu_code" in df.columns else None

    return {
        "total_pymes": total,
        "n_provinces": df["provincia"].nunique(),
        "n_cantons": n_cantons,
        "n_sectors": n_sectors,
        "n_ciiu_codes": n_ciiu_codes,
        "top_sector": top_sector,
        "top_sector_pct": top_sector_pct,
        "top_province": top_province,
        "top_province_pct": top_province_pct,
        "micro_pct": micro_count / total,
        "micro_ci_lower": micro_ci.ci_lower,
        "micro_ci_upper": micro_ci.ci_upper,
        "pequena_pct": (df["tamano"] == "Pequeña").sum() / total,
        "mediana_pct": (df["tamano"] == "Mediana").sum() / total,
        "condicion_aprobado_pct": (df["condicion_pyme"] == "Aprobado").sum() / total,
    }
