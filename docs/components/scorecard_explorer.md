# `sau.scorecard_explorer`

Power BI-style Goals Scorecard with status counts, attainment progress bars, and trend sparklines.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.scorecard_explorer(
    df,
    goals=[
        {"metric": "revenue", "label": "Annual Revenue", "target": 1_500_000, "owner": "Sales"},
        {"metric": "profit", "label": "Net Profit", "target": 500_000, "owner": "Finance"},
        {"metric": "orders", "label": "Total Orders", "target": 60_000, "owner": "Ops"},
    ],
)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | Raw DataFrame (with `goals`) or precomputed scorecard DataFrame. |
| `goals` | `list[dict[str, Any]] \| None` | `None` | Goal definitions (`metric`, `target`, optional `label`, `agg`, `owner`, `direction`). |
| `date_column` | `str \| None` | `None` | Optional datetime column for period-over-period delta. |
| `at_risk_pct` | `float` | `85.0` | Minimum attainment % to be classified as `At Risk` instead of `Off Track`. |
| `title` | `str` | `'Goals Scorecard'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_scorecard'` | Prefix for widget/chart keys. |
