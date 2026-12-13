# `sau.data_quality_report`

Quality score from 0 to 100 with the detected issues.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.data_quality_report(df)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `title` | `str` | `'Data Quality Report'` | Heading shown above the component. |
