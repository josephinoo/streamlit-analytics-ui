# `sau.anomaly_explorer`

Highlights outliers with Z-score, IQR, Isolation Forest or LOF.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.anomaly_explorer(df, column="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `column` | `str \| None` | `None` | Fixed numeric column. |
| `title` | `str` | `'Anomaly Explorer'` | Heading shown above the component. |
| `max_points` | `int` | `10000` | Above this row count a deterministic sample is plotted. |
| `key_prefix` | `str` | `'sau_anom'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- `isolation_forest` and `lof` need the `ml` extra.
