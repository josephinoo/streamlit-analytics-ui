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
| `sau.smart_filter(data, columns, ...)` | Schema-aware categorical, numeric range, and date range filters with cascading clamping, `presets`, optional `sync_url`, and Reset button. Returns Pandas or Polars matching input. | `columns`, `presets`, `sync_url=False`, `key_prefix="sau_filter"` |

---

## 4. Profiling & Data Quality

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.data_profile(data, title)` | Dataset overview (rows, cols, memory, missing %, duplicates) + per-column stats table. | `title="Data Profile"` |
| `sau.data_quality_report(data, title)` | Composite 0–100 quality score, progress bar, and actionable warnings. | `title="Data Quality Report"` |
| `sau.drift_explorer(ref, cur, ...)` | 2-sample KS distribution drift bar chart and table. | `columns: list[str] \| None` |

---

## 5. Statistics & Visualizations

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.correlation_explorer(data, ...)` | Pearson/Spearman segmented selector, Plotly heatmap, top pairs, and normality test. | `columns: list[str] \| None`, `key_prefix="sau_corr"` |
| `sau.hypothesis_tester(data, ...)` | Two-group Welch's t-test / Mann-Whitney U comparison with 95% CI and box plot. | `value_col`, `group_col` |
| `sau.distribution_explorer(data, ...)` | Histogram, Box, or Violin plot with automatic 10K-row sampling. | `column: str \| None`, `max_points=10_000` |
| `sau.time_series_explorer(data, ...)` | Aggregated time-series line chart with rolling average and optional residual decomposition. | `date_column`, `value_column`, `show_decomposition=False` |
| `sau.diagram(data, ...)` | Interactive node-link diagram from an edge DataFrame. Nodes can hold metrics and widgets; returns a `DiagramResult`. | `source`, `target`, `label`, `direction` |
| `sau.scatter_explorer(data, ...)` | Interactive scatter plot with automatic sampling and point selection. | `x`, `y`, `color`, `max_points=10_000` |
| `sau.categorical_explorer(data, ...)` | Bar, Treemap, or Sunburst breakdown for categorical + numeric columns. | `category`, `value` |

---

## 6. Anomaly Detection & ML

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.anomaly_explorer(data, ...)` | Z-score, IQR, Isolation Forest, or LOF detector with highlighted scatter plot. | `column: str \| None`, `max_points=10_000` |
| `sau.feature_importance_explorer(data, ...)` | RandomForest (or abs-correlation fallback) feature importance bar chart. | `target: str \| None` |
| `sau.classification_report_view(y_true, y_pred)` | Accuracy, macro Precision/Recall/F1, and confusion matrix heatmap. | `y_true`, `y_pred` |
| `sau.roc_pr_explorer(y_true, y_score)` | Side-by-side ROC and Precision-Recall curves with AUC scores. | `y_true`, `y_score` |
| `sau.regression_residuals_view(y_true, y_pred)` | MAE, RMSE, R², and predicted-vs-residual scatter plot. | `y_true`, `y_pred` |

---

## 7. Tables & Local AI Insights

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.data_table(data, ...)` | Searchable, paginated table with column visibility and CSV export. | `page_size=25`, `key_prefix="sau_table"` |
| `sau.ask_ai(data, ...)` | Interactive conversational data chat that renders live `sau` components via tool-calling (`extra_tools` supported). | `suggestions`, `provider: ChatProvider \| None`, `extra_tools` |
| `sau.plan_data_response(data, question)` | Pure planner returning `ChatResponse(text, tool_calls)` using `CHAT_TOOL_SCHEMAS`. | `question: str`, `provider` |
| `sau.generate_insights(data, provider=None)` | Local rule-based dataset summary (no API key required; pluggable `InsightProvider`). | `provider: InsightProvider \| None` |

---

## 8. Executive BI & Banking Components

| Symbol | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `sau.waterfall_explorer(labels, values, ...)` | Financial/KPI variance bridge waterfall chart. | `measures` |
| `sau.funnel_explorer(stages, values, ...)` | Conversion & onboarding funnel chart. | `title` |
| `sau.cohort_heatmap(data, cohort_col, period_col, value_col)` | Cohort × period retention/metric heatmap. | `agg="mean"` |
| `sau.pareto_explorer(data, category, value)` | 80/20 sorted bars + cumulative % curve. | `category`, `value` |
| `sau.geo_explorer(data, location_col, value_col)` | Country-level choropleth map. | `location_col`, `value_col` |
| `sau.pivot_explorer(data, rows, columns, values)` | Interactive pivot table with totals and CSV export. | `agg="sum"` |
| `sau.alert_banner(rules, title)` | Threshold SLA/risk status banners (OK / Warning / Critical). | `rules: list[dict]` |
| `sau.gauge_explorer(data, column, ...)` | Radial goal gauge with target delta and warn/critical threshold bands. | `target`, `warn_threshold`, `critical_threshold` |
| `sau.combo_explorer(data, x, bar_y, line_y)` | Combined bar + line chart with optional dual Y-axis and `group_by`. | `secondary_y=True`, `group_by` |
| `sau.ribbon_explorer(data, period, category, value)` | Rank bump flow or stacked share transitions across periods. | `top_n=8` |
| `sau.gantt_explorer(data, task, start, end)` | Timeline chart for tasks, milestones, and durations. | `color`, `progress` |
| `sau.decomposition_tree(data, metric, dimensions)` | Interactive multi-level metric breakdown (`Tree` via `diagram` or `Sankey`). | `agg="sum"`, `top_n=4`, `view` |
| `sau.scorecard_explorer(data, goals, ...)` | Goals scorecard table with status counts, progress bars, and trend sparklines. | `goals`, `at_risk_pct=85.0` |
