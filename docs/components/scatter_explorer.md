# `sau.scatter_explorer`

Scatter plot with axis and color selectors. Returns the Plotly selection event.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

event = sau.scatter_explorer(df, x="orders", y="revenue", color="category")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `x` | `str \| None` | `None` | Fixed X column. |
| `y` | `str \| None` | `None` | Fixed Y column. |
| `color` | `str \| None` | `None` | Categorical column for color. |
| `size` | `str \| None` | `None` | Numeric column for bubble size. |
| `facet` | `str \| None` | `None` | Categorical column for small multiples. |
| `mode` | `Literal['scatter', 'dot']` | `'scatter'` | Render standard/bubble scatter or categorical dot plot (`strip`). |
| `max_points` | `int` | `10000` | Above this row count a deterministic sample is plotted. |
| `title` | `str` | `'Scatter Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_scatter'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Returns `None` when there is nothing to plot.
