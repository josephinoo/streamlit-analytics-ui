"""Executive BI charts: waterfall, funnel, cohort heatmap, Pareto 80/20, and geo map."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    sample_dataframe,
    to_pandas,
    validate_columns,
)
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    get_active_palette,
    render_empty_state,
)


def waterfall_explorer(
    labels: list[str],
    values: list[float],
    measures: list[str] | None = None,
    title: str = "Waterfall Variance Bridge",
    key_prefix: str = "sau_waterfall",
) -> None:
    """Render a financial/KPI waterfall bridge chart."""
    st.subheader(title)
    if not labels or len(labels) != len(values):
        render_empty_state("Provide matching non-empty `labels` and `values`.")
        return

    palette = get_active_palette()
    fig = go.Figure(
        go.Waterfall(
            x=labels,
            y=values,
            measure=measures or ["relative"] * len(labels),
            increasing=dict(marker=dict(color=palette["success"])),
            decreasing=dict(marker=dict(color=palette["danger"])),
            totals=dict(marker=dict(color=palette["primary"])),
            connector=dict(line=dict(color=palette["muted"], width=1)),
        )
    )
    apply_plotly_theme(fig, title=title)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def funnel_explorer(
    stages: list[str],
    values: list[float],
    title: str = "Conversion Funnel",
    key_prefix: str = "sau_funnel",
) -> None:
    """Render a conversion or onboarding funnel chart."""
    st.subheader(title)
    if not stages or len(stages) != len(values):
        render_empty_state("Provide matching non-empty `stages` and `values`.")
        return

    palette = get_active_palette()
    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=values,
            textinfo="value+percent initial",
            marker=dict(color=palette["primary"]),
        )
    )
    apply_plotly_theme(fig, title=title)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def cohort_heatmap(
    data: Any,
    cohort_col: str,
    period_col: str,
    value_col: str,
    agg: str = "mean",
    title: str = "Cohort Retention Heatmap",
    key_prefix: str = "sau_cohort",
) -> None:
    """Render a cohort x period retention/metric heatmap."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render cohort heatmap on an empty DataFrame.")
        return

    validate_columns(data, [cohort_col, period_col, value_col])
    pdf = to_pandas(data, [cohort_col, period_col, value_col]).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available for cohort heatmap.")
        return

    pivot = pdf.pivot_table(index=cohort_col, columns=period_col, values=value_col, aggfunc=agg)
    fig = px.imshow(pivot, text_auto=".1f", color_continuous_scale="Blues", aspect="auto")
    apply_plotly_theme(fig, title=title)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def pareto_explorer(
    data: Any,
    category: str | None = None,
    value: str | None = None,
    title: str = "Pareto (80/20) Analysis",
    key_prefix: str = "sau_pareto",
) -> None:
    """Render sorted bars + cumulative percentage curve with an 80% reference line."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot run Pareto analysis on an empty DataFrame.")
        return

    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    if not cat_cols or not num_cols:
        render_empty_state("Requires at least one categorical and one numeric column.")
        return

    c1, c2 = st.columns(2)
    with c1:
        cat_col = category if category in cat_cols else st.selectbox(
            "Category", cat_cols, key=f"{key_prefix}_cat"
        )
    with c2:
        val_col = value if value in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )

    pdf = to_pandas(data, [cat_col, val_col]).dropna()
    agg_df = (
        pdf.groupby(cat_col, as_index=False)[val_col]
        .sum()
        .sort_values(val_col, ascending=False)
        .head(20)
    )
    total = float(agg_df[val_col].sum())
    if total == 0:
        render_empty_state("Total metric value is 0.")
        return

    agg_df["cum_pct"] = (agg_df[val_col].cumsum() / total) * 100.0
    palette = get_active_palette()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=agg_df[cat_col], y=agg_df[val_col], name=val_col, marker_color=palette["primary"]),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=agg_df[cat_col],
            y=agg_df["cum_pct"],
            name="Cumulative %",
            mode="lines+markers",
            line=dict(color=palette["accent"], width=2),
        ),
        secondary_y=True,
    )
    fig.add_hline(y=80, line_dash="dash", line_color=palette["muted"], secondary_y=True)
    apply_plotly_theme(fig, title=f"{val_col} Pareto by {cat_col}")
    fig.update_yaxes(range=[0, 105], secondary_y=True)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def geo_explorer(
    data: Any,
    location_col: str | None = None,
    value_col: str | None = None,
    lat_col: str | None = None,
    lon_col: str | None = None,
    size_col: str | None = None,
    title: str = "Geographic Overview",
    key_prefix: str = "sau_geo",
) -> None:
    """Render a country-level choropleth or coordinate-based bubble map."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render map on an empty DataFrame.")
        return

    if lat_col is not None and lon_col is not None:
        needed = [c for c in (lat_col, lon_col, size_col, value_col, location_col) if c is not None]
        validate_columns(data, list(dict.fromkeys(needed)))
        sampled, was_sampled = sample_dataframe(data, max_rows=10_000)
        pdf = to_pandas(sampled, list(dict.fromkeys(needed))).dropna(subset=[lat_col, lon_col])
        if pdf.empty:
            render_empty_state("No non-null coordinates available for map.")
            return
        size_arg: str | None = None
        if size_col is not None:
            safe_sizes = pd.to_numeric(pdf[size_col], errors="coerce").fillna(0.0).clip(lower=0.0)
            if float(safe_sizes.max()) > 0:
                pdf = pdf.copy()
                pdf["_sau_geo_size"] = safe_sizes
                size_arg = "_sau_geo_size"
        fig = px.scatter_geo(
            pdf,
            lat=lat_col,
            lon=lon_col,
            size=size_arg,
            color=value_col,
            hover_name=location_col,
            projection="natural earth",
        )
        apply_plotly_theme(fig, title=title)
        st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
        if was_sampled:
            st.caption("Sampled 10,000 rows for responsive map rendering.")
        return

    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    if not cat_cols or not num_cols:
        render_empty_state("Requires at least one location (categorical) and one numeric column.")
        return

    c1, c2 = st.columns(2)
    with c1:
        loc_col = location_col if location_col in cat_cols else st.selectbox(
            "Country / Location", cat_cols, key=f"{key_prefix}_loc"
        )
    with c2:
        val_col = value_col if value_col in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )

    pdf = to_pandas(data, [loc_col, val_col]).dropna()
    agg_df = pdf.groupby(loc_col, as_index=False)[val_col].sum()
    fig = px.choropleth(
        agg_df,
        locations=loc_col,
        locationmode="country names",
        color=val_col,
        color_continuous_scale="Blues",
    )
    apply_plotly_theme(fig, title=f"{val_col} by {loc_col}")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
