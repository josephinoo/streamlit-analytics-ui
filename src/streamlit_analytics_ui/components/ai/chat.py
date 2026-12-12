"""Conversational Ask AI data chat component with live component tool-calling."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import streamlit as st

from streamlit_analytics_ui.analytics.ai import ChatProvider, plan_data_response
from streamlit_analytics_ui.components.anomalies.explorer import anomaly_explorer
from streamlit_analytics_ui.components.metrics.kpi import metric_grid
from streamlit_analytics_ui.components.profiling.profile import data_profile
from streamlit_analytics_ui.components.quality.report import data_quality_report
from streamlit_analytics_ui.components.statistics.correlation import correlation_explorer
from streamlit_analytics_ui.components.tables.data_table import data_table
from streamlit_analytics_ui.components.visualization.distribution import (
    distribution_explorer,
    time_series_explorer,
)
from streamlit_analytics_ui.enterprise.audit import AuditEvent, AuditLogger

ComponentToolFn = Callable[..., None]


def _render_kpi_grid(data: Any, key_prefix: str, metrics: list[str] | None = None) -> None:
    if metrics:
        metric_grid(data=data, metrics=metrics)


def _render_distribution(data: Any, key_prefix: str, column: str | None = None) -> None:
    distribution_explorer(data=data, column=column, key_prefix=key_prefix)


def _render_correlation(data: Any, key_prefix: str) -> None:
    correlation_explorer(data=data, key_prefix=key_prefix)


def _render_time_series(data: Any, key_prefix: str, value_column: str | None = None) -> None:
    time_series_explorer(data=data, value_column=value_column, key_prefix=key_prefix)


def _render_anomalies(data: Any, key_prefix: str, column: str | None = None) -> None:
    anomaly_explorer(data=data, column=column, key_prefix=key_prefix)


def _render_data_profile(data: Any, key_prefix: str) -> None:
    data_profile(data=data)


def _render_data_quality(data: Any, key_prefix: str) -> None:
    data_quality_report(data=data)


def _render_data_table(data: Any, key_prefix: str) -> None:
    data_table(data=data, key_prefix=key_prefix)


DEFAULT_COMPONENT_TOOLS: dict[str, ComponentToolFn] = {
    "render_kpi_grid": _render_kpi_grid,
    "render_distribution": _render_distribution,
    "render_correlation": _render_correlation,
    "render_time_series": _render_time_series,
    "render_anomalies": _render_anomalies,
    "render_data_profile": _render_data_profile,
    "render_data_quality": _render_data_quality,
    "render_data_table": _render_data_table,
}


def _execute_tool_calls(
    data: Any,
    tool_calls: list[dict[str, Any]],
    registry: dict[str, ComponentToolFn],
    msg_prefix: str,
) -> None:
    for tc_idx, tc in enumerate(tool_calls):
        name = tc.get("name", "")
        args = tc.get("arguments", {}) or {}
        fn = registry.get(name)
        if fn is not None:
            fn(data=data, key_prefix=f"{msg_prefix}_tc_{tc_idx}", **args)


def ask_ai(
    data: Any,
    title: str = "Ask AI",
    suggestions: list[str] | None = None,
    provider: ChatProvider | None = None,
    mask_pii_for_provider: bool = True,
    extra_tools: dict[str, ComponentToolFn] | None = None,
    audit_logger: AuditLogger | None = None,
    actor: str = "anonymous",
    key_prefix: str = "sau_ai",
) -> None:
    """Render an interactive data chat that can execute live UI component tools."""
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader(title)
        if st.button("Clear", icon=":material/delete_sweep:", key=f"{key_prefix}_clear"):
            st.session_state[f"{key_prefix}_messages"] = []

    history_key = f"{key_prefix}_messages"
    if history_key not in st.session_state:
        st.session_state[history_key] = []

    registry = {**DEFAULT_COMPONENT_TOOLS, **(extra_tools or {})}

    default_suggestions = suggestions or [
        "Summarize this dataset",
        "Check data quality",
        "Top correlations",
        "Detect anomalies",
    ]
    with st.container(horizontal=True):
        for idx, sugg in enumerate(default_suggestions):
            if st.button(sugg, key=f"{key_prefix}_sugg_{idx}"):
                if audit_logger is not None:
                    audit_logger.log(
                        AuditEvent(action="ask_ai", actor=actor, resource=title, details={"question": sugg})
                    )
                st.session_state[history_key].append({"role": "user", "content": sugg})
                resp = plan_data_response(
                    data,
                    sugg,
                    history=st.session_state[history_key],
                    provider=provider,
                    mask_pii_for_provider=mask_pii_for_provider,
                )
                st.session_state[history_key].append(
                    {
                        "role": "assistant",
                        "content": resp.text,
                        "tool_calls": [
                            {"name": tc.name, "arguments": tc.arguments} for tc in resp.tool_calls
                        ],
                    }
                )

    for m_idx, msg in enumerate(st.session_state[history_key]):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("tool_calls"):
                _execute_tool_calls(data, msg["tool_calls"], registry, f"{key_prefix}_m_{m_idx}")

    prompt = st.chat_input("Ask a question about your data...", key=f"{key_prefix}_input")
    if prompt:
        if audit_logger is not None:
            audit_logger.log(
                AuditEvent(action="ask_ai", actor=actor, resource=title, details={"question": prompt})
            )
        st.session_state[history_key].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        resp = plan_data_response(
            data,
            prompt,
            history=st.session_state[history_key],
            provider=provider,
            mask_pii_for_provider=mask_pii_for_provider,
        )
        tc_dicts = [{"name": tc.name, "arguments": tc.arguments} for tc in resp.tool_calls]
        st.session_state[history_key].append(
            {"role": "assistant", "content": resp.text, "tool_calls": tc_dicts}
        )
        with st.chat_message("assistant"):
            st.markdown(resp.text)
            if tc_dicts:
                _execute_tool_calls(
                    data,
                    tc_dicts,
                    registry,
                    f"{key_prefix}_m_{len(st.session_state[history_key])}",
                )
