# `sau.classification_report_view`

Accuracy, macro precision/recall/F1 and confusion matrix.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.classification_report_view([0, 1, 1, 0, 1], [0, 1, 0, 0, 1])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `y_true` | `Any` | required | True labels. |
| `y_pred` | `Any` | required | Predicted labels, same length. |
| `title` | `str` | `'Classification Evaluation'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_ml_cls'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Raises `ValueError` on empty or unequal inputs.
