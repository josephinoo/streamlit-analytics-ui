"""Unified DataFrame adapter for Pandas and Polars."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np
import pandas as pd

from streamlit_analytics_ui.exceptions import InvalidColumnError, UnsupportedDataFrameError

BackendType = Literal["pandas", "polars"]
ColumnKind = Literal["numeric", "categorical", "datetime", "boolean", "other"]


@dataclass(frozen=True)
class ColumnSchema:
    """Metadata describing a single DataFrame column."""

    name: str
    dtype: str
    kind: ColumnKind


def detect_backend(data: Any) -> BackendType:
    """Detect whether `data` is a Pandas or Polars DataFrame without requiring Polars."""
    if isinstance(data, pd.DataFrame):
        return "pandas"
    cls_module = getattr(type(data), "__module__", "")
    cls_name = getattr(type(data), "__name__", "")
    if cls_module.startswith("polars") and cls_name == "DataFrame":
        return "polars"
    raise UnsupportedDataFrameError(
        f"Expected a pandas.DataFrame or polars.DataFrame, got {type(data).__name__}."
    )


def _classify_pandas_dtype(dtype: Any) -> ColumnKind:
    if pd.api.types.is_bool_dtype(dtype):
        return "boolean"
    if pd.api.types.is_numeric_dtype(dtype):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(dtype):
        return "datetime"
    return "categorical"


def _classify_polars_dtype(dtype_str: str) -> ColumnKind:
    lower = dtype_str.lower()
    if lower == "boolean" or lower == "bool":
        return "boolean"
    if any(t in lower for t in ("int", "uint", "float", "decimal")):
        return "numeric"
    if any(t in lower for t in ("date", "datetime", "time")):
        return "datetime"
    return "categorical"


def get_schema(data: Any) -> list[ColumnSchema]:
    """Return column schemas for a Pandas or Polars DataFrame."""
    backend = detect_backend(data)
    if backend == "pandas":
        return [
            ColumnSchema(
                name=str(col),
                dtype=str(data[col].dtype),
                kind=_classify_pandas_dtype(data[col].dtype),
            )
            for col in data.columns
        ]
    return [
        ColumnSchema(
            name=name,
            dtype=str(dtype),
            kind=_classify_polars_dtype(str(dtype)),
        )
        for name, dtype in data.schema.items()
    ]


def get_columns_by_kind(data: Any, kind: ColumnKind) -> list[str]:
    """Return column names matching a given semantic kind."""
    return [col.name for col in get_schema(data) if col.kind == kind]


def validate_columns(data: Any, columns: list[str]) -> None:
    """Ensure all requested columns exist in the DataFrame."""
    existing = set(get_column_names(data))
    missing = [c for c in columns if c not in existing]
    if missing:
        raise InvalidColumnError(f"Columns not found in DataFrame: {missing}")


def get_column_names(data: Any) -> list[str]:
    """Return column names as strings."""
    backend = detect_backend(data)
    if backend == "pandas":
        return [str(c) for c in data.columns]
    return list(data.columns)


def row_count(data: Any) -> int:
    """Return number of rows."""
    detect_backend(data)
    return int(len(data))


def col_count(data: Any) -> int:
    """Return number of columns."""
    detect_backend(data)
    return int(data.shape[1])


def memory_usage_bytes(data: Any) -> int:
    """Return approximate memory usage in bytes."""
    backend = detect_backend(data)
    if backend == "pandas":
        return int(data.memory_usage(deep=True).sum())
    return int(data.estimated_size())


def to_pandas(data: Any, columns: list[str] | None = None) -> pd.DataFrame:
    """Convert to Pandas DataFrame, optionally selecting only needed columns."""
    backend = detect_backend(data)
    if columns is not None:
        validate_columns(data, columns)
    if backend == "pandas":
        return data[columns] if columns is not None else data
    subset = data.select(columns) if columns is not None else data
    return subset.to_pandas()


def sample_dataframe(
    data: Any,
    max_rows: int = 10_000,
    seed: int = 42,
) -> tuple[Any, bool]:
    """Deterministically sample a DataFrame if it exceeds `max_rows`.

    Returns (sampled_df, was_sampled).
    """
    backend = detect_backend(data)
    n = len(data)
    if n <= max_rows or max_rows <= 0:
        return data, False
    if backend == "pandas":
        return data.sample(n=max_rows, random_state=seed), True
    return data.sample(n=max_rows, seed=seed), True


def to_numpy_1d(data: Any, column: str, dropna: bool = True) -> np.ndarray:
    """Extract a single column as a 1D NumPy array."""
    validate_columns(data, [column])
    backend = detect_backend(data)
    if backend == "pandas":
        series = data[column].dropna() if dropna else data[column]
        return np.asarray(series.to_numpy())
    series = data[column].drop_nulls() if dropna else data[column]
    return np.asarray(series.to_numpy())
