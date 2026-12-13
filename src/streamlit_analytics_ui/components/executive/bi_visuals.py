"""Power BI parity visuals: gauge, combo, ribbon, Gantt, and decomposition tree."""

from __future__ import annotations

from typing import Any, Literal

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    to_pandas,
    validate_columns,
)
from streamlit_analytics_ui.analytics.bi import (
    compute_decomposition_tree,
    compute_ribbon_ranks,
)
from streamlit_analytics_ui.analytics.metrics import AggFunc, compute_metric_summary
from streamlit_analytics_ui.components.diagrams.flow import diagram
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    get_active_palette,
    render_empty_state,
)


def gauge_explorer(
    data: Any | None = None,
    column: str | None = None,
    value: float | None = None,
    agg: AggFunc = "sum",
    min_value: float = 0.0,
    max_value: float | None = None,
    target: float | None = None,
    warn_threshold: float | None = None,
    critical_threshold: float | None = None,
    title: str = "Goal Gauge",
    key_prefix: str = "sau_gauge",
) -> None:
    """Render a radial gauge with optional target delta and threshold bands."""
    st.subheader(title)
    if value is None:
        if data is None or row_count(data) == 0:
            render_empty_state("Provide a non-empty DataFrame or a numeric `value`.")
            return
        num_cols = get_columns_by_kind(data, "numeric")
        if not num_cols:
            render_empty_state("No numeric columns found.")
            return
        col_sel = column if column in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_col"
        )
        current = compute_metric_summary(data, column=col_sel, agg=agg).value
        metric_label = col_sel.replace("_", " ").title()
    else:
        current = float(value)
        metric_label = title

    upper = (
        float(max_value)
        if max_value is not None
        else max(current * 1.25, (float(target) * 1.2 if target is not None else 0.0), min_value + 1.0)
    )
    palette = get_active_palette()
    steps: list[dict[str, Any]] = []
    if warn_threshold is not None and critical_threshold is not None:
        lo, hi = sorted((float(warn_threshold), float(critical_threshold)))
        steps = [
            {"range": [min_value, lo], "color": "rgba(128, 128, 128, 0.12)"},
            {"range": [lo, hi], "color": "rgba(234, 179, 8, 0.22)"},
            {"range": [hi, upper], "color": "rgba(220, 38, 38, 0.22)"},
        ]

    gauge_cfg: dict[str, Any] = {
        "axis": {"range": [min_value, upper]},
        "bar": {"color": palette["primary"]},
    }
    if steps:
        gauge_cfg["steps"] = steps
    if target is not None:
        gauge_cfg["threshold"] = {
            "line": {"color": palette["accent"], "width": 3},
            "thickness": 0.75,
            "value": float(target),
        }

    mode = "gauge+number+delta" if target is not None else "gauge+number"
    delta_cfg = {"reference": float(target)} if target is not None else None
    fig = go.Figure(
        go.Indicator(
            mode=mode,
            value=current,
            delta=delta_cfg,
            title={"text": metric_label},
            gauge=gauge_cfg,
        )
    )
    apply_plotly_theme(fig, title=title)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def combo_explorer(
    data: Any,
    x: str | None = None,
    bar_y: str | None = None,
    line_y: str | None = None,
    group_by: str | None = None,
    agg: str = "sum",
    secondary_y: bool = True,
    title: str = "Combo Chart Explorer",
    key_prefix: str = "sau_combo",
) -> None:
    """Render a combined column/bar and line chart with optional dual Y-axis."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render combo chart on an empty DataFrame.")
        return

    dt_cols = get_columns_by_kind(data, "datetime")
    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    x_opts = [*cat_cols, *dt_cols]
    if not x_opts or not num_cols:
        render_empty_state("Requires at least one categorical/datetime column and one numeric column.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        x_col = x if x in x_opts else st.selectbox("X Axis", x_opts, index=0, key=f"{key_prefix}_x")
    with c2:
        bar_col = bar_y if bar_y in num_cols else st.selectbox(
            "Bar Metric", num_cols, index=0, key=f"{key_prefix}_bar"
        )
    with c3:
        default_line = 1 if len(num_cols) > 1 else 0
        line_col = line_y if line_y in num_cols else st.selectbox(
            "Line Metric", num_cols, index=default_line, key=f"{key_prefix}_line"
        )

    group_col = group_by if group_by in cat_cols and group_by != x_col else None
    needed = list(dict.fromkeys([c for c in (x_col, bar_col, line_col, group_col) if c is not None]))
    pdf = to_pandas(data, needed).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available for combo chart.")
        return

    palette = get_active_palette()
    fig = make_subplots(specs=[[{"secondary_y": secondary_y}]])

    if group_col is not None:
        bar_df = pdf.groupby([x_col, group_col], as_index=False)[bar_col].agg(agg).sort_values(x_col)
        for idx, (grp, grp_df) in enumerate(bar_df.groupby(group_col)):
            color = palette["categorical"][idx % len(palette["categorical"])]
            fig.add_trace(
                go.Bar(x=grp_df[x_col], y=grp_df[bar_col], name=f"{bar_col} ({grp})", marker_color=color),
                secondary_y=False,
            )
    else:
        bar_df = pdf.groupby(x_col, as_index=False)[bar_col].agg(agg).sort_values(x_col)
        fig.add_trace(
            go.Bar(x=bar_df[x_col], y=bar_df[bar_col], name=bar_col, marker_color=palette["primary"]),
            secondary_y=False,
        )

    line_df = pdf.groupby(x_col, as_index=False)[line_col].agg(agg).sort_values(x_col)
    fig.add_trace(
        go.Scatter(
            x=line_df[x_col],
            y=line_df[line_col],
            name=line_col,
            mode="lines+markers",
            line=dict(color=palette["accent"], width=2.5),
        ),
        secondary_y=secondary_y,
    )

    apply_plotly_theme(fig, title=f"{bar_col} & {line_col} by {x_col}")
    fig.update_yaxes(title_text=bar_col, secondary_y=False)
    if secondary_y:
        fig.update_yaxes(title_text=line_col, secondary_y=True)
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def ribbon_explorer(
    data: Any,
    period: str | None = None,
    category: str | None = None,
    value: str | None = None,
    top_n: int = 8,
    title: str = "Ribbon Rank Explorer",
    key_prefix: str = "sau_ribbon",
) -> None:
    """Render category rank transitions or stacked share across periods."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render ribbon chart on an empty DataFrame.")
        return

    dt_cols = get_columns_by_kind(data, "datetime")
    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    period_opts = [*dt_cols, *cat_cols]
    if not period_opts or not cat_cols or not num_cols:
        render_empty_state("Requires period, categorical, and numeric columns.")
        return

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.2])
    with c1:
        p_col = period if period in period_opts else st.selectbox(
            "Period", period_opts, key=f"{key_prefix}_period"
        )
    with c2:
        cat_candidates = [c for c in cat_cols if c != p_col] or cat_cols
        c_col = category if category in cat_candidates else st.selectbox(
            "Category", cat_candidates, key=f"{key_prefix}_cat"
        )
    with c3:
        v_col = value if value in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_val"
        )
    with c4:
        mode = (
            st.segmented_control(
                "View",
                options=["Rank Bump", "Stacked Share"],
                default="Rank Bump",
                key=f"{key_prefix}_mode",
            )
            or "Rank Bump"
        )

    ranks_df = compute_ribbon_ranks(data, period=p_col, category=c_col, value=v_col, top_n=top_n)
    if ranks_df.empty:
        render_empty_state("No valid observations for ribbon analysis.")
        return

    if mode == "Rank Bump":
        fig = px.line(
            ranks_df,
            x=p_col,
            y="rank",
            color=c_col,
            line_shape="spline",
            markers=True,
            hover_data={v_col: ":,.2f", "share_pct": ":.1f"},
        )
        apply_plotly_theme(fig, title=f"{c_col} Rank Flow by {p_col}")
        fig.update_yaxes(autorange="reversed", dtick=1, title="Rank (1 = Top)")
    else:
        fig = px.area(ranks_df, x=p_col, y="share_pct", color=c_col)
        apply_plotly_theme(fig, title=f"{c_col} Share (%) by {p_col}")
        fig.update_yaxes(title="Share (%)")

    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def gantt_explorer(
    data: Any,
    task: str,
    start: str,
    end: str,
    color: str | None = None,
    progress: str | None = None,
    title: str = "Project Gantt Timeline",
    key_prefix: str = "sau_gantt",
) -> None:
    """Render a project or milestone Gantt timeline chart."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render Gantt chart on an empty DataFrame.")
        return

    needed = list(dict.fromkeys([c for c in (task, start, end, color, progress) if c is not None]))
    validate_columns(data, needed)
    pdf = to_pandas(data, needed).copy()
    pdf[start] = pd.to_datetime(pdf[start], errors="coerce")
    pdf[end] = pd.to_datetime(pdf[end], errors="coerce")
    pdf = pdf.dropna(subset=[task, start, end])

    invalid_count = int((pdf[end] < pdf[start]).sum())
    if invalid_count > 0:
        st.warning(f"Skipped {invalid_count} row(s) where `{end}` is earlier than `{start}`.")
        pdf = pdf[pdf[end] >= pdf[start]]

    if pdf.empty:
        render_empty_state("No valid task date ranges available for Gantt chart.")
        return

    fig = px.timeline(
        pdf,
        x_start=start,
        x_end=end,
        y=task,
        color=color,
        text=progress,
    )
    apply_plotly_theme(fig, title=title)
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def decomposition_tree(
    data: Any,
    metric: str | None = None,
    dimensions: list[str] | None = None,
    agg: Literal["sum", "mean", "count"] = "sum",
    top_n: int = 4,
    view: Literal["Tree", "Sankey"] | None = None,
    title: str = "Decomposition Tree",
    key_prefix: str = "sau_decomp",
) -> Any:
    """Render an interactive multi-level metric decomposition tree or Sankey flow."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot build decomposition tree on an empty DataFrame.")
        return None

    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    if not num_cols or not cat_cols:
        render_empty_state("Requires at least one numeric and one categorical column.")
        return None

    c1, c2, c3, c4 = st.columns([1, 0.8, 1.4, 1])
    with c1:
        val_col = metric if metric in num_cols else st.selectbox(
            "Metric", num_cols, key=f"{key_prefix}_metric"
        )
    with c2:
        agg_opts: list[Literal["sum", "mean", "count"]] = ["sum", "mean", "count"]
        agg_fn: Literal["sum", "mean", "count"] = (
            agg
            if metric is not None
            else st.selectbox("Aggregation", agg_opts, index=agg_opts.index(agg), key=f"{key_prefix}_agg")
        )
    with c3:
        default_dims = [d for d in (dimensions or cat_cols[:2]) if d in cat_cols] or [cat_cols[0]]
        dims = (
            [d for d in dimensions if d in cat_cols]
            if dimensions is not None
            else st.multiselect("Explain By", cat_cols, default=default_dims, key=f"{key_prefix}_dims")
        )
    with c4:
        default_view = view if view in ("Tree", "Sankey") else "Tree"
        mode = (
            st.segmented_control(
                "View",
                options=["Tree", "Sankey"],
                default=default_view,
                key=f"{key_prefix}_view",
            )
            or default_view
        )

    if not dims:
        render_empty_state("Select at least one dimension in 'Explain By'.")
        return None

    tree = compute_decomposition_tree(data, metric=val_col, dimensions=dims, agg=agg_fn, top_n=top_n)
    if tree.edges.empty:
        render_empty_state("No non-null rows available for decomposition.")
        return None

    if mode == "Tree":
        subtitles = {
            nid: f"{node.pct_of_total:.1f}% total · {node.pct_of_parent:.1f}% parent"
            for nid, node in tree.nodes.items()
        }
        controls = {
            nid: [{"type": "metric", "key": "val", "label": node.label, "value": f"{node.value:,.0f}"}]
            for nid, node in tree.nodes.items()
        }
        return diagram(
            tree.edges,
            source="source",
            target="target",
            label="label",
            subtitles=subtitles,
            controls=controls,
            direction="right",
            title="",
            show_filters=False,
            key_prefix=f"{key_prefix}_diagram",
        )

    node_ids = list(tree.nodes.keys())
    idx_map = {nid: i for i, nid in enumerate(node_ids)}
    node_labels = [f"{tree.nodes[nid].label} ({tree.nodes[nid].pct_of_total:.1f}%)" for nid in node_ids]
    palette = get_active_palette()
    fig = go.Figure(
        go.Sankey(
            node=dict(
                pad=16,
                thickness=18,
                label=node_labels,
                color=palette["primary"],
            ),
            link=dict(
                source=[idx_map[s] for s in tree.edges["source"]],
                target=[idx_map[t] for t in tree.edges["target"]],
                value=tree.edges["weight"].tolist(),
            ),
        )
    )
    apply_plotly_theme(fig, title=f"{val_col} Decomposition ({' → '.join(dims)})")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_sankey")
    return None
