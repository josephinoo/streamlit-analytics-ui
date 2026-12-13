"""Machine learning feature importance and classification evaluation components."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import get_columns_by_kind, row_count
from streamlit_analytics_ui.analytics.ml import (
    compute_feature_importance,
    compute_regression_residuals,
    compute_roc_pr_curves,
    evaluate_classification,
)
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    get_active_palette,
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

    palette = get_active_palette()
    method = imp_df["method"].iloc[0]
    fig = px.bar(
        imp_df,
        x="importance",
        y="feature",
        orientation="h",
        color_discrete_sequence=[palette["secondary"]],
    )
    apply_plotly_theme(fig, title=f"Feature Importance for '{tgt}' ({method})")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def classification_report_view(
    y_true: Any,
    y_pred: Any,
    title: str = "Classification Evaluation",
    key_prefix: str = "sau_ml_cls",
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
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")


def roc_pr_explorer(
    y_true: Any,
    y_score: Any,
    title: str = "ROC & Precision-Recall Curves",
    key_prefix: str = "sau_ml_roc",
) -> None:
    """Render side-by-side ROC and Precision-Recall curves with AUC scores."""
    st.subheader(title)
    curves = compute_roc_pr_curves(y_true, y_score)

    c1, c2 = st.columns(2)
    with c1:
        fig_roc = go.Figure()
        fig_roc.add_trace(go.Scatter(x=curves.fpr, y=curves.tpr, mode="lines", name=f"AUC = {curves.roc_auc:.3f}"))
        fig_roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash"), name="Random"))
        apply_plotly_theme(fig_roc, title=f"ROC Curve (AUC = {curves.roc_auc:.3f})")
        st.plotly_chart(fig_roc, width="stretch", key=f"{key_prefix}_roc_chart")

    with c2:
        fig_pr = go.Figure()
        fig_pr.add_trace(go.Scatter(x=curves.recall, y=curves.precision, mode="lines", name=f"AUC = {curves.pr_auc:.3f}"))
        apply_plotly_theme(fig_pr, title=f"Precision-Recall Curve (AUC = {curves.pr_auc:.3f})")
        st.plotly_chart(fig_pr, width="stretch", key=f"{key_prefix}_pr_chart")


def regression_residuals_view(
    y_true: Any,
    y_pred: Any,
    title: str = "Regression Residual Analysis",
    key_prefix: str = "sau_ml_reg",
) -> None:
    """Render MAE, RMSE, R^2, and predicted-vs-residual scatter plot."""
    st.subheader(title)
    summary = compute_regression_residuals(y_true, y_pred)

    c1, c2, c3 = st.columns(3)
    c1.metric("MAE", f"{summary.mae:,.4f}")
    c2.metric("RMSE", f"{summary.rmse:,.4f}")
    c3.metric("R²", f"{summary.r2:.4f}")

    palette = get_active_palette()
    plot_df = pd.DataFrame({"Predicted": summary.y_pred, "Residual": summary.residuals})
    fig = px.scatter(plot_df, x="Predicted", y="Residual", opacity=0.7)
    fig.add_hline(y=0, line_dash="dash", line_color=palette["muted"])
    apply_plotly_theme(fig, title="Residuals vs Predicted")
    st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")
