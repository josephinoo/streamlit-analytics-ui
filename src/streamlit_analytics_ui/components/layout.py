"""Dashboard layout context manager."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

import streamlit as st

from streamlit_analytics_ui.themes.design_system import inject_theme, set_active_theme
from streamlit_analytics_ui.themes.presets import ThemeSpec


@contextmanager
def analytics_dashboard(
    title: str | None = None,
    theme: str | ThemeSpec | None = None,
) -> Iterator[None]:
    """Context manager that applies the unified theme and optional dashboard header."""
    if theme is not None:
        set_active_theme(theme)
    inject_theme()
    if title:
        st.title(title)
    with st.container():
        yield
