# streamlit-analytics-ui

[![PyPI version](https://img.shields.io/pypi/v/streamlit-analytics-ui)](https://pypi.org/project/streamlit-analytics-ui/)
[![Python versions](https://img.shields.io/pypi/pyversions/streamlit-analytics-ui)](https://pypi.org/project/streamlit-analytics-ui/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/josephinoo/streamlit-analytics-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/josephinoo/streamlit-analytics-ui/actions/workflows/ci.yml)
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sau-docs.streamlit.app/)

Polars-first & Pandas-native **Data Analytics & BI component library** for Streamlit — with native sparklines, smart filters, statistical explorers, executive charts, and dual light/dark themes.

![Dashboard built with streamlit-analytics-ui: KPI cards with sparklines, smart filters and data profile](https://raw.githubusercontent.com/josephinoo/streamlit-analytics-ui/master/docs/dashboard.png)

## Installation

```bash
pip install streamlit-analytics-ui
```

With optional extras (`polars`, `ml`, `quality`):

```bash
pip install "streamlit-analytics-ui[polars,ml,quality]"
```

## Quickstart

```python
import streamlit as st
import streamlit_analytics_ui as sau

st.set_page_config(page_title="Analytics Dashboard", layout="wide")

df = sau.load_sample_data()

with sau.analytics_dashboard("Analytics Dashboard"):
    sau.metric_grid(
        data=df,
        metrics=["revenue", "orders", "customers"],
        comparison="previous_period",
    )

    filtered_df = sau.smart_filter(data=df, columns=["country", "category", "date"])
    sau.data_profile(filtered_df)
    sau.correlation_explorer(filtered_df)
    sau.distribution_explorer(filtered_df, column="revenue")
```

## What's Included

- **KPI & Metrics**: `metric_grid`, `kpi_card` (native `st.metric` sparklines, period-over-period deltas, targets)
- **Filtering & Tables**: `smart_filter` (preserves Polars/Pandas DataFrame type), `data_table`, `pivot_explorer`
- **Profiling & Data Quality**: `data_profile`, `data_quality_report` (composite 0–100 score, missingness, duplicates, KS drift)
- **Statistics & Visualization**: `correlation_explorer`, `distribution_explorer`, `time_series_explorer` (automatic deterministic sampling >10k rows)
- **Executive BI**: `waterfall_explorer`, `funnel_explorer`, `cohort_heatmap`, `pareto_explorer`, `geo_explorer`, `gauge_explorer`, `combo_explorer`, `ribbon_explorer`, `gantt_explorer`, `decomposition_tree`, `scorecard_explorer`, `alert_banner`
- **Diagrams**: `diagram` (interactive node diagrams with metrics and widgets inside nodes)
- **Anomalies & ML**: `anomaly_explorer` (Z-score, IQR, Isolation Forest, LOF), `feature_importance_explorer`, `classification_report_view`
- **AI & Enterprise**: `ask_ai`, `generate_insights`, plus headless governance helpers in `enterprise/` (access policies, PII masking, audit, export, i18n, SQL pushdown)

## Theming

Includes 4 dual light/dark presets (`nimbus`, `ivory`, `cairn_lab`, `cairn`) and a `create_theme` builder:

```python
brand = sau.create_theme("acme", base="nimbus", primary_light="#0F62FE", button_radius="full")
sau.export_theme_toml(".streamlit/config.toml", theme=brand)

with sau.analytics_dashboard("Acme BI", theme=brand):
    ...
```

## Documentation

- [Live docs app](https://sau-docs.streamlit.app/) (local: `streamlit run docs_app.py`)
- [Component Reference](docs/components/README.md) & [Component Catalog](docs/component-catalog.md)
- [Theming Guide](docs/theming.md)
- [Architecture](docs/architecture.md)
- [Demo App](examples/demo_app.py)

## Development

```bash
uv venv && uv pip install -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/ruff check src tests examples benchmarks
.venv/bin/mypy src
```
