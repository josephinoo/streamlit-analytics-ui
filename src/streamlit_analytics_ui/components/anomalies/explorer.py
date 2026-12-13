"""Interactive anomaly detection explorer component."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    row_count,
    to_numpy_1d,
)
from streamlit_analytics_ui.analytics.anomalies import detect_anomalies
from streamlit_analytics_ui.themes.design_system import (
    apply_plotly_theme,
    get_active_palette,
    render_empty_state,
    render_error_state,
)


def anomaly_explorer(
    data: Any,
    column: str | None = None,
    title: str = "Anomaly Explorer",
    max_points: int = 10_000,
    key_prefix: str = "sau_anom",
) -> None:
    """Render interactive anomaly detection with method selection and highlighted plot."""
    st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("Cannot detect anomalies on an empty DataFrame.")
        return

    num_cols = get_columns_by_kind(data, "numeric")
    if not num_cols:
        render_empty_state("No numeric columns available for anomaly detection.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        col_sel = (
            column
            if column in num_cols
            else st.selectbox("Column", num_cols, key=f"{key_prefix}_col")
        )
    with c2:
        method = st.selectbox(
            "Method",
            options=["zscore", "iqr", "isolation_forest", "lof"],
            key=f"{key_prefix}_method",
        )
    with c3:
        if method in ("zscore", "iqr"):
            threshold = st.slider(
                "Threshold", min_value=1.0, max_value=5.0, value=3.0 if method == "zscore" else 1.5,
                step=0.1, key=f"{key_prefix}_thresh",
            )
            contamination = 0.02
        else:
            threshold = 3.0
            contamination = st.slider(
                "Contamination", min_value=0.005, max_value=0.20, value=0.02, step=0.005,
                key=f"{key_prefix}_contam",
            )

    try:
        res = detect_anomalies(
            data=data,
            column=col_sel,
            method=method,  # type: ignore[arg-type]
            threshold=threshold,
            contamination=contamination,
        )
    except ImportError as exc:
        render_error_state(str(exc))
        return

    st.info(res.summary)
    st.caption(res.caveat)

    arr = to_numpy_1d(data, col_sel, dropna=True).astype(float)
    plot_df = pd.DataFrame(
        {
            "index": range(len(arr)),
            col_sel: arr,
            "status": ["Anomaly" if m else "Normal" for m in res.mask],
        }
    )
    if len(plot_df) > max_points:
        # Keep all anomalies + a deterministic sample of normal points
        anoms = plot_df[plot_df["status"] == "Anomaly"]
        normals = plot_df[plot_df["status"] == "Normal"].sample(
            n=max(1, max_points - len(anoms)), random_state=42
        )
        plot_df = pd.concat([anoms, normals]).sort_values("index")

    palette = get_active_palette()
    fig = px.scatter(
        plot_df,
        x="index",
        y=col_sel,
        color="status",
        color_discrete_map={"Normal": palette["primary"], "Anomaly": palette["danger"]},
        opacity=0.75,
    )
    apply_plotly_theme(fig, title=f"{col_sel} Anomalies ({method})")
    st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_chart")
