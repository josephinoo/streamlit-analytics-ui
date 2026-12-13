# `sau.cohort_heatmap`

Cohort by period heatmap.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.cohort_heatmap(df, cohort_col="country", period_col="category", value_col="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `cohort_col` | `str` | required | Rows. |
| `period_col` | `str` | required | Columns. |
| `value_col` | `str` | required | Aggregated cell value. |
| `agg` | `str` | `'mean'` | pandas aggregation name. |
| `title` | `str` | `'Cohort Retention Heatmap'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_cohort'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
