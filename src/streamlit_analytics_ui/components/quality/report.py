"""Data quality and distribution drift report components."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.analytics.quality import (
    detect_distribution_drift,
    evaluate_data_quality,
)
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    get_active_palette,
    render_empty_state,
)


def data_quality_report(data: Any, title: str = "Data Quality Report") -> None:
    """Render composite data quality score, metrics, and detected issues."""
    st.subheader(title)
    report = evaluate_data_quality(data)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Quality Score", f"{report.score:.1f} / 100")
    c2.metric("Missing Cells", f"{report.missing_pct:.2f}%")
    c3.metric("Duplicate Rows", f"{report.duplicate_rows:,}")
    c4.metric("Constant Columns", f"{len(report.constant_columns)}")

    st.progress(min(1.0, max(0.0, report.score / 100.0)))

    if report.issues:
        for issue in report.issues:
            st.warning(issue)
    else:
        st.success("No data quality issues detected.")


def drift_explorer(
    reference: Any,
    current: Any,
    columns: list[str] | None = None,
    title: str = "Distribution Drift Explorer",
    key_prefix: str = "sau_drift",
) -> None:
    """Render 2-sample KS distribution drift chart and table between reference and current data."""
    st.subheader(title)
    drift_df = detect_distribution_drift(reference, current, columns=columns)
    if drift_df.empty:
        render_empty_state("No numeric columns with sufficient observations for drift analysis.")
        return

    palette = get_active_palette()
    fig = px.bar(
        drift_df,
        x="column",
        y="ks_statistic",
        color="drift_detected_at_05",
        color_discrete_map={True: palette["danger"], False: palette["secondary"]},
    )
    apply_plotly_theme(fig, title="KS Statistic by Column (p < 0.05 highlighted)")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
    st.dataframe(drift_df, width="stretch", hide_index=True)
