# AGENTS.md — `streamlit-analytics-ui`

Guide for AI coding agents and developers building analytics systems with `streamlit-analytics-ui`.

## 1. Import Convention

Always import the library as `sau`:

```python
import streamlit as st
import streamlit_analytics_ui as sau
```

## 2. Architecture Boundaries

```text
adapters/   -> Pandas & Polars detection, schema classification, deterministic sampling
analytics/  -> Pure Python/NumPy/SciPy/Scikit-learn logic (ZERO streamlit imports)
themes/     -> Dual light/dark ThemeSpec presets (nimbus, ivory, cairn_lab, cairn) + Plotly theme
components/ -> Native Streamlit + Plotly UI components consuming analytics/ and themes/
```

**Rules for extending the library:**
- Never import `streamlit` inside `analytics/` or `adapters/`.
- Every analytical function and UI component must accept both `polars.DataFrame` (primary/default for lower memory & CPU usage) and `pandas.DataFrame`.
- `smart_filter()` must return the same DataFrame type the caller passed in.
- Keep `polars`, `scikit-learn`, and `pandera` optional (lazy imports with clear `ImportError` messages).

## 3. Building Intelligent Dashboards

When composing large multi-page or tabbed BI applications:
- **Caching**: Wrap data loading and heavy aggregations with `@st.cache_data`.
- **Partial Reruns**: Use `@st.fragment` for independent chart/filter cards so interacting with one card does not rerun the entire page.
- **Compact Toolbars**: Place secondary filters inside `st.popover("Filters")` or `sau.smart_filter(...)`.
- **Drill-downs**: Use `@st.dialog("Details", width="large")` for row/metric inspection without leaving the main dashboard.
- **Native Sparklines**: `sau.kpi_card` and `sau.metric_grid` use native `st.metric(..., border=True, chart_data=..., chart_type="area")`.
- **Sampling**: Visualization components (`distribution_explorer`, `anomaly_explorer`) automatically sample >10,000 rows for responsive browser rendering.

## 4. Theme Presets & Custom Brands

Built-in presets: `nimbus` (default), `ivory`, `cairn_lab`, `cairn`.

```python
brand = sau.create_theme("acme", base="nimbus", primary_light="#0F62FE", button_radius="full")
sau.export_theme_toml(".streamlit/config.toml", theme=brand)

with sau.analytics_dashboard("Acme BI", theme=brand):
    ...
```

## 5. Verification Commands

```bash
.venv/bin/pytest -q
.venv/bin/ruff check src tests examples benchmarks
.venv/bin/mypy src
```
