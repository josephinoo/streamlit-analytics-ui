"""Scale helpers: Polars LazyFrame collection and optional DuckDB SQL pushdown."""

from __future__ import annotations

from typing import Any

import pandas as pd


def collect_lazy(data: Any, max_rows: int | None = None) -> Any:
    """Collect a Polars LazyFrame (with optional row limit), or return eager DataFrames as-is."""
    cls_module = getattr(type(data), "__module__", "")
    cls_name = getattr(type(data), "__name__", "")
    if cls_module.startswith("polars") and cls_name == "LazyFrame":
        lf = data.limit(max_rows) if max_rows is not None else data
        return lf.collect()
    return data


def query_sql(data: Any, sql: str, table_name: str = "data") -> pd.DataFrame:
    """Execute a SQL query against a Pandas/Polars DataFrame using optional DuckDB."""
    try:
        import duckdb
    except ImportError as exc:
        raise ImportError(
            "duckdb is required for SQL pushdown queries. "
            "Install with: pip install duckdb"
        ) from exc

    con = duckdb.connect(database=":memory:")
    try:
        con.register(table_name, data)
        return con.execute(sql).df()
    finally:
        con.close()
