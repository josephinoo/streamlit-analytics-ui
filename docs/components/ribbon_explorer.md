# `sau.ribbon_explorer`

Category rank flow (`Rank Bump`) and share transitions (`Stacked Share`) across periods.

## Example

```python
import polars as pl
import streamlit_analytics_ui as sau

df = sau.load_sample_data().with_columns(pl.col("date").dt.strftime("%Y-%m").alias("month"))

sau.ribbon_explorer(df, period="month", category="country", value="revenue")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `period` | `str \| None` | `None` | Period (datetime or categorical) column. |
| `category` | `str \| None` | `None` | Categorical column to rank. |
| `value` | `str \| None` | `None` | Numeric metric summed per period and category. |
| `top_n` | `int` | `8` | Maximum number of top categories included. |
| `title` | `str` | `'Ribbon Rank Explorer'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_ribbon'` | Prefix for widget/chart keys. |
