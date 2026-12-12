# Component Catalog — `streamlit-analytics-ui`

Complete reference of all public UI components, analytics functions, and theme APIs.
Standard import: `import streamlit_analytics_ui as sau`

---

## 1. Layout & Theming

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.analytics_dashboard(title, theme)` | Context manager applying CSS tokens and active `ThemeSpec`. | `title: str \| None`, `theme: str \| ThemeSpec \| None` |
| `sau.list_themes()` | List built-in presets (`nimbus`, `ivory`, `cairn_lab`, `cairn`). | — |
| `sau.get_theme(name)` | Retrieve a `ThemeSpec` preset. | `name: str` |
| `sau.create_theme(name, base=...)` | Derive a custom brand `ThemeSpec` from any preset. | `primary_light`, `primary_dark`, `font`, `button_radius`, etc. |
| `sau.export_theme_toml(path, theme)` | Write a dual light/dark `.streamlit/config.toml`. | `output_path`, `theme` |

---

## 2. KPI & Metrics

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.kpi_card(data, column, ...)` | Single native `st.metric` card with delta, area sparkline, and target progress. | `agg="sum"`, `comparison="previous_period"`, `target`, `show_sparkline=True` |
| `sau.metric_grid(data, metrics, ...)` | Responsive multi-column grid of `kpi_card`s. | `metrics: list[str]`, `targets: dict[str, float]`, `columns_per_row=4` |

---

## 3. Smart Filtering

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.smart_filter(data, columns, ...)` | Schema-aware categorical, numeric range, and date range filters with Reset button. Returns Pandas or Polars matching input. | `columns: list[str] \| None`, `key_prefix="sau_filter"` |

---

## 4. Profiling & Data Quality

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.data_profile(data, title)` | Dataset overview (rows, cols, memory, missing %, duplicates) + per-column stats table. | `title="Data Profile"` |
| `sau.data_quality_report(data, title)` | Composite 0–100 quality score, progress bar, and actionable warnings. | `title="Data Quality Report"` |

---

## 5. Statistics & Visualizations

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.correlation_explorer(data, ...)` | Pearson/Spearman segmented selector, Plotly heatmap, top pairs, and normality test. | `columns: list[str] \| None`, `key_prefix="sau_corr"` |
| `sau.distribution_explorer(data, ...)` | Histogram, Box, or Violin plot with automatic 10K-row sampling. | `column: str \| None`, `max_points=10_000` |
| `sau.time_series_explorer(data, ...)` | Aggregated time-series line chart with rolling average overlay. | `date_column`, `value_column`, `rolling_window=7` |

---

## 6. Anomaly Detection & ML

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.anomaly_explorer(data, ...)` | Z-score, IQR, Isolation Forest, or LOF detector with highlighted scatter plot. | `column: str \| None`, `max_points=10_000` |
| `sau.feature_importance_explorer(data, ...)` | RandomForest (or abs-correlation fallback) feature importance bar chart. | `target: str \| None` |
| `sau.classification_report_view(y_true, y_pred)` | Accuracy, macro Precision/Recall/F1, and confusion matrix heatmap. | `y_true`, `y_pred` |

---

## 7. Tables & Local AI Insights

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.data_table(data, ...)` | Searchable, paginated table with column visibility and CSV export. | `page_size=25`, `key_prefix="sau_table"` |
| `sau.ask_ai(data, ...)` | Interactive conversational data chat that renders live `sau` components via tool-calling (`extra_tools` supported). | `suggestions`, `provider: ChatProvider \| None`, `extra_tools` |
| `sau.plan_data_response(data, question)` | Pure planner returning `ChatResponse(text, tool_calls)` using `CHAT_TOOL_SCHEMAS`. | `question: str`, `provider` |
| `sau.generate_insights(data, provider=None)` | Local rule-based dataset summary (no API key required; pluggable `InsightProvider`). | `provider: InsightProvider \| None` |
