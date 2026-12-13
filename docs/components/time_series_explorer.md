# `sau.time_series_explorer`

Sum per date with a rolling average.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.time_series_explorer(df, date_column="date", value_column="revenue", show_decomposition=True)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `date_column` | `str \| None` | `None` | Datetime column; first one by default. |
| `value_column` | `str \| None` | `None` | Fixed metric; otherwise a selector. |
| `title` | `str` | `'Time-Series Explorer'` | Heading shown above the component. |
| `rolling_window` | `int` | `7` | Rolling average window, in dates. |
| `show_decomposition` | `bool` | `False` | Adds a residual chart (value minus rolling average). |
| `chart_type` | `Literal['line', 'area'] \| None` | `None` | Initial chart style (`line` or `area`). |
| `group_by` | `str \| None` | `None` | Optional categorical column for multi-series / stacked area. |
| `facet` | `str \| None` | `None` | Optional categorical column for small multiples. |
| `key_prefix` | `str` | `'sau_ts'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
