# `sau.gantt_explorer`

Project and milestone Gantt timeline chart.

## Example

```python
import pandas as pd
import streamlit_analytics_ui as sau

tasks = pd.DataFrame({
    "task": ["Discovery", "Data Model", "Dashboard UI", "UAT & Launch"],
    "start": ["2025-01-01", "2025-01-10", "2025-01-22", "2025-02-05"],
    "end": ["2025-01-12", "2025-01-25", "2025-02-08", "2025-02-18"],
    "team": ["Analytics", "Data Eng", "BI", "QA"],
})

sau.gantt_explorer(tasks, task="task", start="start", end="end", color="team")
```

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame. |
| `task` | `str` | required | Task or milestone label column. |
| `start` | `str` | required | Start date/datetime column. |
| `end` | `str` | required | End date/datetime column. |
| `color` | `str \| None` | `None` | Optional column for bar color grouping. |
| `progress` | `str \| None` | `None` | Optional column displayed as bar text. |
| `title` | `str` | `'Project Gantt Timeline'` | Heading shown above the component. |
| `key_prefix` | `str` | `'sau_gantt'` | Prefix for widget/chart keys. |
