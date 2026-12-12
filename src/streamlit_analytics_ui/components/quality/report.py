"""Data quality report component."""

from __future__ import annotations

from typing import Any

import streamlit as st

from streamlit_analytics_ui.analytics.quality import evaluate_data_quality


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
