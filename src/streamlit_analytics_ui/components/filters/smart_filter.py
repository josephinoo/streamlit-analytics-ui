"""Schema-aware smart filtering component for Pandas and Polars DataFrames."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    detect_backend,
    get_schema,
    row_count,
    validate_columns,
)
from streamlit_analytics_ui.themes.design_system import render_empty_state


def smart_filter(
    data: Any,
    columns: list[str] | None = None,
    presets: dict[str, dict[str, Any]] | None = None,
    sync_url: bool = False,
    key_prefix: str = "sau_filter",
    max_categorical_options: int = 200,
) -> Any:
    """Render dynamic schema-based filters and return the filtered DataFrame.

    Supports dependent/cascading clamping, one-click presets, and optional URL query-param sync.
    Preserves the caller's DataFrame type (Pandas or Polars).
    """
    if row_count(data) == 0:
        render_empty_state("Cannot filter an empty DataFrame.")
        return data

    backend = detect_backend(data)
    schema = get_schema(data)
    if columns is not None:
        validate_columns(data, columns)
        allowed = set(columns)
        schema = [s for s in schema if s.name in allowed]

    with st.expander("Filters", expanded=True, icon=":material/filter_alt:"):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.caption("Filter dataset by schema")
            if st.button("Reset", icon=":material/restart_alt:", key=f"{key_prefix}_reset"):
                for s in schema:
                    st.session_state.pop(f"{key_prefix}_{s.name}", None)
                    if sync_url:
                        st.query_params.pop(f"{key_prefix}_{s.name}", None)

        if presets:
            with st.container(horizontal=True):
                for p_idx, (preset_name, preset_values) in enumerate(presets.items()):
                    if st.button(preset_name, key=f"{key_prefix}_preset_{p_idx}"):
                        for col_k, col_v in preset_values.items():
                            st.session_state[f"{key_prefix}_{col_k}"] = col_v

        filter_cols = st.columns(min(3, max(1, len(schema))))
        filtered = data

        for idx, col_schema in enumerate(schema):
            col_name = col_schema.name
            widget_key = f"{key_prefix}_{col_name}"
            container = filter_cols[idx % len(filter_cols)]

            with container:
                if col_schema.kind == "categorical":
                    if backend == "pandas":
                        unique_vals = sorted(
                            filtered[col_name].dropna().astype(str).unique().tolist()
                        )
                    else:
                        unique_vals = sorted(
                            filtered[col_name].drop_nulls().cast(str).unique().to_list()
                        )
                    if not unique_vals or len(unique_vals) > max_categorical_options:
                        continue

                    if sync_url and widget_key not in st.session_state:
                        url_vals = [
                            v for v in st.query_params.get_all(widget_key) if v in unique_vals
                        ]
                        if url_vals:
                            st.session_state[widget_key] = url_vals

                    if widget_key in st.session_state:
                        st.session_state[widget_key] = [
                            v for v in st.session_state[widget_key] if v in unique_vals
                        ]

                    selected = st.multiselect(
                        col_name.replace("_", " ").title(),
                        options=unique_vals,
                        default=[],
                        key=widget_key,
                    )
                    if sync_url:
                        if selected:
                            st.query_params[widget_key] = selected
                        else:
                            st.query_params.pop(widget_key, None)

                    if selected:
                        if backend == "pandas":
                            filtered = filtered[filtered[col_name].astype(str).isin(selected)]
                        else:
                            import polars as pl

                            filtered = filtered.filter(pl.col(col_name).cast(pl.Utf8).is_in(selected))

                elif col_schema.kind == "numeric":
                    if backend == "pandas":
                        s_num = pd.to_numeric(filtered[col_name], errors="coerce").dropna()
                        if s_num.empty:
                            continue
                        min_v, max_v = float(s_num.min()), float(s_num.max())
                    else:
                        s_num = filtered[col_name].drop_nulls()
                        if len(s_num) == 0:
                            continue
                        min_v, max_v = float(s_num.min()), float(s_num.max())

                    if min_v >= max_v:
                        continue

                    if widget_key in st.session_state:
                        cur_lo, cur_hi = st.session_state[widget_key]
                        st.session_state[widget_key] = (
                            max(min_v, min(float(cur_lo), max_v)),
                            min(max_v, max(float(cur_hi), min_v)),
                        )

                    sel_range = st.slider(
                        col_name.replace("_", " ").title(),
                        min_value=min_v,
                        max_value=max_v,
                        value=(min_v, max_v),
                        key=widget_key,
                    )
                    if sel_range != (min_v, max_v):
                        lo, hi = sel_range
                        if backend == "pandas":
                            filtered = filtered[
                                (filtered[col_name] >= lo) & (filtered[col_name] <= hi)
                            ]
                        else:
                            import polars as pl

                            filtered = filtered.filter(
                                (pl.col(col_name) >= lo) & (pl.col(col_name) <= hi)
                            )

                elif col_schema.kind == "datetime":
                    if backend == "pandas":
                        s_dt = pd.to_datetime(filtered[col_name], errors="coerce").dropna()
                        if s_dt.empty:
                            continue
                        min_d, max_d = s_dt.min().date(), s_dt.max().date()
                    else:
                        s_dt = filtered[col_name].drop_nulls()
                        if len(s_dt) == 0:
                            continue
                        min_raw, max_raw = s_dt.min(), s_dt.max()
                        min_d = min_raw.date() if hasattr(min_raw, "date") else min_raw
                        max_d = max_raw.date() if hasattr(max_raw, "date") else max_raw

                    if min_d >= max_d:
                        continue
                    sel_dates = st.date_input(
                        col_name.replace("_", " ").title(),
                        value=(min_d, max_d),
                        min_value=min_d,
                        max_value=max_d,
                        key=widget_key,
                    )
                    if isinstance(sel_dates, tuple) and len(sel_dates) == 2:
                        d_start, d_end = sel_dates
                        if backend == "pandas":
                            dt_series = pd.to_datetime(filtered[col_name], errors="coerce").dt.date
                            filtered = filtered[(dt_series >= d_start) & (dt_series <= d_end)]
                        else:
                            import polars as pl

                            filtered = filtered.filter(
                                (pl.col(col_name).cast(pl.Date) >= d_start)
                                & (pl.col(col_name).cast(pl.Date) <= d_end)
                            )

        st.caption(f"Showing {row_count(filtered):,} of {row_count(data):,} rows")
    return filtered
