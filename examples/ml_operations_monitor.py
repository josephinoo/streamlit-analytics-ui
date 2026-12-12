"""ML Operations & Data Quality Monitor (Cairn Lab theme)."""

import numpy as np
import streamlit as st

import streamlit_analytics_ui as sau
from streamlit_analytics_ui.analytics.quality import detect_distribution_drift

st.set_page_config(
    page_title="MLOps & Data Quality Monitor",
    page_icon=":material/model_training:",
    layout="wide",
)

df = sau.load_sample_data(n_rows=2_500, seed=99)
mid = len(df) // 2
baseline_df = df.iloc[:mid]
current_df = df.iloc[mid:]

with sau.analytics_dashboard("MLOps & Data Quality Monitor", theme="cairn_lab"):
    tabs = st.tabs(["Data Quality & Drift", "Feature Importance", "Classification Eval"])

    with tabs[0]:
        sau.data_quality_report(current_df, title="Current Window Quality")
        st.subheader("Distribution Drift (Baseline vs Current)")
        drift_df = detect_distribution_drift(
            baseline_df, current_df, columns=["revenue", "profit", "orders"]
        )
        st.dataframe(drift_df, use_container_width=True, hide_index=True)

    with tabs[1]:
        sau.feature_importance_explorer(current_df, target="revenue", key_prefix="mlops_fi")

    with tabs[2]:
        rng = np.random.default_rng(42)
        y_true = rng.choice(["retained", "churned"], size=200, p=[0.75, 0.25])
        y_pred = np.where(rng.random(200) < 0.85, y_true, rng.choice(["retained", "churned"], 200))
        sau.classification_report_view(y_true, y_pred, title="Churn Model Evaluation")
