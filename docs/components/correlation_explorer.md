# `sau.correlation_explorer`

Pearson/Spearman heatmap, top correlated pairs and a normality check.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.correlation_explorer(df)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `columns` | `list[str] \| None` | `None` | Numeric columns; all numeric by default. |
| `title` | `str` | `'Correlation & Statistical Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_corr'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Needs at least 2 numeric columns.
