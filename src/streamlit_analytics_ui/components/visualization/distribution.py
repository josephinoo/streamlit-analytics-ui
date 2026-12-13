"""Interactive distribution and time-series visualization components."""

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
    get_active_palette,
    render_empty_state,
)


def distribution_explorer(
    data: Any,
    column: str | None = None,
    title: str = "Distribution Explorer",
    max_points: int = 10_000,
    key_prefix: str = "sau_dist",
) -> None:
    """Render interactive histogram, box, or violin plot with automatic sampling."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot distributions on an empty DataFrame.")
        return

    num_cols = get_columns_by_kind(data, "numeric")
    if not num_cols:
        render_empty_state("No numeric columns found.")
        return

    col_sel = column if column in num_cols else st.selectbox("Column", num_cols, key=f"{key_prefix}_col")
    chart_type = (
        st.segmented_control(
            "Chart Type",
            options=["Histogram", "Box", "Violin"],
            default="Histogram",
            key=f"{key_prefix}_type",
        )
        or "Histogram"
    )

    sampled, was_sampled = sample_dataframe(data, max_rows=max_points)
    pdf = to_pandas(sampled, [col_sel]).dropna()

    if pdf.empty:
        render_empty_state(f"Column '{col_sel}' has no non-null values.")
        return

    palette = get_active_palette()
    if chart_type == "Histogram":
        fig = px.histogram(pdf, x=col_sel, nbins=40, color_discrete_sequence=[palette["primary"]])
    elif chart_type == "Box":
        fig = px.box(pdf, y=col_sel, color_discrete_sequence=[palette["secondary"]])
    else:
        fig = px.violin(pdf, y=col_sel, box=True, color_discrete_sequence=[palette["primary"]])

    apply_plotly_theme(fig, title=f"{col_sel} ({chart_type})")
    st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")
    if was_sampled:
        st.caption(f"Sampled {max_points:,} rows for responsive browser rendering.")


def time_series_explorer(
    data: Any,
    date_column: str | None = None,
    value_column: str | None = None,
    title: str = "Time-Series Explorer",
    rolling_window: int = 7,
    show_decomposition: bool = False,
    key_prefix: str = "sau_ts",
) -> None:
    """Render aggregated time-series trend with optional rolling average."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot time series on an empty DataFrame.")
        return

    dt_cols = get_columns_by_kind(data, "datetime")
    num_cols = get_columns_by_kind(data, "numeric")
    if not dt_cols or not num_cols:
        render_empty_state("Requires at least one datetime column and one numeric column.")
        return

    dt_col = date_column if date_column in dt_cols else dt_cols[0]
    val_col = value_column if value_column in num_cols else st.selectbox(
        "Metric", num_cols, key=f"{key_prefix}_val"
    )

    pdf = to_pandas(data, [dt_col, val_col]).dropna()
    if pdf.empty:
        render_empty_state("No valid observations for selected time-series columns.")
        return

    agg_df = pdf.groupby(dt_col, as_index=False)[val_col].sum().sort_values(dt_col)
    agg_df["rolling_avg"] = agg_df[val_col].rolling(window=rolling_window, min_periods=1).mean()

    palette = get_active_palette()
    fig = px.line(
        agg_df,
        x=dt_col,
        y=[val_col, "rolling_avg"],
        color_discrete_sequence=[palette["primary"], palette["accent"]],
    )
    apply_plotly_theme(fig, title=f"{val_col} over {dt_col}")
    st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")

    if show_decomposition:
        agg_df["residual"] = agg_df[val_col] - agg_df["rolling_avg"]
        fig_res = px.bar(
            agg_df,
            x=dt_col,
            y="residual",
            color_discrete_sequence=[palette["secondary"]],
        )
        apply_plotly_theme(fig_res, title=f"Residual Component ({val_col} - {rolling_window}-period trend)")
        st.plotly_chart(fig_res, use_container_width=True, key=f"{key_prefix}_res_chart")
