# `sau.roc_pr_explorer`

ROC and Precision-Recall curves with AUC.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.roc_pr_explorer([0, 1, 1, 0, 1], [0.1, 0.9, 0.6, 0.4, 0.8])
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `y_true` | `Any` | required | Binary labels (0/1). |
| `y_score` | `Any` | required | Score or probability for the positive class. |
| `title` | `str` | `'ROC & Precision-Recall Curves'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_ml_roc'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |

## Notes

- Binary classification only.
