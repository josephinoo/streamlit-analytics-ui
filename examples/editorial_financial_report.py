"""Editorial Financial Report (Ivory theme)."""

import streamlit as st

import streamlit_analytics_ui as sau

st.set_page_config(
    page_title="Editorial Financial Report",
    page_icon=":material/article:",
    layout="wide",
)

df = sau.load_sample_data(n_rows=2_000, seed=12)

with sau.analytics_dashboard("Quarterly Financial Report", theme="ivory"):
    st.caption("Prepared with warm editorial typography and interactive statistical drill-downs.")

    sau.metric_grid(
        data=df,
        metrics=["revenue", "profit", "orders"],
        comparison="previous_period",
        columns_per_row=3,
    )

    filtered = sau.smart_filter(
        data=df,
        columns=["country", "category", "date"],
        key_prefix="ivory_filter",
    )

    col_a, col_b = st.columns(2)
    with col_a:
        sau.distribution_explorer(filtered, column="profit", key_prefix="ivory_dist")
    with col_b:
        sau.correlation_explorer(filtered, key_prefix="ivory_corr")

    sau.data_table(filtered, title="Underlying Ledger", page_size=15, key_prefix="ivory_tbl")
