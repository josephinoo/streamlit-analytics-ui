"""Machine learning feature importance and classification evaluation components."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import get_columns_by_kind, row_count
from streamlit_analytics_ui.analytics.ml import (
    compute_feature_importance,
    evaluate_classification,
)
from streamlit_analytics_ui.themes.design_system import (
    PALETTE,
    apply_plotly_theme,
    render_empty_state,
)


def feature_importance_explorer(
    data: Any,
    target: str | None = None,
    title: str = "Feature Importance Explorer",
    key_prefix: str = "sau_ml_fi",
) -> None:
    """Render feature importance bar chart against a selected numeric target."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot compute feature importance on an empty DataFrame.")
        return

    num_cols = get_columns_by_kind(data, "numeric")
    if len(num_cols) < 2:
        render_empty_state("At least 2 numeric columns are required.")
        return

    tgt = target if target in num_cols else st.selectbox(
        "Target Column", num_cols, key=f"{key_prefix}_target"
    )
    imp_df = compute_feature_importance(data, target=tgt)
    if imp_df.empty:
        render_empty_state("Insufficient non-null rows to compute feature importance.")
        return

    method = imp_df["method"].iloc[0]
    fig = px.bar(
        imp_df,
        x="importance",
        y="feature",
        orientation="h",
        color_discrete_sequence=[PALETTE["secondary"]],
    )
    apply_plotly_theme(fig, title=f"Feature Importance for '{tgt}' ({method})")
    st.plotly_chart(fig, use_container_width=True)


def classification_report_view(
    y_true: Any,
    y_pred: Any,
    title: str = "Classification Evaluation",
) -> None:
    """Render classification metrics and confusion matrix heatmap."""
    st.subheader(title)
    summary = evaluate_classification(y_true, y_pred)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Accuracy", f"{summary.accuracy:.3f}")
    c2.metric("Precision (Macro)", f"{summary.precision_macro:.3f}")
    c3.metric("Recall (Macro)", f"{summary.recall_macro:.3f}")
    c4.metric("F1 (Macro)", f"{summary.f1_macro:.3f}")

    fig = px.imshow(
        summary.confusion_matrix,
        text_auto=True,
        color_continuous_scale="Blues",
        aspect="auto",
    )
    apply_plotly_theme(fig, title="Confusion Matrix")
    st.plotly_chart(fig, use_container_width=True)
