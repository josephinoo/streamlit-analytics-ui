"""Every page of the docs app must render without errors."""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from docs_app import component_groups

COMPONENTS = [name for names in component_groups().values() for name in names]


def _component(name: str) -> None:
    from docs_app import component_page

    component_page(name)


@pytest.mark.parametrize("name", COMPONENTS)
def test_component_page_renders(name: str) -> None:
    at = AppTest.from_function(_component, args=(name,), default_timeout=60).run()
    assert not at.exception, at.exception


def test_home_renders() -> None:
    app = Path(__file__).resolve().parent.parent / "docs_app.py"
    at = AppTest.from_file(str(app), default_timeout=60).run()
    assert not at.exception, at.exception
    assert len(COMPONENTS) == 28


def test_theme_picker_restyles_streamlit() -> None:
    app = Path(__file__).resolve().parent.parent / "docs_app.py"
    at = AppTest.from_file(str(app), default_timeout=60).run()
    at.selectbox(key="theme").select("ivory").run()
    assert st.get_option("theme.light.primaryColor") == "#B85636"
    assert st.get_option("theme.dark.backgroundColor") == "#171614"
    assert "_theme_changed" not in at.session_state  # consumed by the extra rerun
    at.selectbox(key="theme").select("nimbus").run()


def _architecture() -> None:
    from docs_app import guide_page

    guide_page("architecture")


def test_architecture_page_renders() -> None:
    at = AppTest.from_function(_architecture, default_timeout=60).run()
    assert not at.exception, at.exception
