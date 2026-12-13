# `sau.drift_explorer`

Two-sample Kolmogorov-Smirnov drift test per numeric column.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.drift_explorer(df.head(2500), df.tail(2500), columns=["revenue", "orders"])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `reference` | `Any` | required | Baseline DataFrame. |
| `current` | `Any` | required | DataFrame compared against the baseline. |
| `columns` | `list[str] \| None` | `None` | Columns to test; numeric columns by default. |
| `title` | `str` | `'Distribution Drift Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_drift'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Columns with p < 0.05 are highlighted.
