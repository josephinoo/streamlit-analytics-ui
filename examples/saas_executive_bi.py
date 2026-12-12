"""SaaS Executive Revenue & Growth BI Dashboard (Cairn theme)."""

import streamlit as st

import streamlit_analytics_ui as sau

st.set_page_config(
    page_title="SaaS Executive BI",
    page_icon=":material/monitoring:",
    layout="wide",
)


@st.cache_data
def get_data():
    return sau.load_sample_data(n_rows=4_000, seed=7)


df = get_data()

with sau.analytics_dashboard("SaaS Executive BI", theme="cairn"):
    sau.metric_grid(
        data=df,
        metrics=["revenue", "profit", "orders", "customers"],
        comparison="previous_period",
        targets={"revenue": 3_500_000.0, "profit": 1_200_000.0},
    )

    filtered = sau.smart_filter(
        data=df,
        columns=["country", "category", "channel", "date"],
        key_prefix="exec_filter",
    )

    col_left, col_right = st.columns([1.6, 1.0])
    with col_left:
        sau.time_series_explorer(
            filtered,
            date_column="date",
            value_column="revenue",
            title="Revenue Trend & 7-Day Rolling Average",
            key_prefix="exec_ts",
        )
    with col_right:
        st.subheader("Executive Insights")
        for line in sau.generate_insights(filtered):
            st.info(line)
        sau.anomaly_explorer(filtered, column="revenue", key_prefix="exec_anom")
