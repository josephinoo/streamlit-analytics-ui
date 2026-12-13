# `sau.decomposition_tree`

Interactive multi-level metric breakdown rendered as a `diagram` tree or a `Sankey` flow.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.decomposition_tree(df, metric="revenue", dimensions=["country", "category"], top_n=3)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `metric` | `str \| None` | `None` | Numeric metric to decompose. |
| `dimensions` | `list[str] \| None` | `None` | Ordered list of categorical breakdown dimensions. |
| `agg` | `Literal['sum', 'mean', 'count']` | `'sum'` | Aggregation function. |
| `top_n` | `int` | `4` | Top children kept per node at each level. |
| `view` | `Literal['Tree', 'Sankey'] \| None` | `None` | Default view (`Tree` or `Sankey`). |
| `title` | `str` | `'Decomposition Tree'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_decomp'` | Prefix for widget/chart keys. |
