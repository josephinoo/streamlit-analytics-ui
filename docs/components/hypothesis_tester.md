# `sau.hypothesis_tester`

Compares two groups with Welch's t-test or Mann-Whitney U.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.hypothesis_tester(df, value_col="revenue", group_col="country")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `value_col` | `str \| None` | `None` | Numeric metric; fixed instead of a selector when given. |
| `group_col` | `str \| None` | `None` | Categorical column defining the groups. |
| `title` | `str` | `'Hypothesis Tester'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_hyp'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
