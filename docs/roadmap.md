# Implementation Roadmap

## Phase 1 — Research & Architecture (Completed)
- Competitive analysis across 11 ecosystem tools.
- Layered architecture (`adapters` -> `analytics` -> `themes` -> `components`).
- Public API conventions and non-negotiable rules.

## Phase 2 — Foundation & Environment
- `pyproject.toml` with `hatchling`, Python 3.11+, optional extras (`polars`, `ml`, `quality`, `dev`).
- MIT `LICENSE`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, GitHub Actions CI.
- Unified `DataFrameAdapter` (Pandas + Polars), custom exceptions, design system tokens, sample dataset generator.

## Phase 3 — Pure Analytics Engine
- `metrics.py`: KPI aggregation, period-over-period deltas, target vs actual, sparklines.
- `profiling.py`: Dataset overview and per-column profiling.
- `statistics.py`: Descriptive stats, Pearson/Spearman correlation, normality tests, hypothesis tests + CIs.
- `quality.py`: Missingness, duplicates, schema checks, distribution drift (KS), composite quality score.
- `anomalies.py`: Z-score, IQR, Isolation Forest, Local Outlier Factor with explainable summaries.
- `ml.py`: Feature importance, class imbalance, confusion matrix, ROC/PR, regression residuals.
- `ai.py`: Local rule-based insight generator + pluggable `InsightProvider` protocol.

## Phase 4 — Streamlit UI Components
- `analytics_dashboard`, `kpi_card`, `metric_grid`, `smart_filter`, `data_profile`, `correlation_explorer`, `distribution_explorer`, `time_series_explorer`, `data_quality_report`, `anomaly_explorer`, `feature_importance_explorer`, `classification_report_view`, `data_table`.

## Phase 5 — Testing, Benchmarks & Documentation
- Unit tests for adapters and all analytics modules.
- Streamlit `AppTest` integration tests for UI components and reruns.
- Benchmarks at 10K, 100K, and 1M rows.
- Runnable `examples/demo_app.py`.
