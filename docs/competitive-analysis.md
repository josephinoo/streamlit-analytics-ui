# Competitive Analysis — `streamlit-analytics-ui`

## Landscape Overview

The Streamlit ecosystem has rich general-purpose UI kits and standalone visualization or profiling tools, but lacks a cohesive, composable, Pandas/Polars-native **analytical component library** designed specifically for BI dashboards and exploratory data science.

| Project | Category | Strengths | Gaps / Limitations | License | Maintenance |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Streamlit Extras** | Utility widgets | Wide variety of small helpers (`metric_cards`, `dataframe_explorer`). | Collection of unrelated snippets; inconsistent APIs; no Polars support; limited statistical depth. | Apache-2.0 | Active |
| **Streamlit Antd Components** | General UI kit | Polished Ant Design widgets (menus, tabs, trees, segmented controls). | UI-only; zero analytical logic, profiling, or DataFrame awareness. | MIT | Moderate |
| **Streamlit Elements** | Dashboard grid / MUI | Drag-and-drop Nivo/MUI/Monaco components. | Heavy React bundle; complex setup; no built-in analytics or Polars support. | MIT | Low / Stale |
| **Streamlit AgGrid** | Data table | Enterprise-grade grid (sorting, grouping, pivot, virtual scroll). | Table-only; large JS payload; AG Grid Enterprise features require commercial license. | MIT (wrapper) / Commercial (Enterprise) | Active |
| **PyGWalker** | Visual BI explorer | Tableau-like drag-and-drop UI inside Streamlit. | Monolithic iframe; not composable as individual KPI/filter/stat primitives; heavy serialization. | Apache-2.0 | Active |
| **Plotly** | Charting library | Interactive, themeable, rich statistical chart types. | Low-level charting only; requires boilerplate for KPIs, filtering, profiling, or stats. | MIT | Active |
| **Apache ECharts (`streamlit-echarts`)** | Charting library | Fast canvas/SVG rendering, smooth animations. | JSON-config heavy; no DataFrame schema awareness or analytical primitives. | MIT / Apache-2.0 | Moderate |
| **Perspective** | Streaming pivot grid | WebAssembly-powered high-speed grids for large datasets. | Focused on pivot/streaming tables; not a full BI/DS component toolkit. | Apache-2.0 | Active |
| **YData Profiling** | Automated EDA | Comprehensive HTML profiling reports. | Generates a static/monolithic HTML report; slow on large data; not interactive Streamlit primitives. | MIT | Active |
| **Great Expectations** | Data quality | Industry-standard expectation suites and validation. | Heavy setup (Data Contexts, YAML); not a lightweight interactive Streamlit UI. | Apache-2.0 | Active |
| **Evidently AI** | ML & data drift | Strong drift, classification, and regression monitoring reports. | Focused on ML monitoring HTML reports; not composable Streamlit widgets. | Apache-2.0 | Active |

## Unique Value Proposition

`streamlit-analytics-ui` fills the gap between low-level charting libraries (Plotly) and monolithic tools (PyGWalker, YData Profiling):

1. **Coherent Analytical Ecosystem**: KPI grids, schema-aware smart filters, data profiling, statistical testing, anomaly detection, ML diagnostics, and interactive tables share one design system and one DataFrame contract.
2. **Dual Pandas + Polars Native**: Accepts either Pandas or Polars DataFrames without forcing the user to convert manually, returning filtered DataFrames in the caller's original type.
3. **Strict Separation of Analytics & UI**: Pure Python analytical functions (`streamlit_analytics_ui.analytics`) are decoupled from Streamlit rendering (`streamlit_analytics_ui.components`), making them fast, unit-testable without a browser, and reusable in scripts/APIs.
4. **Performance-First**: Deterministic sampling for heavy visualizations, vectorized computations, and clear documentation of server-side vs. browser rendering limits.
5. **Zero-Key Core**: All core analytics, anomaly detection, and local rule-based insights run locally with no external API calls or keys required.
