"""Integration tests for Streamlit UI components using AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_demo_app_renders_without_exceptions() -> None:
    demo_path = Path(__file__).resolve().parent.parent / "examples" / "demo_app.py"
    at = AppTest.from_file(str(demo_path), default_timeout=30)
    at.run()
    assert not at.exception
    assert len(at.metric) >= 4
