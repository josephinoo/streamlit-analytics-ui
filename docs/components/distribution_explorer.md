# `sau.distribution_explorer`

Histogram, box or violin plot of one numeric column.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.distribution_explorer(df, column="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `column` | `str \| None` | `None` | Fixed column; otherwise a selector. |
| `title` | `str` | `'Distribution Explorer'` | Heading shown above the component. |
| `max_points` | `int` | `10000` | Above this row count a deterministic sample is plotted. |
| `key_prefix` | `str` | `'sau_dist'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
