# `sau.data_profile`

Dataset overview (rows, columns, memory, missing, duplicates) plus per-column statistics.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.data_profile(df)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `title` | `str` | `'Data Profile'` | Heading shown above the component. |

## Notes

- Results are cached with `st.cache_data`.
