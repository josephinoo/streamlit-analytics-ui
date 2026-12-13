"""Advanced interactive data table component."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import (
    get_column_names,
    row_count,
    sample_dataframe,
    to_pandas,
)
from streamlit_analytics_ui.enterprise.audit import AuditEvent, AuditLogger
from streamlit_analytics_ui.enterprise.export import ExportFormat, export_dataframe
from streamlit_analytics_ui.enterprise.security import AccessPolicy, apply_access_policy
from streamlit_analytics_ui.themes.design_system import get_active_palette, render_empty_state


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) == 6:
        return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)
    return 15, 98, 254


def _apply_color_scale(df: pd.DataFrame, color_columns: list[str], hex_color: str) -> Any:
    r, g, b = _hex_to_rgb(hex_color)
    styler = df.style
    for col in color_columns:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue
        lo, hi = float(series.min()), float(series.max())
        span = hi - lo

        def _cell_bg(val: Any, _lo: float = lo, _span: float = span) -> str:
            try:
                num = float(val)
            except (TypeError, ValueError):
                return ""
            if pd.isna(num):
                return ""
            ratio = 0.25 if _span <= 0 else max(0.0, min(1.0, (num - _lo) / _span))
            alpha = 0.08 + 0.32 * ratio
            return f"background-color: rgba({r}, {g}, {b}, {alpha:.2f})"

        styler = styler.map(_cell_bg, subset=[col])
    return styler


def data_table(
    data: Any,
    title: str = "Data Explorer",
    page_size: int = 25,
    progress_columns: list[str] | None = None,
    enable_row_detail: bool = False,
    policy: AccessPolicy | None = None,
    audit_logger: AuditLogger | None = None,
    classification: str | None = None,
    export_format: ExportFormat = "csv",
    max_rows: int = 50_000,
    key_prefix: str = "sau_table",
    color_columns: list[str] | None = None,
    sparkline_columns: list[str] | None = None,
) -> None:
    """Render an interactive table with search, column visibility, RBAC, audit, and export."""
    st.subheader(title)
    if classification:
        st.caption(f"Classification: **{classification}**")
    if policy is not None:
        data = apply_access_policy(data, policy)
    total = row_count(data)
    if total == 0:
        render_empty_state("No rows to display.")
        return

    all_cols = get_column_names(data)
    c1, c2 = st.columns([2, 2])
    with c1:
        search = st.text_input(
            "Search", value="", placeholder="Filter rows...", key=f"{key_prefix}_search"
        )
    with c2:
        visible_cols = st.multiselect(
            "Columns",
            options=all_cols,
            default=all_cols,
            key=f"{key_prefix}_cols",
        )

    if not visible_cols:
        render_empty_state("Select at least one column to display.")
        return

    data, was_sampled = sample_dataframe(data, max_rows=max_rows)
    if was_sampled:
        st.caption(f"Showing a deterministic sample of {max_rows:,} rows (from {total:,} total) for responsiveness.")

    pdf = to_pandas(data, visible_cols)
    if search.strip():
        q = search.strip().lower()
        mask = pdf.astype(str).apply(lambda col: col.str.lower().str.contains(q, na=False)).any(axis=1)
        pdf = pdf[mask]

    filtered_total = len(pdf)
    if filtered_total == 0:
        render_empty_state("No rows match your search query.")
        return

    total_pages = max(1, (filtered_total + page_size - 1) // page_size)
    page = st.number_input(
        f"Page (1–{total_pages})",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key=f"{key_prefix}_page",
    )
    start = (int(page) - 1) * page_size
    end = min(start + page_size, filtered_total)
    page_df = pdf.iloc[start:end]

    col_config: dict[str, Any] = {}
    if progress_columns:
        for pcol in progress_columns:
            if pcol in page_df.columns:
                s_num = pd.to_numeric(page_df[pcol], errors="coerce").dropna()
                max_val = float(s_num.max()) if not s_num.empty and float(s_num.max()) > 0 else 100.0
                col_config[pcol] = st.column_config.ProgressColumn(
                    pcol.replace("_", " ").title(),
                    min_value=0.0,
                    max_value=max_val,
                )
    if sparkline_columns:
        for scol in sparkline_columns:
            if scol in page_df.columns:
                col_config[scol] = st.column_config.AreaChartColumn(scol.replace("_", " ").title())

    active_color_cols = [c for c in (color_columns or []) if c in page_df.columns]
    table_obj: Any = (
        _apply_color_scale(page_df, active_color_cols, get_active_palette()["primary"])
        if active_color_cols
        else page_df
    )

    if enable_row_detail:
        event = st.dataframe(
            table_obj,
            width="stretch",
            hide_index=True,
            column_config=col_config or None,
            on_select="rerun",
            selection_mode="single-row",
            key=f"{key_prefix}_df",
        )
        selected_rows = getattr(getattr(event, "selection", None), "rows", [])
        if selected_rows:
            row_idx = selected_rows[0]
            if 0 <= row_idx < len(page_df):
                with st.expander("Selected Row Details", expanded=True):
                    st.json(page_df.iloc[row_idx].to_dict())
    else:
        st.dataframe(
            table_obj,
            width="stretch",
            hide_index=True,
            column_config=col_config or None,
        )

    foot_l, foot_r = st.columns([3, 1])
    with foot_l:
        st.caption(f"Showing rows {start + 1:,}–{end:,} of {filtered_total:,} matching rows.")
    with foot_r:
        can_export = policy.allow_export if policy is not None else True
        if can_export:
            payload, fname, mime = export_dataframe(
                pdf, fmt=export_format, classification=classification
            )
            clicked = st.download_button(
                f"Export {export_format.upper()}",
                data=payload,
                file_name=fname,
                mime=mime,
                icon=":material/download:",
                key=f"{key_prefix}_export",
                width="stretch",
            )
            if clicked and audit_logger is not None:
                audit_logger.log(
                    AuditEvent(
                        action="export_data",
                        actor=policy.role if policy else "anonymous",
                        resource=title,
                        details={"format": export_format, "rows": len(pdf)},
                    )
                )
