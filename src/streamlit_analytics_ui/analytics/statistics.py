"""Pure statistical analysis: correlation, normality, hypothesis testing, confidence intervals."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np
import pandas as pd
from scipy import stats

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    to_numpy_1d,
    to_pandas,
    validate_columns,
)


@dataclass(frozen=True)
class NormalityResult:
    """Result of a normality test with explicit sample-size assumptions."""

    column: str
    test_name: str
    statistic: float
    p_value: float
    is_normal_at_05: bool
    note: str


@dataclass(frozen=True)
class HypothesisTestResult:
    """Result of a two-group comparison test."""

    test_name: str
    group_a: str
    group_b: str
    statistic: float
    p_value: float
    mean_diff: float
    ci_95_low: float
    ci_95_high: float
    note: str


def compute_correlation_matrix(
    data: Any,
    columns: list[str] | None = None,
    method: Literal["pearson", "spearman"] = "pearson",
) -> pd.DataFrame:
    """Compute correlation matrix for numeric columns."""
    num_cols = columns if columns is not None else get_columns_by_kind(data, "numeric")
    if len(num_cols) < 2:
        return pd.DataFrame()
    validate_columns(data, num_cols)
    pdf = to_pandas(data, num_cols)
    return pdf.corr(method=method)


def top_correlated_pairs(corr_matrix: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Extract top correlated column pairs (excluding self-correlation)."""
    if corr_matrix.empty or corr_matrix.shape[0] < 2:
        return pd.DataFrame(columns=["column_a", "column_b", "correlation"])

    pairs = []
    cols = list(corr_matrix.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            val = corr_matrix.iloc[i, j]
            if pd.notna(val):
                pairs.append(
                    {"column_a": cols[i], "column_b": cols[j], "correlation": float(val)}
                )
    if not pairs:
        return pd.DataFrame(columns=["column_a", "column_b", "correlation"])
    res = pd.DataFrame(pairs)
    res["abs_corr"] = res["correlation"].abs()
    return res.sort_values("abs_corr", ascending=False).drop(columns=["abs_corr"]).head(top_n).reset_index(drop=True)


def test_normality(data: Any, column: str, seed: int = 42) -> NormalityResult:
    """Run Shapiro-Wilk (n <= 5000) or D'Agostino-Pearson (n > 5000) normality test."""
    arr = to_numpy_1d(data, column, dropna=True).astype(float)
    n = len(arr)
    if n < 8:
        return NormalityResult(
            column=column,
            test_name="insufficient_sample",
            statistic=float("nan"),
            p_value=float("nan"),
            is_normal_at_05=False,
            note="At least 8 non-null observations are required.",
        )
    if n <= 5000:
        stat, p_val = stats.shapiro(arr)
        return NormalityResult(
            column=column,
            test_name="Shapiro-Wilk",
            statistic=float(stat),
            p_value=float(p_val),
            is_normal_at_05=bool(p_val >= 0.05),
            note="Shapiro-Wilk is sensitive to minor deviations at large n.",
        )
    # For n > 5000, use D'Agostino-Pearson
    stat, p_val = stats.normaltest(arr)
    return NormalityResult(
        column=column,
        test_name="D'Agostino-Pearson",
        statistic=float(stat),
        p_value=float(p_val),
        is_normal_at_05=bool(p_val >= 0.05),
        note="Large-sample test; small practical deviations can still yield p < 0.05.",
    )


def compare_two_groups(
    data: Any,
    value_col: str,
    group_col: str,
    group_a: Any,
    group_b: Any,
    parametric: bool = True,
) -> HypothesisTestResult:
    """Compare two groups using Welch's t-test or Mann-Whitney U with 95% mean CI."""
    validate_columns(data, [value_col, group_col])
    pdf = to_pandas(data, [value_col, group_col]).dropna()
    a = pdf.loc[pdf[group_col] == group_a, value_col].to_numpy(dtype=float)
    b = pdf.loc[pdf[group_col] == group_b, value_col].to_numpy(dtype=float)

    if len(a) < 2 or len(b) < 2:
        raise ValueError("Each group must have at least 2 non-null observations.")

    mean_diff = float(np.mean(a) - np.mean(b))
    se = float(np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b)))
    ci_low = mean_diff - 1.96 * se
    ci_high = mean_diff + 1.96 * se

    if parametric:
        stat, p_val = stats.ttest_ind(a, b, equal_var=False)
        test_name = "Welch's t-test"
        note = "Assumes independent observations and approximate normality of group means."
    else:
        stat, p_val = stats.mannwhitneyu(a, b, alternative="two-sided")
        test_name = "Mann-Whitney U"
        note = "Non-parametric rank test; does not assume normality."

    return HypothesisTestResult(
        test_name=test_name,
        group_a=str(group_a),
        group_b=str(group_b),
        statistic=float(stat),
        p_value=float(p_val),
        mean_diff=mean_diff,
        ci_95_low=ci_low,
        ci_95_high=ci_high,
        note=note,
    )
