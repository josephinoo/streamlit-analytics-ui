# `sau.waterfall_explorer`

Waterfall (variance bridge) chart.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.waterfall_explorer(
    ["2025", "New", "Churn", "2026"],
    [100, 40, -15, 0],
    measures=["absolute", "relative", "relative", "total"],
)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `labels` | `list[str]` | required | Step names. |
| `values` | `list[float]` | required | Step values, same length. |
| `measures` | `list[str] \| None` | `None` | Plotly measures (`relative`, `total`, `absolute`); all `relative` by default. |
| `title` | `str` | `'Waterfall Variance Bridge'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_waterfall'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
