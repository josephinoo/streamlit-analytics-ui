"""Interactive distribution and time-series visualization components."""

from __future__ import annotations

from typing import Any, Literal

import plotly.express as px
import plotly.graph_objects as go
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
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
    if was_sampled:
        st.caption(f"Sampled {max_points:,} rows for responsive browser rendering.")


def time_series_explorer(
    data: Any,
    date_column: str | None = None,
    value_column: str | None = None,
    title: str = "Time-Series Explorer",
    rolling_window: int = 7,
    show_decomposition: bool = False,
    chart_type: Literal["line", "area"] | None = None,
    group_by: str | None = None,
    facet: str | None = None,
    key_prefix: str = "sau_ts",
) -> None:
    """Render aggregated time-series trend (Line or Area) with optional split and rolling average."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot time series on an empty DataFrame.")
        return

    dt_cols = get_columns_by_kind(data, "datetime")
    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    if not dt_cols or not num_cols:
        render_empty_state("Requires at least one datetime column and one numeric column.")
        return

    dt_col = date_column if date_column in dt_cols else dt_cols[0]
    c1, c2, c3 = st.columns([1.2, 1.0, 0.8])
    with c1:
        val_col = value_column if value_column in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )
    with c2:
        split_opts = ["None", *cat_cols]
        if group_by in cat_cols:
            group_col: str | None = group_by
        else:
            split_sel = st.selectbox("Split By", split_opts, index=0, key=f"{key_prefix}_split")
            group_col = None if split_sel == "None" else split_sel
    with c3:
        default_style = "Area" if chart_type == "area" else "Line"
        style = (
            st.segmented_control(
                "Style",
                options=["Line", "Area"],
                default=default_style,
                key=f"{key_prefix}_style",
            )
            or default_style
        )

    facet_col = facet if facet in cat_cols and facet != group_col else None
    needed = list(dict.fromkeys([c for c in (dt_col, val_col, group_col, facet_col) if c is not None]))
    pdf = to_pandas(data, needed).dropna()
    if pdf.empty:
        render_empty_state("No valid observations for selected time-series columns.")
        return

    palette = get_active_palette()
    facet_kwargs = {"facet_col": facet_col, "facet_col_wrap": 2} if facet_col else {}

    if group_col is not None or facet_col is not None:
        g_cols = list(dict.fromkeys([c for c in (dt_col, group_col, facet_col) if c is not None]))
        agg_df = pdf.groupby(g_cols, as_index=False)[val_col].sum().sort_values(dt_col)
        if style == "Area":
            fig = px.area(agg_df, x=dt_col, y=val_col, color=group_col, **facet_kwargs)
        else:
            fig = px.line(agg_df, x=dt_col, y=val_col, color=group_col, **facet_kwargs)
        apply_plotly_theme(fig, title=f"{val_col} over {dt_col}")
        st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
        return

    agg_df = pdf.groupby(dt_col, as_index=False)[val_col].sum().sort_values(dt_col)
    agg_df["rolling_avg"] = agg_df[val_col].rolling(window=rolling_window, min_periods=1).mean()

    if style == "Area":
        fig = px.area(agg_df, x=dt_col, y=val_col, color_discrete_sequence=[palette["primary"]])
        fig.add_trace(
            go.Scatter(
                x=agg_df[dt_col],
                y=agg_df["rolling_avg"],
                name="rolling_avg",
                mode="lines",
                line=dict(color=palette["accent"], width=2),
            )
        )
    else:
        fig = px.line(
            agg_df,
            x=dt_col,
            y=[val_col, "rolling_avg"],
            color_discrete_sequence=[palette["primary"], palette["accent"]],
        )
    apply_plotly_theme(fig, title=f"{val_col} over {dt_col}")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")

    if show_decomposition:
        agg_df["residual"] = agg_df[val_col] - agg_df["rolling_avg"]
        fig_res = px.bar(
            agg_df,
            x=dt_col,
            y="residual",
            color_discrete_sequence=[palette["secondary"]],
        )
        apply_plotly_theme(fig_res, title=f"Residual Component ({val_col} - {rolling_window}-period trend)")
        st.plotly_chart(fig_res, width="stretch", key=f"{key_prefix}_res_chart")
