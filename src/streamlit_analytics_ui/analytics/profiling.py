"""Pure analytical data profiling."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from streamlit_analytics_ui.adapters.dataframe import (
    col_count,
    detect_backend,
    get_schema,
    memory_usage_bytes,
    row_count,
    to_numpy_1d,
)


@dataclass(frozen=True)
class DatasetOverview:
    """High-level dataset profile."""

    rows: int
    columns: int
    memory_bytes: int
    duplicate_rows: int
    total_missing_cells: int
    missing_pct: float
    constant_columns: list[str]


@dataclass(frozen=True)
class ColumnProfile:
    """Per-column statistical & quality profile."""

    name: str
    dtype: str
    kind: str
    non_null_count: int
    null_count: int
    null_pct: float
    unique_count: int
    is_constant: bool
    mean: float | None = None
    std: float | None = None
    min_val: float | None = None
    p50: float | None = None
    max_val: float | None = None
    outlier_count_iqr: int | None = None


def profile_dataset(data: Any) -> tuple[DatasetOverview, list[ColumnProfile]]:
    """Compute dataset overview and per-column profiles for Pandas or Polars."""
    backend = detect_backend(data)
    n_rows = row_count(data)
    n_cols = col_count(data)
    mem_bytes = memory_usage_bytes(data)

    if n_rows == 0:
        overview = DatasetOverview(
            rows=0,
            columns=n_cols,
            memory_bytes=mem_bytes,
            duplicate_rows=0,
            total_missing_cells=0,
            missing_pct=0.0,
            constant_columns=[],
        )
        return overview, []

    if backend == "pandas":
        dup_rows = int(data.duplicated().sum())
    else:
        dup_rows = int(n_rows - data.unique().height)

    profiles: list[ColumnProfile] = []
    total_missing = 0
    constant_cols: list[str] = []

    for col_schema in get_schema(data):
        name = col_schema.name
        if backend == "pandas":
            series = data[name]
            null_cnt = int(series.isna().sum())
            unique_cnt = int(series.nunique(dropna=True))
        else:
            series = data[name]
            null_cnt = int(series.null_count())
            unique_cnt = int(series.drop_nulls().n_unique())

        non_null = n_rows - null_cnt
        null_pct = (null_cnt / n_rows) * 100.0 if n_rows > 0 else 0.0
        is_const = unique_cnt <= 1
        if is_const:
            constant_cols.append(name)
        total_missing += null_cnt

        mean_v = std_v = min_v = p50_v = max_v = None
        outlier_cnt = None

        if col_schema.kind == "numeric" and non_null > 0:
            arr = to_numpy_1d(data, name, dropna=True).astype(float)
            if len(arr) > 0:
                mean_v = float(np.mean(arr))
                std_v = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
                q25, p50_v, q75 = (float(x) for x in np.percentile(arr, [25, 50, 75]))
                min_v = float(np.min(arr))
                max_v = float(np.max(arr))
                iqr = q75 - q25
                if iqr > 0:
                    lower = q25 - 1.5 * iqr
                    upper = q75 + 1.5 * iqr
                    outlier_cnt = int(np.sum((arr < lower) | (arr > upper)))
                else:
                    outlier_cnt = 0

        profiles.append(
            ColumnProfile(
                name=name,
                dtype=col_schema.dtype,
                kind=col_schema.kind,
                non_null_count=non_null,
                null_count=null_cnt,
                null_pct=round(null_pct, 2),
                unique_count=unique_cnt,
                is_constant=is_const,
                mean=mean_v,
                std=std_v,
                min_val=min_v,
                p50=p50_v,
                max_val=max_v,
                outlier_count_iqr=outlier_cnt,
            )
        )

    total_cells = n_rows * n_cols
    missing_pct = (total_missing / total_cells) * 100.0 if total_cells > 0 else 0.0

    overview = DatasetOverview(
        rows=n_rows,
        columns=n_cols,
        memory_bytes=mem_bytes,
        duplicate_rows=dup_rows,
        total_missing_cells=total_missing,
        missing_pct=round(missing_pct, 2),
        constant_columns=constant_cols,
    )
    return overview, profiles


def profiles_to_dataframe(profiles: list[ColumnProfile]) -> pd.DataFrame:
    """Convert column profiles to a clean Pandas DataFrame for display."""
    if not profiles:
        return pd.DataFrame()
    return pd.DataFrame([p.__dict__ for p in profiles])
