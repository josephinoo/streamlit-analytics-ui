"""Comprehensive demo application for streamlit-analytics-ui."""

import streamlit as st

import streamlit_analytics_ui as sau

st.set_page_config(
    page_title="streamlit-analytics-ui Demo",
    page_icon=":material/insights:",
    layout="wide",
)

df = sau.load_sample_data(n_rows=3_000)

with sau.analytics_dashboard("streamlit-analytics-ui — Demo"):
    sau.metric_grid(
        data=df,
        metrics=["revenue", "profit", "orders", "customers"],
        comparison="previous_period",
    )

    filtered_df = sau.smart_filter(
        data=df,
        columns=["country", "category", "date", "revenue"],
    )

    tabs = st.tabs(
        [
            "Profiling & Quality",
            "Distributions & Time Series",
            "Statistics & Correlations",
            "Anomalies & ML",
            "Data Table & AI Insights",
        ]
    )

    with tabs[0]:
        sau.data_profile(filtered_df)
        sau.data_quality_report(filtered_df)

    with tabs[1]:
        sau.distribution_explorer(filtered_df, column="revenue")
        sau.time_series_explorer(filtered_df, date_column="date", value_column="revenue")

    with tabs[2]:
        sau.correlation_explorer(filtered_df)

    with tabs[3]:
        sau.anomaly_explorer(filtered_df, column="revenue")
        sau.feature_importance_explorer(filtered_df, target="revenue")

    with tabs[4]:
        st.subheader("Automated Local Insights")
        for insight in sau.generate_insights(filtered_df):
            st.write(f"- {insight}")
        sau.ask_ai(filtered_df)
        sau.data_table(filtered_df)
