# `sau.feature_importance_explorer`

Ranks numeric features against a numeric target.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.feature_importance_explorer(df, target="profit")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `target` | `str \| None` | `None` | Fixed target column. |
| `title` | `str` | `'Feature Importance Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_ml_fi'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Uses a random forest with scikit-learn (`ml` extra), otherwise absolute Pearson correlation.
