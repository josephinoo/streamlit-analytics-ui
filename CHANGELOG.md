# Changelog

All notable changes to this project will be documented in this file.

## [0.1.1] - 2026-12-13

### Added
- `sau.diagram` component supporting metrics and interactive widgets inside diagram nodes.
- Live documentation app and component documentation.

### Changed
- Rewrote architecture guide to match the current codebase.

### Fixed
- Passed unique `key` arguments to `st.plotly_chart` across chart components.
- Replaced deprecated `width` arguments in UI components.

## [0.1.0] - 2026-12-12

### Added
- Initial release of `streamlit-analytics-ui`.
- Unified `DataFrameAdapter` supporting Pandas and Polars DataFrames.
- Pure analytics engine (`metrics`, `profiling`, `statistics`, `quality`, `anomalies`, `ml`, `ai`).
- Composable Streamlit UI components (`metric_grid`, `kpi_card`, `smart_filter`, `data_profile`, `correlation_explorer`, `distribution_explorer`, `time_series_explorer`, `data_quality_report`, `anomaly_explorer`, `feature_importance_explorer`, `classification_report_view`, `data_table`).
- Unified light/dark-compatible design system and Plotly theme.
- Demo application, unit/integration test suite, and 10K/100K/1M row benchmarks.
