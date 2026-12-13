# `sau.pareto_explorer`

Sorted bars plus cumulative percentage with an 80% line (top 20 categories).

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.pareto_explorer(df, category="country", value="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `category` | `str \| None` | `None` | Fixed categorical column. |
| `value` | `str \| None` | `None` | Fixed numeric column. |
| `title` | `str` | `'Pareto (80/20) Analysis'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_pareto'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- The cumulative % is computed over the top 20 categories shown, not the whole dataset.
