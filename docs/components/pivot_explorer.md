# `sau.pivot_explorer`

Pivot table with totals and CSV export.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.pivot_explorer(df, rows="country", columns="category", values="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `rows` | `str \| None` | `None` | Fixed row column. |
| `columns` | `str \| None` | `None` | Fixed column column. |
| `values` | `str \| None` | `None` | Fixed metric. |
| `agg` | `str` | `'sum'` | Initial aggregation. |
| `title` | `str` | `'Pivot Table Explorer'` | Heading shown above the component. |
| `max_rows` | `int` | `100000` | Larger inputs are sampled, so totals are partial. |
| `key_prefix` | `str` | `'sau_pivot'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
