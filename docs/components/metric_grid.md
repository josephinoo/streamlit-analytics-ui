# `sau.metric_grid`

Responsive grid of `kpi_card`s.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.metric_grid(df, ["revenue", "orders", "customers"], targets={"orders": 70_000})
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `metrics` | `list[str]` | required | Numeric column names, one card each. |
| `agg` | `AggFunc` | `'sum'` | Aggregation applied to every metric. |
| `comparison` | `Literal['previous_period', 'none']` | `'none'` | Same as `kpi_card`. |
| `date_column` | `str \| None` | `None` | Same as `kpi_card`. |
| `targets` | `dict[str, float] \| None` | `None` | Target per column name. |
| `show_sparkline` | `bool` | `True` | Same as `kpi_card`. |
| `columns_per_row` | `int` | `4` | Maximum cards per row. |
