# `sau.regression_residuals_view`

MAE, RMSE, R² and residual scatter plot.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.regression_residuals_view([10, 20, 30, 40], [12, 18, 33, 39])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `y_true` | `Any` | required | Observed values. |
| `y_pred` | `Any` | required | Predicted values, same length. |
| `title` | `str` | `'Regression Residual Analysis'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_ml_reg'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Residual is `y_true - y_pred`.
