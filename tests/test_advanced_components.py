"""Tests for Blocks 2-6: visualizations, hypothesis tester, ML curves, drift, and enhanced table."""

import numpy as np
from streamlit.testing.v1 import AppTest

from streamlit_analytics_ui.analytics.ml import (
    compute_regression_residuals,
    compute_roc_pr_curves,
)


def test_ml_curves_and_regression_residuals() -> None:
    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_score = np.array([0.1, 0.3, 0.8, 0.9, 0.4, 0.7])
    curves = compute_roc_pr_curves(y_true, y_score)
    assert 0.5 <= curves.roc_auc <= 1.0
    assert 0.5 <= curves.pr_auc <= 1.0

    yt_reg = np.array([10.0, 20.0, 30.0, 40.0])
    yp_reg = np.array([11.0, 19.0, 31.0, 39.0])
    reg = compute_regression_residuals(yt_reg, yp_reg)
    assert reg.mae == 1.0
    assert reg.rmse == 1.0
    assert reg.r2 > 0.9


def test_all_new_ui_components_render_without_exceptions() -> None:
    script = """
import numpy as np
import streamlit_analytics_ui as sau

df = sau.load_sample_data(n_rows=200)
sau.scatter_explorer(df, x="orders", y="revenue", color="category")
sau.categorical_explorer(df, category="country", value="revenue")
sau.time_series_explorer(df, date_column="date", value_column="revenue", show_decomposition=True)
sau.hypothesis_tester(df, value_col="revenue", group_col="category")
sau.drift_explorer(df.iloc[:100], df.iloc[100:], columns=["revenue", "profit"])
sau.roc_pr_explorer(np.array([0, 1, 0, 1, 1, 0]), np.array([0.2, 0.8, 0.3, 0.9, 0.7, 0.4]))
sau.regression_residuals_view(np.array([10.0, 20.0, 30.0]), np.array([11.0, 19.0, 29.0]))
sau.data_table(df, progress_columns=["revenue"], enable_row_detail=True)
"""
    at = AppTest.from_string(script, default_timeout=30)
    at.run()
    assert not at.exception
