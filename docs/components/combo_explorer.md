# `sau.combo_explorer`

Combined column/bar and line chart with optional dual Y-axis.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.combo_explorer(df, x="country", bar_y="revenue", line_y="orders", group_by="category")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `x` | `str \| None` | `None` | Categorical or datetime X-axis column. |
| `bar_y` | `str \| None` | `None` | Numeric column plotted as bars. |
| `line_y` | `str \| None` | `None` | Numeric column plotted as a line. |
| `group_by` | `str \| None` | `None` | Optional categorical column to split bars. |
| `agg` | `str` | `'sum'` | Aggregation function (`sum`, `mean`, `median`, `count`). |
| `secondary_y` | `bool` | `True` | Plot `line_y` on a secondary right Y-axis. |
| `title` | `str` | `'Combo Chart Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_combo'` | Prefix for widget/chart keys. |
