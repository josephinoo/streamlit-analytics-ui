"""Executive operational components: pivot_explorer and alert_banner."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    sample_dataframe,
    to_pandas,
)
from streamlit_analytics_ui.analytics.bi import compute_scorecard_rows
from streamlit_analytics_ui.themes.design_system import render_empty_state


def pivot_explorer(
    data: Any,
    rows: str | None = None,
    columns: str | None = None,
    values: str | None = None,
    agg: str = "sum",
    title: str = "Pivot Table Explorer",
    max_rows: int = 100_000,
    key_prefix: str = "sau_pivot",
) -> None:
    """Render an interactive Row x Column x Metric pivot table with totals and CSV export."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot pivot an empty DataFrame.")
        return

    cat_cols = get_columns_by_kind(data, "categorical")
    num_cols = get_columns_by_kind(data, "numeric")
    if not cat_cols or not num_cols:
        render_empty_state("Requires at least one categorical and one numeric column.")
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        row_col = rows if rows in cat_cols else st.selectbox(
            "Rows", cat_cols, index=0, key=f"{key_prefix}_rows"
        )
    with c2:
        default_col_idx = 1 if len(cat_cols) > 1 else 0
        col_col = columns if columns in cat_cols else st.selectbox(
            "Columns", cat_cols, index=default_col_idx, key=f"{key_prefix}_cols"
        )
    with c3:
        val_col = values if values in num_cols else st.selectbox(
            "Metric", num_cols, index=0, key=f"{key_prefix}_vals"
        )
    with c4:
        agg_opts = ["sum", "mean", "median", "count", "min", "max"]
        agg_fn = st.selectbox(
            "Aggregation",
            agg_opts,
            index=agg_opts.index(agg) if agg in agg_opts else 0,
            key=f"{key_prefix}_agg",
        )

    cols_needed = list(dict.fromkeys([row_col, col_col, val_col]))
    sampled, was_sampled = sample_dataframe(data, max_rows=max_rows)
    if was_sampled:
        st.caption(f"Pivot computed on a deterministic sample of {max_rows:,} rows.")
    pdf = to_pandas(sampled, cols_needed).dropna()
    if pdf.empty:
        render_empty_state("No non-null rows available for pivot.")
        return

    if row_col == col_col:
        pivot = pdf.groupby(row_col, as_index=True)[[val_col]].agg(agg_fn)
    else:
        pivot = pdf.pivot_table(
            index=row_col,
            columns=col_col,
            values=val_col,
            aggfunc=agg_fn,
            fill_value=0,
            margins=True,
            margins_name="Total",
        )

    st.dataframe(pivot, width="stretch")
    st.download_button(
        "Export Pivot CSV",
        data=pivot.to_csv().encode("utf-8"),
        file_name="pivot_export.csv",
        mime="text/csv",
        icon=":material/download:",
        key=f"{key_prefix}_export",
    )


def alert_banner(
    rules: list[dict[str, Any]],
    title: str | None = None,
) -> None:
    """Evaluate threshold SLA/risk rules and render status banners.

    Each rule dict supports: `label`, `value`, `warn`, `critical`, `direction` ('above' | 'below').
    """
    if title:
        st.subheader(title)
    if not rules:
        return

    for rule in rules:
        label = str(rule.get("label", "Metric"))
        val = float(rule.get("value", 0.0))
        warn = rule.get("warn")
        crit = rule.get("critical")
        direction = rule.get("direction", "above")

        is_crit = False
        is_warn = False
        if direction == "below":
            is_crit = crit is not None and val <= float(crit)
            is_warn = not is_crit and warn is not None and val <= float(warn)
        else:
            is_crit = crit is not None and val >= float(crit)
            is_warn = not is_crit and warn is not None and val >= float(warn)

        if is_crit:
            st.error(f"**CRITICAL — {label}**: `{val:,.2f}` (threshold: {crit})", icon=":material/error:")
        elif is_warn:
            st.warning(f"**WARNING — {label}**: `{val:,.2f}` (threshold: {warn})", icon=":material/warning:")
        else:
            st.success(f"**OK — {label}**: `{val:,.2f}`", icon=":material/check_circle:")


def scorecard_explorer(
    data: Any,
    goals: list[dict[str, Any]] | None = None,
    date_column: str | None = None,
    at_risk_pct: float = 85.0,
    title: str = "Goals Scorecard",
    key_prefix: str = "sau_scorecard",
) -> None:
    """Render a Power BI-style Goals Scorecard with status summary, progress, and sparklines."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot render scorecard on an empty DataFrame.")
        return

    if goals is not None:
        pdf = compute_scorecard_rows(
            data=data,
            goals=goals,
            date_column=date_column,
            at_risk_pct=at_risk_pct,
        )
    else:
        pdf = to_pandas(data).copy()

    if pdf.empty:
        render_empty_state("No goals configured for scorecard.")
        return

    if "status" in pdf.columns:
        counts = pdf["status"].value_counts().to_dict()
        c1, c2, c3 = st.columns(3)
        c1.metric("On Track", int(counts.get("On Track", 0)))
        c2.metric("At Risk", int(counts.get("At Risk", 0)))
        c3.metric("Off Track", int(counts.get("Off Track", 0)))

    col_config: dict[str, Any] = {}
    if "attainment_pct" in pdf.columns:
        max_att = float(pd.to_numeric(pdf["attainment_pct"], errors="coerce").max() or 100.0)
        col_config["attainment_pct"] = st.column_config.ProgressColumn(
            "Attainment %",
            format="%.1f%%",
            min_value=0.0,
            max_value=max(100.0, max_att),
        )
    if "trend" in pdf.columns:
        col_config["trend"] = st.column_config.AreaChartColumn("Trend")

    st.dataframe(
        pdf,
        width="stretch",
        hide_index=True,
        column_config=col_config or None,
        key=f"{key_prefix}_df",
    )
