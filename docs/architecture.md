# Architecture Proposal — `streamlit-analytics-ui`

## Layered Architecture

```text
+---------------------------------------------------------------+
|                Streamlit Components (UI Layer)                |
|  metric_grid, smart_filter, data_profile, correlation_explorer|
|  distribution_explorer, anomaly_explorer, data_table, etc.    |
+---------------------------------------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                 Themes & Design System                        |
|  CSS tokens (light/dark), Plotly template, empty/error states |
+---------------------------------------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                 Pure Analytics Engine                         |
|  metrics, profiling, statistics, quality, anomalies, ml, ai   |
|  (Zero Streamlit imports — 100% unit-testable)                |
+---------------------------------------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                 DataFrame Adapter Layer                       |
|  Pandas & Polars detection, schema classification, sampling   |
+---------------------------------------------------------------+
```

## Key Design Decisions

### 1. Native-First Streamlit + Plotly
Instead of maintaining a heavy custom React/TypeScript build for every widget, `streamlit-analytics-ui` uses native Streamlit primitives (`st.columns`, `st.metric`, `st.dataframe`, `st.data_editor`, `st.tabs`, `st.expander`) paired with Plotly for interactive analytical charts and a minimal CSS design system. This keeps installation fast, avoids frontend build fragility, and guarantees compatibility with Streamlit's light/dark themes.

### 2. Pandas & Polars Interoperability
`adapters/dataframe.py` inspects incoming objects by module/class name (`polars.DataFrame` vs `pandas.DataFrame`) so `polars` remains an optional dependency.
- Schema classification maps columns into `numeric`, `categorical`, `datetime`, and `boolean`.
- `smart_filter` applies predicates using native Pandas or Polars expressions and returns the same DataFrame type the caller passed in.
- Analytical functions convert only the required columns or sampled subsets when calling SciPy/NumPy/Scikit-learn.

### 3. Performance & Browser Rendering Limits
- **Server-side**: Vectorized NumPy/Pandas/Polars operations handle 100K–1M+ rows in milliseconds to low seconds.
- **Browser-side**: Sending >50K raw points to Plotly/browser DOM degrades responsiveness. Visualization components automatically apply deterministic sampling (default `max_points=10_000`) and display a clear caption when sampling is active.

### 4. Optional Extensions
- `scikit-learn`: Enables Isolation Forest and Local Outlier Factor in `anomaly_explorer`, and RandomForest/ROC/PR curves in ML components. Graceful fallback to Z-score/IQR and correlation-based importance when not installed.
- `ai.py`: Provides a local, deterministic `RuleBasedInsightProvider` by default and an `InsightProvider` protocol for optional external LLM integrations. No user data leaves the machine unless the developer explicitly plugs in an external provider.
