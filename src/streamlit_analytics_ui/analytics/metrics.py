"""Pure analytical KPI & metric computation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

from streamlit_analytics_ui.adapters.dataframe import (
    detect_backend,
    get_columns_by_kind,
    to_numpy_1d,
    validate_columns,
)

AggFunc = Literal["sum", "mean", "median", "count", "min", "max"]


@dataclass(frozen=True)
class MetricSummary:
    """Computed KPI summary for a single metric."""

    name: str
    value: float
    delta: float | None = None
    delta_pct: float | None = None
    target: float | None = None
    target_attainment_pct: float | None = None
    sparkline: list[float] | None = None


def _aggregate(arr: np.ndarray, agg: AggFunc) -> float:
    if len(arr) == 0:
        return 0.0
    if agg == "sum":
        return float(np.sum(arr))
    if agg == "mean":
        return float(np.mean(arr))
    if agg == "median":
        return float(np.median(arr))
    if agg == "count":
        return float(len(arr))
    if agg == "min":
        return float(np.min(arr))
    if agg == "max":
        return float(np.max(arr))
    raise ValueError(f"Unsupported aggregation: {agg}")


def compute_metric_summary(
    data: Any,
    column: str,
    agg: AggFunc = "sum",
    comparison: Literal["previous_period", "none"] = "none",
    date_column: str | None = None,
    target: float | None = None,
    sparkline_bins: int = 12,
) -> MetricSummary:
    """Compute KPI value, optional period-over-period delta, target attainment, and sparkline."""
    validate_columns(data, [column])
    arr = to_numpy_1d(data, column, dropna=True).astype(float)
    value = _aggregate(arr, agg)

    delta: float | None = None
    delta_pct: float | None = None
    sparkline: list[float] | None = None

    if len(arr) >= 4:
        # Build a compact sparkline from equal-sized bins
        bins = min(sparkline_bins, len(arr))
        chunks = np.array_split(arr, bins)
        sparkline = [_aggregate(c, agg) for c in chunks if len(c) > 0]

    if comparison == "previous_period" and len(arr) >= 2:
        # If a date column exists (or is provided), split chronologically by midpoint
        if date_column is None:
            dt_cols = get_columns_by_kind(data, "datetime")
            date_column = dt_cols[0] if dt_cols else None

        if date_column is not None:
            backend = detect_backend(data)
            if backend == "pandas":
                ordered = data[[date_column, column]].dropna().sort_values(date_column)
                ordered_arr = ordered[column].to_numpy(dtype=float)
            else:
                ordered = data.select([date_column, column]).drop_nulls().sort(date_column)
                ordered_arr = ordered[column].to_numpy().astype(float)
        else:
            ordered_arr = arr

        if len(ordered_arr) >= 2:
            mid = len(ordered_arr) // 2
            prev_val = _aggregate(ordered_arr[:mid], agg)
            curr_val = _aggregate(ordered_arr[mid:], agg)
            delta = curr_val - prev_val
            if prev_val != 0:
                delta_pct = (delta / abs(prev_val)) * 100.0

    target_attainment_pct: float | None = None
    if target is not None and target != 0:
        target_attainment_pct = (value / target) * 100.0

    return MetricSummary(
        name=column,
        value=value,
        delta=delta,
        delta_pct=delta_pct,
        target=target,
        target_attainment_pct=target_attainment_pct,
        sparkline=sparkline,
    )
