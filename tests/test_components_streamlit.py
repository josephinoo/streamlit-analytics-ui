"""Integration tests for Streamlit UI components and example apps using AppTest."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


@pytest.mark.parametrize(
    "example_name",
    [
        "demo_app.py",
        "saas_executive_bi.py",
        "ml_operations_monitor.py",
        "editorial_financial_report.py",
    ],
)
def test_example_apps_render_without_exceptions(example_name: str) -> None:
    app_path = EXAMPLES_DIR / example_name
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception, f"{example_name} raised: {at.exception}"


def _render_twice() -> None:
    import numpy as np
    import pandas as pd

    import streamlit_analytics_ui as sau

    rng = np.random.default_rng(0)
    df = pd.DataFrame({"a": rng.normal(size=50), "b": rng.normal(size=50), "c": rng.integers(0, 3, 50), "d": rng.integers(0, 3, 50)})
    y_true = rng.integers(0, 2, 50)
    for i in range(2):
        p = f"k{i}"
        sau.drift_explorer(df, df * 1.1, key_prefix=f"{p}_drift")
        sau.classification_report_view(y_true, y_true, key_prefix=f"{p}_cls")
        sau.roc_pr_explorer(y_true, rng.random(50), key_prefix=f"{p}_roc")
        sau.regression_residuals_view(df["a"], df["b"], key_prefix=f"{p}_reg")
        sau.waterfall_explorer(["x", "y"], [1.0, 2.0], key_prefix=f"{p}_wf")
        sau.funnel_explorer(["x", "y"], [10.0, 5.0], key_prefix=f"{p}_fn")
        sau.cohort_heatmap(df, "c", "d", "a", key_prefix=f"{p}_co")


def test_components_render_twice_without_duplicate_ids() -> None:
    at = AppTest.from_function(_render_twice, default_timeout=30)
    at.run()
    assert not at.exception, at.exception
