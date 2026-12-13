"""Advanced interactive visualizations: scatter_explorer and categorical_explorer."""

from __future__ import annotations

from typing import Any, Literal

import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_column_names,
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
    size: str | None = None,
    facet: str | None = None,
    mode: Literal["scatter", "dot"] = "scatter",
    max_points: int = 10_000,
    title: str = "Scatter Explorer",
    key_prefix: str = "sau_scatter",
) -> Any:
    """Render an interactive scatter, bubble, or dot plot with sampling and point selection."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot scatter on an empty DataFrame.")
        return None

    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    all_cols = get_column_names(data)

    if mode == "dot":
        if not num_cols or not all_cols:
            render_empty_state("At least 1 numeric column is required for a dot plot.")
            return None
        x_options = [*cat_cols, *num_cols] if cat_cols else num_cols
    else:
        if len(num_cols) < 2:
            render_empty_state("At least 2 numeric columns are required for a scatter plot.")
            return None
        x_options = num_cols

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        x_col = x if x in x_options else st.selectbox("X Axis", x_options, index=0, key=f"{key_prefix}_x")
    with c2:
        default_y = 1 if (mode == "scatter" and len(num_cols) > 1) else 0
        y_col = y if y in num_cols else st.selectbox("Y Axis", num_cols, index=default_y, key=f"{key_prefix}_y")
    with c3:
        color_opts = ["None", *cat_cols]
        color_sel = (
            color
            if color in cat_cols
            else st.selectbox("Color By", color_opts, index=0, key=f"{key_prefix}_color")
        )
        color_col = None if color_sel == "None" else color_sel
    with c4:
        size_opts = ["None", *num_cols]
        size_sel = (
            size
            if size in num_cols
            else st.selectbox("Size (Bubble)", size_opts, index=0, key=f"{key_prefix}_size")
        )
        size_col = None if size_sel == "None" else size_sel

    facet_col = facet if facet in cat_cols else None
    sampled, was_sampled = sample_dataframe(data, max_rows=max_points)
    cols_needed = list(dict.fromkeys([c for c in (x_col, y_col, color_col, size_col, facet_col) if c is not None]))
    pdf = to_pandas(sampled, cols_needed).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available for selected columns.")
        return None

    facet_kwargs: dict[str, Any] = {}
    if facet_col is not None:
        facet_kwargs = {"facet_col": facet_col, "facet_col_wrap": 2}

    if mode == "dot":
        fig = px.strip(pdf, x=x_col, y=y_col, color=color_col, **facet_kwargs)
    else:
        size_arg: str | None = None
        if size_col is not None:
            safe_sizes = pd.to_numeric(pdf[size_col], errors="coerce").fillna(0.0).clip(lower=0.0)
            if float(safe_sizes.max()) > 0:
                pdf = pdf.copy()
                pdf["_sau_bubble_size"] = safe_sizes
                size_arg = "_sau_bubble_size"
        fig = px.scatter(
            pdf,
            x=x_col,
            y=y_col,
            color=color_col,
            size=size_arg,
            opacity=0.75,
            **facet_kwargs,
        )

    apply_plotly_theme(fig, title=f"{y_col} vs {x_col}")
    event = st.plotly_chart(fig, width="stretch", on_select="rerun", key=f"{key_prefix}_chart")
    if was_sampled:
        st.caption(f"Sampled {max_points:,} rows for responsive browser rendering.")
    return event


def categorical_explorer(
    data: Any,
    category: str | None = None,
    value: str | None = None,
    group_by: str | None = None,
    view: Literal["Bar", "Donut", "Pie", "Treemap", "Sunburst"] | None = None,
    bar_mode: Literal["grouped", "stacked", "percent"] = "grouped",
    orientation: Literal["v", "h"] = "v",
    facet: str | None = None,
    title: str = "Categorical Breakdown",
    key_prefix: str = "sau_cat",
) -> None:
    """Render Bar (grouped/stacked/100%), Donut, Pie, Treemap, or Sunburst breakdown."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot plot categorical breakdown on an empty DataFrame.")
        return

    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    if not cat_cols or not num_cols:
        render_empty_state("Requires at least one categorical and one numeric column.")
        return

    views = ["Bar", "Donut", "Pie", "Treemap", "Sunburst"]
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.4])
    with c1:
        cat_col = category if category in cat_cols else st.selectbox(
            "Category", cat_cols, key=f"{key_prefix}_cat"
        )
    with c2:
        val_col = value if value in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )
    with c3:
        split_opts = ["None", *[c for c in cat_cols if c != cat_col]]
        if group_by in split_opts and group_by != "None":
            group_col: str | None = group_by
        else:
            split_sel = st.selectbox("Split By", split_opts, index=0, key=f"{key_prefix}_split")
            group_col = None if split_sel == "None" else split_sel
    with c4:
        default_view = view if view in views else "Bar"
        chart_type = (
            st.segmented_control(
                "View",
                options=views,
                default=default_view,
                key=f"{key_prefix}_view",
            )
            or default_view
        )

    facet_col = facet if facet in cat_cols and facet != cat_col else None
    needed = list(dict.fromkeys([c for c in (cat_col, group_col, facet_col, val_col) if c is not None]))
    pdf = to_pandas(data, needed).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available.")
        return

    group_cols = list(dict.fromkeys([c for c in (cat_col, group_col, facet_col) if c is not None]))
    agg_df = pdf.groupby(group_cols, as_index=False)[val_col].sum()
    top_cats = (
        agg_df.groupby(cat_col, as_index=False)[val_col]
        .sum()
        .sort_values(val_col, ascending=False)
        .head(25)[cat_col]
    )
    agg_df = agg_df[agg_df[cat_col].isin(top_cats)].sort_values(val_col, ascending=False)

    if chart_type == "Bar":
        barmode = "group" if bar_mode == "grouped" else "stack"
        x_arg, y_arg = (val_col, cat_col) if orientation == "h" else (cat_col, val_col)
        facet_kwargs = {"facet_col": facet_col, "facet_col_wrap": 2} if facet_col else {}
        fig = px.bar(
            agg_df,
            x=x_arg,
            y=y_arg,
            color=group_col,
            barmode=barmode,
            orientation=orientation,
            **facet_kwargs,
        )
        if bar_mode == "percent":
            fig.update_layout(barnorm="percent")
    elif chart_type in ("Pie", "Donut"):
        pie_df = agg_df.groupby(cat_col, as_index=False)[val_col].sum()
        fig = px.pie(
            pie_df,
            names=cat_col,
            values=val_col,
            hole=0.45 if chart_type == "Donut" else 0.0,
        )
    else:
        path = list(dict.fromkeys([c for c in (cat_col, group_col) if c is not None]))
        if chart_type == "Treemap":
            fig = px.treemap(agg_df, path=path, values=val_col)
        else:
            fig = px.sunburst(agg_df, path=path, values=val_col)

    apply_plotly_theme(fig, title=f"{val_col} by {cat_col} ({chart_type})")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
