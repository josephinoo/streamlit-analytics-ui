# `sau.kpi_card`

One `st.metric` card with sparkline, delta and target progress.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.kpi_card(df, "revenue", comparison="previous_period", target=1_000_000)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `column` | `str` | required | Numeric column to aggregate. |
| `label` | `str \| None` | `None` | Card label; defaults to the column name. |
| `agg` | `AggFunc` | `'sum'` | `sum`, `mean`, `median`, `count`, `min` or `max`. |
| `comparison` | `Literal['previous_period', 'none']` | `'none'` | `previous_period` shows a percentage delta. |
| `date_column` | `str \| None` | `None` | Column used to order rows for the delta; defaults to the first datetime column. |
| `target` | `float \| None` | `None` | Shows attainment % and a progress bar. |
| `show_sparkline` | `bool` | `True` | Area sparkline inside the card. |
| `certified` | `bool` | `False` | Adds a "certified" caption. |
| `definition` | `str \| None` | `None` | Help tooltip text. |
| `currency` | `str \| None` | `None` | Currency code used when formatting. |
| `locale` | `str` | `'en'` | Locale for number formatting and labels. |
| `key` | `str \| None` | `None` | Currently unused. |

## Notes

- `previous_period` compares the newer half of the rows with the older half (by row count), not calendar periods.
- The sparkline splits rows into up to 12 equal chunks in their current order. Sort by date first.
