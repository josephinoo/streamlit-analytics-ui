"""Interactive correlation and statistical testing component."""

from __future__ import annotations

from typing import Any, Literal

import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import get_columns_by_kind, row_count
from streamlit_analytics_ui.analytics.statistics import (
    compute_correlation_matrix,
    test_normality,
    top_correlated_pairs,
)
from streamlit_analytics_ui.themes.design_system import apply_plotly_theme, render_empty_state


@st.cache_data(show_spinner=False)
def _cached_corr(data: Any, columns: list[str], method: Literal["pearson", "spearman"]) -> Any:
    return compute_correlation_matrix(data, columns=columns, method=method)


def correlation_explorer(
    data: Any,
    columns: list[str] | None = None,
    title: str = "Correlation & Statistical Explorer",
    key_prefix: str = "sau_corr",
) -> None:
    """Render interactive correlation heatmap, top pairs, and normality check."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot compute correlations on an empty DataFrame.")
        return

    num_cols = columns if columns is not None else get_columns_by_kind(data, "numeric")
    if len(num_cols) < 2:
        render_empty_state("At least 2 numeric columns are required for correlation analysis.")
        return

    method = (
        st.segmented_control(
            "Correlation Method",
            options=["pearson", "spearman"],
            default="pearson",
            key=f"{key_prefix}_method",
        )
        or "pearson"
    )
    corr = _cached_corr(data, columns=num_cols, method=method)  # type: ignore[arg-type]

    col_left, col_right = st.columns([1.4, 1.0])
    with col_left:
        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        apply_plotly_theme(fig, title=f"{method.title()} Correlation Matrix")
        st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")

    with col_right:
        st.markdown("**Top Correlated Pairs**")
        pairs = top_correlated_pairs(corr, top_n=10)
        st.dataframe(pairs, use_container_width=True, hide_index=True)

        selected_col = st.selectbox(
            "Normality Check (Column)",
            options=num_cols,
            key=f"{key_prefix}_norm_col",
        )
        if selected_col:
            norm = test_normality(data, selected_col)
            st.caption(
                f"{norm.test_name}: stat={norm.statistic:.4f}, p={norm.p_value:.4g} "
                f"({'Normal' if norm.is_normal_at_05 else 'Non-normal'} at alpha=0.05). {norm.note}"
            )
