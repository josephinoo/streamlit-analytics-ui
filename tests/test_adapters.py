"""Tests for DataFrameAdapter (Pandas & Polars) and edge cases."""

import pandas as pd
import polars as pl
import pytest

from streamlit_analytics_ui.adapters.dataframe import (
    detect_backend,
    get_columns_by_kind,
    get_schema,
    row_count,
    sample_dataframe,
    validate_columns,
)
from streamlit_analytics_ui.exceptions import InvalidColumnError, UnsupportedDataFrameError


def test_detect_backend_pandas_and_polars() -> None:
    pdf = pd.DataFrame({"a": [1, 2]})
    pldf = pl.DataFrame({"a": [1, 2]})
    assert detect_backend(pdf) == "pandas"
    assert detect_backend(pldf) == "polars"

    with pytest.raises(UnsupportedDataFrameError):
        detect_backend({"a": [1, 2]})


def test_schema_classification_pandas_and_polars() -> None:
    pdf = pd.DataFrame(
        {
            "num": [1.0, 2.0],
            "cat": ["x", "y"],
            "flag": [True, False],
            "dt": pd.to_datetime(["2025-01-01", "2025-01-02"]),
        }
    )
    pldf = pl.from_pandas(pdf)

    for df in (pdf, pldf):
        assert get_columns_by_kind(df, "numeric") == ["num"]
        assert get_columns_by_kind(df, "categorical") == ["cat"]
        assert get_columns_by_kind(df, "boolean") == ["flag"]
        assert get_columns_by_kind(df, "datetime") == ["dt"]
        assert len(get_schema(df)) == 4


def test_validate_columns_raises() -> None:
    pdf = pd.DataFrame({"a": [1, 2]})
    with pytest.raises(InvalidColumnError):
        validate_columns(pdf, ["missing_col"])


def test_empty_dataframe_and_sampling() -> None:
    empty_pdf = pd.DataFrame({"a": pd.Series(dtype="float64")})
    assert row_count(empty_pdf) == 0
    sampled, was_sampled = sample_dataframe(empty_pdf, max_rows=100)
    assert not was_sampled
    assert len(sampled) == 0

    big_pl = pl.DataFrame({"a": list(range(500))})
    sampled_pl, was_sampled_pl = sample_dataframe(big_pl, max_rows=100, seed=42)
    assert was_sampled_pl
    assert len(sampled_pl) == 100
