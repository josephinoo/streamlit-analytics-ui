# `sau.diagram`

Interactive node-link diagram from a DataFrame of edges. Nodes can show metrics (like
`st.metric`) and hold widgets; clicking a node can open a modal.

## Example

```python
import pandas as pd
import streamlit as st

import streamlit_analytics_ui as sau

edges = pd.DataFrame(
    {
        "source": ["Leads", "Leads", "Trials", "Trials"],
        "target": ["Trials", "Lost", "Customers", "Lost"],
    }
)

result = sau.diagram(
    edges,
    title="Sales pipeline",
    controls={
        "Leads": [
            {"type": "metric", "key": "count", "label": "Leads", "value": "12,480",
             "delta": "+8.2%", "chart": [40, 42, 39, 47, 52, 58]},
            {"type": "slider", "key": "budget", "label": "Ad budget (k)", "value": 40, "max": 100},
        ],
        "Trials": [
            {"type": "metric", "key": "rate", "label": "Trial rate", "value": "18%", "delta": "-1.4%"},
            {"type": "toggle", "key": "promo", "label": "Promo on", "value": True},
        ],
        "Customers": [
            {"type": "metric", "key": "mrr", "label": "MRR", "value": "$84k", "delta": "+3.1%"},
            {"type": "button", "key": "export", "label": "Export", "primary": True},
        ],
    },
)
budget = result.values["Leads"]["budget"]
st.caption(f"Budget {budget}k · promo {'on' if result.values['Trials']['promo'] else 'off'}")
if result.action:
    st.toast(f"{result.action['key']} pressed on {result.action['node']}")
```

## Node controls

`controls` maps a node name to a list of dicts. Every item needs `type` and `key`.

| `type` | Extra fields | Value in `result.values` |
| :--- | :--- | :--- |
| `metric` | `label`, `value`, `delta`, `delta_color` (`normal`, `inverse`, `off`), `chart` (list of numbers) | — (display only) |
| `slider` | `label`, `value`, `min`, `max`, `step` | number, sent on release |
| `number` | `label`, `value`, `min`, `max`, `step` | number |
| `toggle` | `label`, `value` | bool |
| `select` | `label`, `value`, `options` | str |
| `text` | `label`, `value`, `placeholder` | str, sent on Enter or blur |
| `button` | `label`, `primary` | — (`result.action` is `{"node", "key"}` on the run it was pressed) |

## Parameters

| Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data` | `Any` | required | pandas or Polars DataFrame, one edge per row. |
| `source` | `str` | `'source'` | Column with the start node. |
| `target` | `str` | `'target'` | Column with the end node. |
| `label` | `str \| None` | `None` | Column shown on each edge. |
| `subtitles` | `dict[str, str] \| None` | `None` | Short text shown inside each node. |
| `details` | `dict[str, str] \| None` | `None` | Markdown shown in the panel when a node is selected. |
| `controls` | `dict[str, list[dict]] \| None` | `None` | Metrics and widgets per node (see above). |
| `direction` | `Literal['right', 'down', 'left', 'up']` | `'down'` | Layout direction. |
| `title` | `str` | `'Diagram'` | Heading shown above the component. |
| `height` | `int` | `500` | Canvas height in pixels. |
| `show_filters` | `bool` | `True` | A Filters button opening a modal with Focus, Hide and Connections. |
| `on_click` | `Callable[[str], None] \| None` | `None` | Runs inside a modal when a node is clicked; receives the node name. |
| `on_click_title` | `str` | `'Node'` | Modal title prefix. |
| `key_prefix` | `str` | `'sau_diagram'` | Use a different value for each instance on the same page. |

Returns a `DiagramResult` with `selected`, `values` and `action`.

## Notes

- Built on React Flow; the compiled frontend ships with the package, so no extra install.
- Clicking a widget does not count as clicking the node.
- Positions are computed in Python in layers, so the layout is the same on every reload. Nodes can still be dragged.
- Changing a widget reruns the script, which closes an open `on_click` modal.
- Meant for small graphs (tens of nodes); there is no sampling.
