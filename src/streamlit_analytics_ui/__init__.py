"""Public API for streamlit-analytics-ui."""

from streamlit_analytics_ui.analytics.ai import (
    CHAT_TOOL_SCHEMAS,
    ChatProvider,
    ChatResponse,
    InsightProvider,
    RuleBasedInsightProvider,
    ToolCall,
    answer_data_question,
    generate_insights,
    plan_data_response,
)
from streamlit_analytics_ui.components.ai.chat import ask_ai
from streamlit_analytics_ui.components.anomalies.explorer import anomaly_explorer
from streamlit_analytics_ui.components.diagrams.flow import DiagramResult, diagram
from streamlit_analytics_ui.components.executive.bi_visuals import (
    combo_explorer,
    decomposition_tree,
    gantt_explorer,
    gauge_explorer,
    ribbon_explorer,
)
from streamlit_analytics_ui.components.executive.charts import (
    cohort_heatmap,
    funnel_explorer,
    geo_explorer,
    pareto_explorer,
    waterfall_explorer,
)
from streamlit_analytics_ui.components.executive.operations import (
    alert_banner,
    pivot_explorer,
    scorecard_explorer,
)
from streamlit_analytics_ui.components.filters.smart_filter import smart_filter
from streamlit_analytics_ui.components.layout import analytics_dashboard
from streamlit_analytics_ui.components.metrics.kpi import kpi_card, metric_grid
from streamlit_analytics_ui.components.ml.explorer import (
    classification_report_view,
    feature_importance_explorer,
    regression_residuals_view,
    roc_pr_explorer,
)
from streamlit_analytics_ui.components.profiling.profile import data_profile
from streamlit_analytics_ui.components.quality.report import (
    data_quality_report,
    drift_explorer,
)
from streamlit_analytics_ui.components.statistics.correlation import correlation_explorer
from streamlit_analytics_ui.components.statistics.hypothesis import hypothesis_tester
from streamlit_analytics_ui.components.tables.data_table import data_table
from streamlit_analytics_ui.components.visualization.advanced import (
    categorical_explorer,
    scatter_explorer,
)
from streamlit_analytics_ui.components.visualization.distribution import (
    distribution_explorer,
    time_series_explorer,
)
from streamlit_analytics_ui.datasets.sample import load_sample_data
from streamlit_analytics_ui.enterprise.audit import (
    AuditEvent,
    AuditLogger,
    InMemoryAuditLogger,
    JsonLineAuditLogger,
)
from streamlit_analytics_ui.enterprise.export import export_dataframe
from streamlit_analytics_ui.enterprise.i18n import format_number, t
from streamlit_analytics_ui.enterprise.pushdown import collect_lazy, query_sql
from streamlit_analytics_ui.enterprise.security import (
    AccessPolicy,
    apply_access_policy,
    detect_pii_columns,
    mask_pii,
)
from streamlit_analytics_ui.exceptions import (
    AnalyticsUIError,
    EmptyDataError,
    InvalidColumnError,
    UnsupportedDataFrameError,
)
from streamlit_analytics_ui.themes.design_system import export_theme_toml
from streamlit_analytics_ui.themes.presets import (
    ColorTokens,
    ThemeSpec,
    create_theme,
    get_theme,
    list_themes,
    render_theme_toml,
)

__version__ = "0.2.1"

__all__ = [
    "__version__",
    "AnalyticsUIError",
    "EmptyDataError",
    "InvalidColumnError",
    "UnsupportedDataFrameError",
    "CHAT_TOOL_SCHEMAS",
    "ChatProvider",
    "ChatResponse",
    "InsightProvider",
    "RuleBasedInsightProvider",
    "ToolCall",
    "answer_data_question",
    "ask_ai",
    "generate_insights",
    "plan_data_response",
    "load_sample_data",
    "analytics_dashboard",
    "kpi_card",
    "metric_grid",
    "smart_filter",
    "data_profile",
    "correlation_explorer",
    "hypothesis_tester",
    "distribution_explorer",
    "time_series_explorer",
    "scatter_explorer",
    "categorical_explorer",
    "data_quality_report",
    "drift_explorer",
    "anomaly_explorer",
    "feature_importance_explorer",
    "classification_report_view",
    "roc_pr_explorer",
    "regression_residuals_view",
    "data_table",
    "diagram",
    "DiagramResult",
    "waterfall_explorer",
    "funnel_explorer",
    "cohort_heatmap",
    "pareto_explorer",
    "geo_explorer",
    "pivot_explorer",
    "alert_banner",
    "gauge_explorer",
    "combo_explorer",
    "ribbon_explorer",
    "gantt_explorer",
    "decomposition_tree",
    "scorecard_explorer",
    "ColorTokens",
    "ThemeSpec",
    "list_themes",
    "get_theme",
    "create_theme",
    "render_theme_toml",
    "export_theme_toml",
    "AccessPolicy",
    "AuditEvent",
    "AuditLogger",
    "InMemoryAuditLogger",
    "JsonLineAuditLogger",
    "apply_access_policy",
    "collect_lazy",
    "detect_pii_columns",
    "export_dataframe",
    "format_number",
    "mask_pii",
    "query_sql",
    "t",
]
