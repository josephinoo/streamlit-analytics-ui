# Changelog

All notable changes to this project will be documented in this file.

## [0.2.1] - 2026-12-15

### Changed
- README: dashboard screenshot, live demo links, corrected component names.
- Project URLs added to the PyPI metadata.

## [0.2.0] - 2026-12-13

### Added
- Pure BI analytics layer (`analytics/bi.py`) for ribbon rank transitions, multi-level decomposition trees, and goal scorecard evaluation.
- Six new executive BI components: `gauge_explorer`, `combo_explorer`, `ribbon_explorer`, `gantt_explorer`, `decomposition_tree` (Tree via `sau.diagram` & Sankey), and `scorecard_explorer`.
- Conditional background tint (`color_columns`) and inline area sparklines (`sparkline_columns`) in `data_table`.

### Changed
- Expanded `categorical_explorer` with `Donut`, `Pie`, `group_by` (`grouped` / `stacked` / `percent`), horizontal bars, multi-level `Treemap`/`Sunburst`, and `facet`.
- Expanded `scatter_explorer` with bubble `size`, categorical `dot` plot mode, and `facet`.
- Expanded `time_series_explorer` with `Area` style, `group_by` multi-series/stacked area, and `facet`.
- Expanded `geo_explorer` with coordinate-based bubble maps (`lat_col`, `lon_col`, `size_col`).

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
