"""Tests for Executive BI & Banking components (waterfall, funnel, cohort, pareto, geo, pivot, alerts)."""

from streamlit.testing.v1 import AppTest


def test_executive_components_render_without_exceptions() -> None:
    script = """
import pandas as pd
import polars as pl
import streamlit_analytics_ui as sau

df = sau.load_sample_data(n_rows=150)

sau.waterfall_explorer(
    labels=["Gross Revenue", "COGS", "OpEx", "Net Profit"],
    values=[1000.0, -350.0, -250.0, 400.0],
    measures=["absolute", "relative", "relative", "total"],
)
sau.funnel_explorer(
    stages=["Visited", "Signed Up", "KYC Verified", "Funded"],
    values=[10000, 4200, 2900, 1850],
)

cohort_df = pd.DataFrame({
    "cohort": ["2025-01", "2025-01", "2025-02", "2025-02"],
    "period": ["M0", "M1", "M0", "M1"],
    "retention": [100.0, 72.0, 100.0, 78.0],
})
sau.cohort_heatmap(cohort_df, cohort_col="cohort", period_col="period", value_col="retention")

sau.pareto_explorer(df, category="country", value="revenue")
sau.geo_explorer(pl.from_pandas(df), location_col="country", value_col="revenue")
sau.pivot_explorer(df, rows="country", columns="category", values="revenue", agg="sum")
sau.alert_banner([
    {"label": "NPL Ratio", "value": 1.8, "warn": 2.5, "critical": 4.0, "direction": "above"},
    {"label": "Liquidity Coverage", "value": 105.0, "warn": 110.0, "critical": 100.0, "direction": "below"},
])
"""
    at = AppTest.from_string(script, default_timeout=30)
    at.run()
    assert not at.exception
