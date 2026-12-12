"""KPI cards and metric grid components."""

from __future__ import annotations

from typing import Any, Literal

import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import row_count
from streamlit_analytics_ui.analytics.metrics import AggFunc, compute_metric_summary
from streamlit_analytics_ui.enterprise.i18n import format_number, t
from streamlit_analytics_ui.themes.design_system import render_empty_state


def kpi_card(
    data: Any,
    column: str,
    label: str | None = None,
    agg: AggFunc = "sum",
    comparison: Literal["previous_period", "none"] = "none",
    date_column: str | None = None,
    target: float | None = None,
    show_sparkline: bool = True,
    certified: bool = False,
    definition: str | None = None,
    currency: str | None = None,
    locale: str = "en",
    key: str | None = None,
) -> None:
    """Render a native Streamlit KPI card with optional delta, sparkline, target, and certification."""
    summary = compute_metric_summary(
        data=data,
        column=column,
        agg=agg,
        comparison=comparison,
        date_column=date_column,
        target=target,
    )
    display_label = label or column.replace("_", " ").title()
    delta_str: str | None = None
    if summary.delta_pct is not None:
        delta_str = f"{summary.delta_pct:+.1f}% vs prev"

    chart_data = (
        summary.sparkline
        if show_sparkline and summary.sparkline and len(summary.sparkline) >= 2
        else None
    )

    st.metric(
        label=display_label,
        value=format_number(summary.value, locale=locale, currency=currency),
        delta=delta_str,
        help=definition,
        border=True,
        chart_data=chart_data,
        chart_type="area",
    )
    if certified:
        st.caption(f":material/verified: {t('certified', lang=locale)}")
    if summary.target_attainment_pct is not None:
        st.caption(f"Target attainment: {summary.target_attainment_pct:.1f}%")
        st.progress(min(1.0, max(0.0, summary.target_attainment_pct / 100.0)))


def metric_grid(
    data: Any,
    metrics: list[str],
    agg: AggFunc = "sum",
    comparison: Literal["previous_period", "none"] = "none",
    date_column: str | None = None,
    targets: dict[str, float] | None = None,
    show_sparkline: bool = True,
    columns_per_row: int = 4,
) -> None:
    """Render a responsive grid of KPI cards."""
    if row_count(data) == 0:
        render_empty_state("Cannot render metrics: DataFrame is empty.")
        return
    if not metrics:
        return

    n_cols = min(columns_per_row, len(metrics))
    for i in range(0, len(metrics), n_cols):
        row_metrics = metrics[i : i + n_cols]
        cols = st.columns(len(row_metrics))
        for col_widget, metric_name in zip(cols, row_metrics, strict=True):
            with col_widget:
                kpi_card(
                    data=data,
                    column=metric_name,
                    agg=agg,
                    comparison=comparison,
                    date_column=date_column,
                    target=targets.get(metric_name) if targets else None,
                    show_sparkline=show_sparkline,
                    key=f"sau_kpi_{metric_name}_{i}",
                )
