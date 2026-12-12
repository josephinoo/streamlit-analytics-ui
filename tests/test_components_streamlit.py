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
