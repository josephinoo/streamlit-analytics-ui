"""Optional local AI / rule-based insight & Q&A generation (zero API keys required)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from streamlit_analytics_ui.adapters.dataframe import (
    get_column_names,
    get_columns_by_kind,
    row_count,
    to_pandas,
)
from streamlit_analytics_ui.analytics.anomalies import detect_anomalies
from streamlit_analytics_ui.analytics.metrics import compute_metric_summary
from streamlit_analytics_ui.analytics.profiling import profile_dataset
from streamlit_analytics_ui.analytics.quality import evaluate_data_quality
from streamlit_analytics_ui.analytics.statistics import (
    compute_correlation_matrix,
    top_correlated_pairs,
)


class InsightProvider(Protocol):
    """Protocol for pluggable dataset insight generators."""

    def summarize(self, data: Any) -> list[str]:
        """Return a list of plain-language analytical insights."""
        ...


class ChatProvider(Protocol):
    """Protocol for pluggable conversational data Q&A providers."""

    def answer(self, data: Any, question: str, history: list[dict[str, str]]) -> str:
        """Answer a natural-language question about `data`."""
        ...


@dataclass(frozen=True)
class ToolCall:
    """Represents a component-rendering tool invocation requested by Ask AI."""

    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ChatResponse:
    """Structured Ask AI response containing text and optional UI component tool calls."""

    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)


CHAT_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "render_kpi_grid",
        "description": "Render a KPI metric grid for numeric columns.",
        "parameters": {"metrics": {"type": "array", "items": {"type": "string"}}},
    },
    {
        "name": "render_distribution",
        "description": "Render a distribution explorer (histogram/box/violin) for a numeric column.",
        "parameters": {"column": {"type": "string"}},
    },
    {
        "name": "render_correlation",
        "description": "Render an interactive correlation matrix and top correlated pairs.",
        "parameters": {},
    },
    {
        "name": "render_time_series",
        "description": "Render a time-series trend chart with rolling average.",
        "parameters": {"value_column": {"type": "string"}},
    },
    {
        "name": "render_anomalies",
        "description": "Render an anomaly detection explorer for a numeric column.",
        "parameters": {"column": {"type": "string"}},
    },
    {
        "name": "render_data_profile",
        "description": "Render dataset overview and per-column profiling table.",
        "parameters": {},
    },
    {
        "name": "render_data_quality",
        "description": "Render composite data quality score and issues.",
        "parameters": {},
    },
    {
        "name": "render_data_table",
        "description": "Render an interactive searchable data table.",
        "parameters": {},
    },
]


class RuleBasedInsightProvider:
    """Deterministic, local-only insight generator requiring no external API."""

    def summarize(self, data: Any) -> list[str]:
        overview, profiles = profile_dataset(data)
        if overview.rows == 0:
            return ["Dataset is empty (0 rows)."]

        insights = [
            f"Dataset contains {overview.rows:,} rows and {overview.columns} columns "
            f"({overview.missing_pct:.2f}% missing cells, {overview.duplicate_rows:,} duplicate rows)."
        ]
        if overview.constant_columns:
            insights.append(
                f"Constant columns detected (consider dropping): {', '.join(overview.constant_columns)}."
            )

        high_outliers = [
            p for p in profiles if p.outlier_count_iqr is not None and p.outlier_count_iqr > 0
        ]
        if high_outliers:
            top = max(high_outliers, key=lambda p: p.outlier_count_iqr or 0)
            insights.append(
                f"Column '{top.name}' has {top.outlier_count_iqr:,} potential IQR outliers."
            )

        corr = compute_correlation_matrix(data)
        pairs = top_correlated_pairs(corr, top_n=1)
        if not pairs.empty:
            row = pairs.iloc[0]
            insights.append(
                f"Strongest linear correlation: '{row['column_a']}' & '{row['column_b']}' "
                f"(r = {row['correlation']:.2f})."
            )
        return insights


def generate_insights(data: Any, provider: InsightProvider | None = None) -> list[str]:
    """Generate dataset insights using the given provider or the default local provider."""
    active = provider if provider is not None else RuleBasedInsightProvider()
    return active.summarize(data)


def answer_data_question(
    data: Any,
    question: str,
    history: list[dict[str, str]] | None = None,
    provider: ChatProvider | None = None,
    mask_pii_for_provider: bool = True,
) -> str:
    """Answer a question about `data` locally (or via a custom `ChatProvider`)."""
    if provider is not None:
        safe_data = data
        if mask_pii_for_provider:
            from streamlit_analytics_ui.enterprise.security import mask_pii

            safe_data = mask_pii(data)
        return provider.answer(safe_data, question, history or [])

    if row_count(data) == 0:
        return "The dataset is currently empty (0 rows), so there is nothing to analyze."

    q = question.strip().lower()
    if not q:
        return "Please enter a question about your dataset."

    if any(k in q for k in ("summary", "resumen", "overview", "insight", "describe")):
        return "\n".join(f"- {item}" for item in generate_insights(data))

    if any(k in q for k in ("quality", "calidad", "missing", "null", "nulo", "duplicat", "duplicad")):
        report = evaluate_data_quality(data)
        lines = [
            f"**Data Quality Score:** {report.score:.1f} / 100",
            f"- Missing cells: {report.missing_pct:.2f}%",
            f"- Duplicate rows: {report.duplicate_rows:,}",
        ]
        if report.issues:
            lines.extend(f"- {issue}" for issue in report.issues)
        return "\n".join(lines)

    if any(k in q for k in ("correlat", "correlación", "relacion", "relationship")):
        corr = compute_correlation_matrix(data)
        pairs = top_correlated_pairs(corr, top_n=5)
        if pairs.empty:
            return "Not enough numeric columns to compute correlations."
        lines = ["**Top Correlated Pairs:**"]
        for _, r in pairs.iterrows():
            lines.append(f"- `{r['column_a']}` & `{r['column_b']}`: r = {r['correlation']:.3f}")
        return "\n".join(lines)

    if any(k in q for k in ("anomal", "outlier", "atípic")):
        num_cols = get_columns_by_kind(data, "numeric")
        if not num_cols:
            return "No numeric columns available for anomaly detection."
        target_col = next((c for c in num_cols if c.lower() in q), num_cols[0])
        res = detect_anomalies(data, target_col, method="zscore")
        return f"{res.summary}\n\n_{res.caveat}_"

    # Column-specific aggregation
    num_cols = get_columns_by_kind(data, "numeric")
    cat_cols = get_columns_by_kind(data, "categorical")
    matched_num = next((c for c in num_cols if c.lower() in q), None)
    if matched_num is not None:
        summary = compute_metric_summary(data, matched_num, agg="sum")
        mean_summary = compute_metric_summary(data, matched_num, agg="mean")
        lines = [
            f"**{matched_num}** — Total: `{summary.value:,.2f}` | Mean: `{mean_summary.value:,.2f}`"
        ]
        matched_cat = next((c for c in cat_cols if c.lower() in q), None)
        if matched_cat is not None:
            pdf = to_pandas(data, [matched_cat, matched_num]).dropna()
            top = (
                pdf.groupby(matched_cat, as_index=False)[matched_num]
                .sum()
                .sort_values(matched_num, ascending=False)
                .head(5)
            )
            lines.append(f"\nTop `{matched_cat}` by `{matched_num}`:")
            for _, row in top.iterrows():
                lines.append(f"- {row[matched_cat]}: `{row[matched_num]:,.2f}`")
        return "\n".join(lines)

    cols_preview = ", ".join(f"`{c}`" for c in get_column_names(data)[:8])
    return (
        f"I can answer questions locally about your dataset ({row_count(data):,} rows). "
        f"Available columns include: {cols_preview}.\n\n"
        "Try asking:\n"
        "- *Summarize this dataset*\n"
        "- *Check data quality*\n"
        "- *Show top correlations*\n"
        "- *Detect anomalies*\n"
        "- *Total revenue by country*"
    )


def plan_data_response(
    data: Any,
    question: str,
    history: list[dict[str, Any]] | None = None,
    provider: ChatProvider | None = None,
    mask_pii_for_provider: bool = True,
) -> ChatResponse:
    """Return both a text answer and component-rendering ToolCalls for `ask_ai`."""
    str_history = [
        {"role": str(m.get("role", "user")), "content": str(m.get("content", ""))}
        for m in (history or [])
    ]
    text = answer_data_question(
        data,
        question,
        history=str_history,
        provider=provider,
        mask_pii_for_provider=mask_pii_for_provider,
    )
    if row_count(data) == 0:
        return ChatResponse(text=text, tool_calls=[])

    q = question.strip().lower()
    num_cols = get_columns_by_kind(data, "numeric")
    dt_cols = get_columns_by_kind(data, "datetime")
    matched_num = next((c for c in num_cols if c.lower() in q), num_cols[0] if num_cols else None)

    tools: list[ToolCall] = []
    if any(k in q for k in ("distribut", "hist", "box", "violin", "distribuci")):
        if matched_num:
            tools.append(ToolCall("render_distribution", {"column": matched_num}))
    elif any(k in q for k in ("correlat", "correlación", "relacion", "relationship")):
        tools.append(ToolCall("render_correlation"))
    elif any(k in q for k in ("anomal", "outlier", "atípic")):
        if matched_num:
            tools.append(ToolCall("render_anomalies", {"column": matched_num}))
    elif any(k in q for k in ("trend", "time", "tendencia", "tiempo", "serie")):
        if dt_cols and matched_num:
            tools.append(ToolCall("render_time_series", {"value_column": matched_num}))
    elif any(k in q for k in ("quality", "calidad", "missing", "null", "nulo", "duplicat", "duplicad")):
        tools.append(ToolCall("render_data_quality"))
    elif any(k in q for k in ("profile", "perfil", "summary", "resumen", "overview")):
        tools.append(ToolCall("render_data_profile"))
    elif any(k in q for k in ("table", "tabla", "rows", "filas", "datos")):
        tools.append(ToolCall("render_data_table"))
    elif any(k in q for k in ("kpi", "metric", "métrica", "total", "revenue", "profit")) and num_cols:
        tools.append(ToolCall("render_kpi_grid", {"metrics": num_cols[:4]}))

    return ChatResponse(text=text, tool_calls=tools)
