"""Advanced interactive visualizations: scatter_explorer and categorical_explorer."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    sample_dataframe,
    to_pandas,
)
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    render_empty_state,
)


def scatter_explorer(
    data: Any,
    x: str | None = None,
    y: str | None = None,
    color: str | None = None,
    max_points: int = 10_000,
    title: str = "Scatter Explorer",
    key_prefix: str = "sau_scatter",
) -> Any:
    """Render an interactive scatter plot with automatic sampling and point selection."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot scatter on an empty DataFrame.")
        return None

    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    if len(num_cols) < 2:
        render_empty_state("At least 2 numeric columns are required for a scatter plot.")
        return None

    c1, c2, c3 = st.columns(3)
    with c1:
        x_col = x if x in num_cols else st.selectbox("X Axis", num_cols, index=0, key=f"{key_prefix}_x")
    with c2:
        default_y = 1 if len(num_cols) > 1 else 0
        y_col = y if y in num_cols else st.selectbox("Y Axis", num_cols, index=default_y, key=f"{key_prefix}_y")
    with c3:
        color_opts = ["None", *cat_cols]
        color_sel = (
            color
            if color in cat_cols
            else st.selectbox("Color By", color_opts, index=0, key=f"{key_prefix}_color")
        )
        color_col = None if color_sel == "None" else color_sel

    sampled, was_sampled = sample_dataframe(data, max_rows=max_points)
    cols_needed = list(dict.fromkeys([c for c in (x_col, y_col, color_col) if c is not None]))
    pdf = to_pandas(sampled, cols_needed).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available for selected columns.")
        return None

    fig = px.scatter(pdf, x=x_col, y=y_col, color=color_col, opacity=0.75)
    apply_plotly_theme(fig, title=f"{y_col} vs {x_col}")
    event = st.plotly_chart(fig, use_container_width=True, on_select="rerun", key=f"{key_prefix}_chart")
    if was_sampled:
        st.caption(f"Sampled {max_points:,} rows for responsive browser rendering.")
    return event


def categorical_explorer(
    data: Any,
    category: str | None = None,
    value: str | None = None,
    title: str = "Categorical Breakdown",
    key_prefix: str = "sau_cat",
) -> None:
    """Render Bar, Treemap, or Sunburst breakdown for a categorical + numeric column."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot categorical breakdown on an empty DataFrame.")
        return

    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    if not cat_cols or not num_cols:
        render_empty_state("Requires at least one categorical and one numeric column.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        cat_col = category if category in cat_cols else st.selectbox(
            "Category", cat_cols, key=f"{key_prefix}_cat"
        )
    with c2:
        val_col = value if value in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )
    with c3:
        chart_type = (
            st.segmented_control(
                "View",
                options=["Bar", "Treemap", "Sunburst"],
                default="Bar",
                key=f"{key_prefix}_view",
            )
            or "Bar"
        )

    pdf = to_pandas(data, [cat_col, val_col]).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available.")
        return

    agg_df = (
        pdf.groupby(cat_col, as_index=False)[val_col]
        .sum()
        .sort_values(val_col, ascending=False)
        .head(25)
    )

    if chart_type == "Bar":
        fig = px.bar(agg_df, x=cat_col, y=val_col)
    elif chart_type == "Treemap":
        fig = px.treemap(agg_df, path=[cat_col], values=val_col)
    else:
        fig = px.sunburst(agg_df, path=[cat_col], values=val_col)

    apply_plotly_theme(fig, title=f"{val_col} by {cat_col} ({chart_type})")
    st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")
