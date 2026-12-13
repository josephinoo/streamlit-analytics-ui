# `sau.gauge_explorer`

Radial goal gauge with target delta and optional warning/critical threshold bands.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.gauge_explorer(df, column="revenue", target=1_500_000, warn_threshold=1_200_000, critical_threshold=1_600_000)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any \| None` | `None` | pandas or Polars DataFrame (used when `value` is `None`). |
| `column` | `str \| None` | `None` | Fixed numeric column; otherwise a selector. |
| `value` | `float \| None` | `None` | Direct scalar value (skips DataFrame aggregation). |
| `agg` | `AggFunc` | `'sum'` | Aggregation function when reading from `data`. |
| `min_value` | `float` | `0.0` | Gauge minimum. |
| `max_value` | `float \| None` | `None` | Gauge maximum (auto-scaled when `None`). |
| `target` | `float \| None` | `None` | Target reference line and delta baseline. |
| `warn_threshold` | `float \| None` | `None` | Warning band start (requires `critical_threshold`). |
| `critical_threshold` | `float \| None` | `None` | Critical band start (requires `warn_threshold`). |
| `title` | `str` | `'Goal Gauge'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_gauge'` | Prefix for widget/chart keys. |
