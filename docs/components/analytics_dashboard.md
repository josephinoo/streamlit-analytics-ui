# `sau.analytics_dashboard`

Context manager that applies the theme and an optional page title.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

with sau.analytics_dashboard("Sales", theme="ivory"):
    sau.data_profile(df)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title` | `str \| None` | `None` | Page title; omitted if `None`. |
| `theme` | `str \| ThemeSpec \| None` | `None` | Preset name (`nimbus`, `ivory`, `cairn_lab`, `cairn`) or a `ThemeSpec`. |

## Notes

- See [theming](../theming.md).
