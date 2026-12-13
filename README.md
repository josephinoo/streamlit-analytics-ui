# streamlit-analytics-ui

A production-grade, composable **Data Analytics & BI component library** for Streamlit with native **Pandas** and **Polars** support.

## Features

- **KPI & Metrics**: `metric_grid`, `kpi_card` with period-over-period deltas, target vs. actual, and sparklines.
- **Smart Filtering**: `smart_filter` with automatic schema detection (categorical, numeric range, date range), reset button, and return in the caller's original DataFrame type (Pandas or Polars).
- **Data Profiling**: `data_profile` for dataset overview, memory usage, missingness, duplicates, cardinality, and outlier counts.
- **Statistical Analysis**: `correlation_explorer` with Pearson/Spearman heatmaps, top pairs, normality tests, and two-group hypothesis testing.
- **Visualizations**: `distribution_explorer` (histogram, box, violin) and `time_series_explorer` (trend + rolling average) with automatic deterministic sampling for large datasets.
- **Data Quality**: `data_quality_report` with composite quality score (0–100), missingness, duplicates, and KS distribution drift.
- **Anomaly Detection**: `anomaly_explorer` with Z-score, IQR, and optional scikit-learn Isolation Forest & Local Outlier Factor.
- **ML Diagnostics**: `feature_importance_explorer` and `classification_report_view` (confusion matrix, precision/recall/F1, ROC/PR).
- **Advanced Data Table**: `data_table` with search, column visibility, pagination, summary bar, and CSV export.

## Installation

```bash
pip install streamlit-analytics-ui
```

Optional extras:

```bash
pip install "streamlit-analytics-ui[polars,ml,quality]"
```

## Quickstart

Create a virtual environment and install in editable mode:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Or with `uv`:

```bash
uv venv
uv pip install -e ".[dev]"
```

```python
import streamlit as st
import streamlit_analytics_ui as sau

st.set_page_config(page_title="Analytics Dashboard", layout="wide")

df = sau.load_sample_data()

with sau.analytics_dashboard():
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

## Documentation

- [Component reference](docs/components/README.md)
- Live docs app: `streamlit run docs_app.py`
- [Competitive Analysis](docs/competitive-analysis.md)
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Demo App](examples/demo_app.py)
