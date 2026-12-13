# `sau.ask_ai`

Chat over the data that can render other components.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.ask_ai(df, suggestions=["Check data quality", "Top correlations"])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `title` | `str` | `'Ask AI'` | Heading shown above the component. |
| `suggestions` | `list[str] \| None` | `None` | Buttons with preset questions. |
| `provider` | `ChatProvider \| None` | `None` | `ChatProvider`; the local rule-based planner is used if omitted. |
| `mask_pii_for_provider` | `bool` | `True` | Mask PII before sending data to the provider. |
| `extra_tools` | `dict[str, ComponentToolFn] \| None` | `None` | `{tool name: callable(data, key_prefix, **args)}` added to the built-in renderers. |
| `audit_logger` | `AuditLogger \| None` | `None` | Logs each question. |
| `actor` | `str` | `'anonymous'` | Name recorded in the audit log. |
| `key_prefix` | `str` | `'sau_ai'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
