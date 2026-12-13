# `sau.funnel_explorer`

Conversion funnel.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.funnel_explorer(["Visit", "Signup", "Paid"], [1000, 300, 80])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `stages` | `list[str]` | required | Stage names. |
| `values` | `list[float]` | required | Count per stage, same length. |
| `title` | `str` | `'Conversion Funnel'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_funnel'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
