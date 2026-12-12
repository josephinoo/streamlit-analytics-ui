"""Pure data quality assessment and distribution drift."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
from scipy import stats

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    to_numpy_1d,
    validate_columns,
)
from streamlit_analytics_ui.analytics.profiling import profile_dataset


@dataclass(frozen=True)
class QualityReport:
    """Composite data quality report."""

    score: float  # 0 to 100
    rows: int
    columns: int
    missing_pct: float
    duplicate_rows: int
    constant_columns: list[str]
    high_missing_columns: list[str]
    issues: list[str]


def evaluate_data_quality(data: Any, missing_threshold_pct: float = 10.0) -> QualityReport:
    """Compute a 0-100 data quality score and list actionable issues."""
    overview, profiles = profile_dataset(data)
    if overview.rows == 0:
        return QualityReport(
            score=0.0,
            rows=0,
            columns=overview.columns,
            missing_pct=0.0,
            duplicate_rows=0,
            constant_columns=[],
            high_missing_columns=[],
            issues=["Dataset is empty (0 rows)."],
        )

    high_missing = [p.name for p in profiles if p.null_pct >= missing_threshold_pct]
    dup_pct = (overview.duplicate_rows / overview.rows) * 100.0

    # Simple, transparent penalty model
    penalty = 0.0
    penalty += min(40.0, overview.missing_pct * 1.5)
    penalty += min(25.0, dup_pct * 1.5)
    penalty += min(20.0, len(overview.constant_columns) * 5.0)
    penalty += min(15.0, len(high_missing) * 5.0)
    score = max(0.0, round(100.0 - penalty, 1))

    issues: list[str] = []
    if overview.missing_pct > 0:
        issues.append(f"{overview.missing_pct:.2f}% of all cells are missing.")
    if overview.duplicate_rows > 0:
        issues.append(f"{overview.duplicate_rows:,} duplicate rows detected ({dup_pct:.2f}%).")
    if overview.constant_columns:
        issues.append(f"Constant columns with <=1 unique value: {overview.constant_columns}")
    if high_missing:
        issues.append(
            f"Columns exceeding {missing_threshold_pct:.0f}% missing: {high_missing}"
        )

    return QualityReport(
        score=score,
        rows=overview.rows,
        columns=overview.columns,
        missing_pct=overview.missing_pct,
        duplicate_rows=overview.duplicate_rows,
        constant_columns=overview.constant_columns,
        high_missing_columns=high_missing,
        issues=issues,
    )


def detect_distribution_drift(
    reference: Any,
    current: Any,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Compare numeric distributions between reference and current data via 2-sample KS test."""
    num_cols = columns if columns is not None else get_columns_by_kind(reference, "numeric")
    validate_columns(reference, num_cols)
    validate_columns(current, num_cols)

    rows = []
    for col in num_cols:
        ref_arr = to_numpy_1d(reference, col, dropna=True).astype(float)
        cur_arr = to_numpy_1d(current, col, dropna=True).astype(float)
        if len(ref_arr) < 2 or len(cur_arr) < 2:
            continue
        ks_stat, p_val = stats.ks_2samp(ref_arr, cur_arr)
        rows.append(
            {
                "column": col,
                "ks_statistic": round(float(ks_stat), 4),
                "p_value": round(float(p_val), 6),
                "drift_detected_at_05": bool(p_val < 0.05),
            }
        )
    return pd.DataFrame(rows)


def validate_with_pandera(data: Any, schema: Any) -> Any:
    """Validate a Pandas or Polars DataFrame using an optional Pandera schema."""
    try:
        import pandera  # noqa: F401
    except ImportError as exc:
        raise ImportError(
            "pandera is required for schema validation. "
            "Install with: pip install 'streamlit-analytics-ui[quality]'"
        ) from exc
    return schema.validate(data)
