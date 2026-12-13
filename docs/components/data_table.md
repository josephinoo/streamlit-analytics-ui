# `sau.data_table`

Table with search, column picker, pagination and export.

## Example

```python
import streamlit_analytics_ui as sau

df = sau.load_sample_data()

sau.data_table(df, page_size=50, progress_columns=["revenue"], enable_row_detail=True)
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `title` | `str` | `'Data Explorer'` | Heading shown above the component. |
| `page_size` | `int` | `25` | Rows per page. |
| `progress_columns` | `list[str] \| None` | `None` | Numeric columns drawn as progress bars. |
| `enable_row_detail` | `bool` | `False` | Select a row to see it as JSON. |
| `policy` | `AccessPolicy \| None` | `None` | `AccessPolicy` applied to the data; also controls export. |
| `audit_logger` | `AuditLogger \| None` | `None` | Logs export clicks. |
| `classification` | `str \| None` | `None` | Label shown in the table and passed to the export. |
| `export_format` | `ExportFormat` | `'csv'` | Export file format. |
| `max_rows` | `int` | `50000` | Larger inputs are sampled deterministically (search and export use the sample). |
| `key_prefix` | `str` | `'sau_table'` | Prefix for widget/chart keys. Use a different value for each instance on the same page. |
| `color_columns` | `list[str] \| None` | `None` | Numeric columns shaded with conditional background tint. |
| `sparkline_columns` | `list[str] \| None` | `None` | Columns containing numeric lists rendered as inline area sparklines. |
