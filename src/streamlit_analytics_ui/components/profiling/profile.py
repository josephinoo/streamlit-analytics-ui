"""Interactive data profiling component."""

from __future__ import annotations

from typing import Any

import streamlit as st

from streamlit_analytics_ui.analytics.profiling import (
    profile_dataset,
    profiles_to_dataframe,
)
from streamlit_analytics_ui.themes.design_system import render_empty_state


@st.cache_data(show_spinner=False)
def _cached_profile(data: Any) -> Any:
    return profile_dataset(data)


def data_profile(data: Any, title: str = "Data Profile") -> None:
    """Render an interactive dataset overview and per-column profiling table."""
    overview, profiles = _cached_profile(data)
    st.subheader(title)

    if overview.rows == 0:
        render_empty_state("Cannot profile an empty DataFrame.")
        return

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Rows", f"{overview.rows:,}")
    c2.metric("Columns", f"{overview.columns:,}")
    c3.metric("Memory", f"{overview.memory_bytes / (1024 * 1024):.2f} MB")
    c4.metric("Missing Cells", f"{overview.missing_pct:.2f}%")
    c5.metric("Duplicate Rows", f"{overview.duplicate_rows:,}")

    if overview.constant_columns:
        st.warning(f"Constant columns detected: {', '.join(overview.constant_columns)}")

    profile_df = profiles_to_dataframe(profiles)
    st.dataframe(profile_df, use_container_width=True, hide_index=True)
