# `sau.categorical_explorer`

Bar, treemap or sunburst of a metric summed by category (top 25).

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.categorical_explorer(df, category="country", value="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `category` | `str \| None` | `None` | Fixed categorical column. |
| `value` | `str \| None` | `None` | Fixed numeric column. |
| `group_by` | `str \| None` | `None` | Optional secondary categorical column (stacked/grouped bars, multi-level treemap/sunburst). |
| `view` | `Literal['Bar', 'Donut', 'Pie', 'Treemap', 'Sunburst'] \| None` | `None` | Initial chart view. |
| `bar_mode` | `Literal['grouped', 'stacked', 'percent']` | `'grouped'` | Bar grouping mode (`grouped`, `stacked`, or 100% `percent`). |
| `orientation` | `Literal['v', 'h']` | `'v'` | Vertical (`v`) or horizontal (`h`) bar orientation. |
| `facet` | `str \| None` | `None` | Optional categorical column for small multiples. |
| `title` | `str` | `'Categorical Breakdown'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_cat'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
