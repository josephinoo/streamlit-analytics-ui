"""Tests for smart_filter presets, URL sync, and Pandas/Polars preservation."""

from streamlit.testing.v1 import AppTest


def test_smart_filter_with_presets_and_url_sync_pandas_and_polars() -> None:
    script = """
import polars as pl
import streamlit_analytics_ui as sau

df_pd = sau.load_sample_data(n_rows=100, backend="pandas")
out_pd = sau.smart_filter(
    df_pd,
    columns=["country", "category", "revenue"],
    presets={"US Software": {"country": ["United States"], "category": ["Software"]}},
    sync_url=True,
    key_prefix="t_pd",
)
assert type(out_pd).__name__ == "DataFrame"

df_pl = sau.load_sample_data(n_rows=100, backend="polars")
out_pl = sau.smart_filter(
    df_pl,
    columns=["country", "category", "revenue"],
    presets={"US Software": {"country": ["United States"], "category": ["Software"]}},
    sync_url=True,
    key_prefix="t_pl",
)
assert isinstance(out_pl, pl.DataFrame)
"""
    at = AppTest.from_string(script, default_timeout=20)
    at.run()
    assert not at.exception
