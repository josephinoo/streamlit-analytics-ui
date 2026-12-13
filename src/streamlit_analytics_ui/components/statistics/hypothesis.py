"""Interactive two-group statistical hypothesis testing component."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    to_pandas,
)
from streamlit_analytics_ui.analytics.statistics import compare_two_groups
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    render_empty_state,
    render_error_state,
)


def hypothesis_tester(
    data: Any,
    value_col: str | None = None,
    group_col: str | None = None,
    title: str = "Hypothesis Tester",
    key_prefix: str = "sau_hyp",
) -> None:
    """Render an interactive two-group comparison (Welch's t-test or Mann-Whitney U)."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot run hypothesis tests on an empty DataFrame.")
        return

    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    if not num_cols or not cat_cols:
        render_empty_state("Requires at least one numeric and one categorical column.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        val_sel = value_col if value_col in num_cols else st.selectbox(
            "Numeric Metric", num_cols, key=f"{key_prefix}_val"
        )
    with c2:
        grp_sel = group_col if group_col in cat_cols else st.selectbox(
            "Group Column", cat_cols, key=f"{key_prefix}_grp"
        )
    with c3:
        test_mode = (
            st.segmented_control(
                "Test Type",
                options=["Parametric (Welch)", "Non-parametric (Mann-Whitney)"],
                default="Parametric (Welch)",
                key=f"{key_prefix}_mode",
            )
            or "Parametric (Welch)"
        )

    pdf = to_pandas(data, [val_sel, grp_sel]).dropna()
    groups = sorted(pdf[grp_sel].astype(str).unique().tolist())
    if len(groups) < 2:
        render_empty_state(f"Column '{grp_sel}' needs at least 2 distinct groups.")
        return

    g1, g2 = st.columns(2)
    with g1:
        group_a = st.selectbox("Group A", groups, index=0, key=f"{key_prefix}_ga")
    with g2:
        group_b = st.selectbox("Group B", groups, index=1, key=f"{key_prefix}_gb")

    if group_a == group_b:
        render_empty_state("Select two different groups to compare.")
        return

    try:
        res = compare_two_groups(
            pdf,
            value_col=val_sel,
            group_col=grp_sel,
            group_a=group_a,
            group_b=group_b,
            parametric=test_mode.startswith("Parametric"),
        )
    except ValueError as exc:
        render_error_state(str(exc))
        return

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Test", res.test_name)
    m2.metric("p-value", f"{res.p_value:.4g}")
    m3.metric("Mean Diff (A - B)", f"{res.mean_diff:,.3f}")
    m4.metric("95% CI", f"[{res.ci_95_low:,.2f}, {res.ci_95_high:,.2f}]")
    st.caption(res.note)

    sub_df = pdf[pdf[grp_sel].astype(str).isin([group_a, group_b])]
    fig = px.box(sub_df, x=grp_sel, y=val_sel, color=grp_sel)
    apply_plotly_theme(fig, title=f"{val_sel}: {group_a} vs {group_b}")
    st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")
