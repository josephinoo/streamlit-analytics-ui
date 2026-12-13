# `sau.alert_banner`

OK / warning / critical banners from threshold rules.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.alert_banner(
    [{"label": "Error rate %", "value": 2.4, "warn": 2, "critical": 5, "direction": "above"}],
    title="SLA",
)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `rules` | `list[dict[str, Any]]` | required | Dicts with `label`, `value`, `warn`, `critical`, `direction` (`above` or `below`). |
| `title` | `str \| None` | `None` | Heading shown above the component. |
