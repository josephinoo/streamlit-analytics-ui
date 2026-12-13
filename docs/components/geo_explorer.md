# `sau.geo_explorer`

Country-level choropleth.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.geo_explorer(df, location_col="country", value_col="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `location_col` | `str \| None` | `None` | Column with English country names. |
| `value_col` | `str \| None` | `None` | Numeric column, summed per country (or color on bubble map). |
| `lat_col` | `str \| None` | `None` | Latitude column for bubble/point map mode. |
| `lon_col` | `str \| None` | `None` | Longitude column for bubble/point map mode. |
| `size_col` | `str \| None` | `None` | Optional numeric column for bubble size in coordinate mode. |
| `title` | `str` | `'Geographic Overview'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_geo'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
