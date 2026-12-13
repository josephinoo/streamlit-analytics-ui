# `sau.smart_filter`

Builds filters from the column types and returns the filtered DataFrame (same type as the input).

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

filtered = sau.smart_filter(
    df,
    columns=["country", "category", "revenue", "date"],
    presets={"DACH": {"country": ["Germany"]}},
)
sau.data_table(filtered)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `columns` | `list[str] \| None` | `None` | Columns to filter on; all by default. |
| `presets` | `dict[str, dict[str, Any]] \| None` | `None` | `{button label: {column: value}}` one-click filters. |
| `sync_url` | `bool` | `False` | Keep categorical selections in the URL query string. |
| `key_prefix` | `str` | `'sau_filter'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
| `max_categorical_options` | `int` | `200` | Categorical columns with more distinct values get no filter. |

## Notes

- Categorical columns get a multiselect, numeric a range slider, datetime a date range.
- `sync_url` covers categorical filters only.
