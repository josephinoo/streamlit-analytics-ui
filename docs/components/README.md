# Components

One page per UI component. Analytics functions and themes are listed in the [catalog](../component-catalog.md).

## Layout

- [`analytics_dashboard`](analytics_dashboard.md): Context manager that applies the theme and an optional page title.

## Metrics

- [`kpi_card`](kpi_card.md): One `st.metric` card with sparkline, delta and target progress.
- [`metric_grid`](metric_grid.md): Responsive grid of `kpi_card`s.

## Filtering

- [`smart_filter`](smart_filter.md): Builds filters from the column types and returns the filtered DataFrame (same type as the input).

## Tables

- [`data_table`](data_table.md): Table with search, column picker, pagination and export.

## Profiling and quality

- [`data_profile`](data_profile.md): Dataset overview (rows, columns, memory, missing, duplicates) plus per-column statistics.
- [`data_quality_report`](data_quality_report.md): Quality score from 0 to 100 with the detected issues.
- [`drift_explorer`](drift_explorer.md): Two-sample Kolmogorov-Smirnov drift test per numeric column.

## Statistics

- [`correlation_explorer`](correlation_explorer.md): Pearson/Spearman heatmap, top correlated pairs and a normality check.
- [`hypothesis_tester`](hypothesis_tester.md): Compares two groups with Welch's t-test or Mann-Whitney U.

## Visualization

- [`diagram`](diagram.md): Interactive node-link diagram whose nodes can hold metrics and widgets.
- [`distribution_explorer`](distribution_explorer.md): Histogram, box or violin plot of one numeric column.
- [`time_series_explorer`](time_series_explorer.md): Sum per date with a rolling average.
- [`scatter_explorer`](scatter_explorer.md): Scatter plot with axis and color selectors. Returns the Plotly selection event.
- [`categorical_explorer`](categorical_explorer.md): Bar, treemap or sunburst of a metric summed by category (top 25).

## Anomalies and ML

- [`anomaly_explorer`](anomaly_explorer.md): Highlights outliers with Z-score, IQR, Isolation Forest or LOF.
- [`feature_importance_explorer`](feature_importance_explorer.md): Ranks numeric features against a numeric target.
- [`classification_report_view`](classification_report_view.md): Accuracy, macro precision/recall/F1 and confusion matrix.
- [`roc_pr_explorer`](roc_pr_explorer.md): ROC and Precision-Recall curves with AUC.
- [`regression_residuals_view`](regression_residuals_view.md): MAE, RMSE, R² and residual scatter plot.

## Executive

- [`waterfall_explorer`](waterfall_explorer.md): Waterfall (variance bridge) chart.
- [`funnel_explorer`](funnel_explorer.md): Conversion funnel.
- [`cohort_heatmap`](cohort_heatmap.md): Cohort by period heatmap.
- [`pareto_explorer`](pareto_explorer.md): Sorted bars plus cumulative percentage with an 80% line (top 20 categories).
- [`geo_explorer`](geo_explorer.md): Country-level choropleth.
- [`pivot_explorer`](pivot_explorer.md): Pivot table with totals and CSV export.
- [`alert_banner`](alert_banner.md): OK / warning / critical banners from threshold rules.
- [`gauge_explorer`](gauge_explorer.md): Radial goal gauge with target delta and threshold bands.
- [`combo_explorer`](combo_explorer.md): Combined bar and line chart with optional dual Y-axis.
- [`ribbon_explorer`](ribbon_explorer.md): Category rank flow and share transitions across periods.
- [`gantt_explorer`](gantt_explorer.md): Project or milestone timeline chart.
- [`decomposition_tree`](decomposition_tree.md): Interactive multi-level metric breakdown (Tree or Sankey).
- [`scorecard_explorer`](scorecard_explorer.md): Goals scorecard with attainment progress bars and sparklines.

## AI

- [`ask_ai`](ask_ai.md): Chat over the data that can render other components.
