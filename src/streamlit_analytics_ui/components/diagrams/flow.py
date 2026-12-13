"""Interactive node-link diagram built from an edge DataFrame."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any, Literal

import streamlit as st

from streamlit_analytics_ui.adapters.dataframe import row_count, to_pandas, validate_columns
from streamlit_analytics_ui.themes.design_system import (
    get_active_palette,
    get_active_theme,
    render_empty_state,
)

Direction = Literal["right", "down", "left", "up"]
NODE_WIDTH, NODE_HEIGHT, GAP_ACROSS, GAP_ALONG = 220, 70, 40, 90


def layered_positions(
    names: list[str],
    links: list[tuple[str, str]],
    direction: Direction = "down",
    node_height: float = NODE_HEIGHT,
) -> dict[str, tuple[float, float]]:
    """Place nodes in layers by longest path from the sources, so edges point one way.

    Deterministic: the same graph always gets the same positions.
    """
    layer = dict.fromkeys(names, 0)
    for _ in range(len(names)):  # longest path; the bound stops cycles from looping forever
        changed = False
        for a, b in links:
            if a != b and layer[b] < layer[a] + 1 <= len(names):
                layer[b] = layer[a] + 1
                changed = True
        if not changed:
            break

    rows: dict[int, list[str]] = {}
    for name in names:
        rows.setdefault(layer[name], []).append(name)
    widest = max(map(len, rows.values()))
    vertical = direction in ("down", "up")
    across_step = (NODE_WIDTH if vertical else node_height) + GAP_ACROSS
    along_step = (node_height if vertical else NODE_WIDTH) + GAP_ALONG
    last = max(rows)

    positions: dict[str, tuple[float, float]] = {}
    for depth, members in rows.items():
        offset = (widest - len(members)) * across_step / 2
        along = (last - depth if direction in ("up", "left") else depth) * along_step
        for i, name in enumerate(members):
            across = offset + i * across_step
            positions[name] = (across, along) if direction in ("down", "up") else (along, across)
    return positions


FRONTEND = Path(__file__).parent / "frontend"
# Approximate rendered heights, only used to space the layers.
CONTROL_HEIGHTS = {"metric": 92, "button": 34}
CONTROL_TYPES = {"metric", "slider", "number", "toggle", "select", "text", "button"}


@dataclass
class DiagramResult:
    """What happened in the diagram on this run."""

    selected: str | None = None
    values: dict[str, dict[str, Any]] = field(default_factory=dict)
    action: dict[str, str] | None = None


@cache
def _component() -> Any:
    # Bundle built from frontend/diagram with `bun run build`.
    return st.components.v2.component(
        "streamlit_analytics_ui.diagram",
        js=(FRONTEND / "diagram.js").read_text(encoding="utf-8"),
        css=(FRONTEND / "diagram.css").read_text(encoding="utf-8"),
    )


def _node_height(subtitle: str | None, controls: list[dict[str, Any]]) -> float:
    base = 40 + (34 if subtitle else 0)
    if controls:
        base += 8 + sum(CONTROL_HEIGHTS.get(c.get("type", ""), 50) + 8 for c in controls)
        base += 30 * sum(1 for c in controls if c.get("type") == "metric" and c.get("chart"))
    return base


def diagram(
    data: Any,
    source: str = "source",
    target: str = "target",
    label: str | None = None,
    subtitles: dict[str, str] | None = None,
    details: dict[str, str] | None = None,
    controls: dict[str, list[dict[str, Any]]] | None = None,
    direction: Direction = "down",
    title: str = "Diagram",
    height: int = 500,
    show_filters: bool = True,
    on_click: Callable[[str], None] | None = None,
    on_click_title: str = "Node",
    key_prefix: str = "sau_diagram",
) -> DiagramResult:
    """Draw one edge per row. Nodes can hold metrics and widgets (``controls``).

    ``on_click(node)`` runs inside a modal when a node is clicked.
    Returns the selected node, the current widget values and the button pressed on this run.
    """
    if title:
        st.subheader(title)
    if row_count(data) == 0:
        render_empty_state("No edges to draw.")
        return DiagramResult()
    columns = list(dict.fromkeys([source, target] + ([label] if label else [])))
    validate_columns(data, columns)
    controls = controls or {}
    for node, items in controls.items():
        for c in items:
            if "key" not in c or c.get("type") not in CONTROL_TYPES:
                raise ValueError(
                    f"controls[{node!r}]: each item needs a 'key' and a 'type' in {sorted(CONTROL_TYPES)}"
                )

    pdf = to_pandas(data, columns).dropna(subset=[source, target])
    edges = [
        (str(r[source]), str(r[target]), str(r[label]) if label else "")
        for r in pdf.to_dict("records")
    ]
    all_names = list(dict.fromkeys(n for a, b, _ in edges for n in (a, b)))
    if not all_names:
        render_empty_state("No edges to draw.")
        return DiagramResult()

    kinds = sorted({k for _, _, k in edges if k})
    # Plain session keys, not widget keys: widgets in a closed dialog lose their state.
    fkey = f"{key_prefix}_filters"
    saved = st.session_state.get(fkey) or {"focus": None, "hide": [], "kinds": kinds}
    focus: str | None = saved["focus"] if saved["focus"] in all_names else None
    hidden: list[str] = [n for n in saved["hide"] if n in all_names]
    shown_kinds: list[str] = [k for k in saved["kinds"] if k in kinds] if kinds else []

    if show_filters:

        @st.dialog("Diagram filters")
        def filters_dialog() -> None:
            new_focus = st.selectbox(
                "Focus",
                all_names,
                index=all_names.index(focus) if focus else None,
                placeholder="Find a node...",
                key=f"{key_prefix}_focus",
            )
            new_hide = st.multiselect("Hide", all_names, default=hidden, key=f"{key_prefix}_hide")
            new_kinds = (
                st.multiselect("Connections", kinds, default=shown_kinds, key=f"{key_prefix}_kinds")
                if kinds
                else []
            )
            with st.container(horizontal=True):
                if st.button("Apply", type="primary", key=f"{key_prefix}_apply"):
                    st.session_state[fkey] = {
                        "focus": new_focus,
                        "hide": new_hide,
                        "kinds": new_kinds,
                    }
                    st.rerun()
                if st.button("Reset", key=f"{key_prefix}_reset"):
                    st.session_state.pop(fkey, None)
                    st.session_state.pop(f"{key_prefix}_clicked", None)
                    st.rerun()

        active = bool(focus) + len(hidden) + (len(kinds) - len(shown_kinds))
        if st.button(
            f"Filters ({active})" if active else "Filters",
            icon=":material/filter_alt:",
            key=f"{key_prefix}_open",
        ):
            filters_dialog()
    edges = [
        e
        for e in edges
        if e[0] not in hidden and e[1] not in hidden and (not e[2] or e[2] in shown_kinds)
    ]
    names = [n for n in all_names if n not in hidden]
    if not names:
        render_empty_state("Every node is hidden.")
        return DiagramResult()

    clicked = st.session_state.get(f"{key_prefix}_clicked")
    selected = focus or (clicked if clicked in names else None)
    near = (
        {selected}
        | {b for a, b, _ in edges if a == selected}
        | {a for a, b, _ in edges if b == selected}
        if selected
        else set(names)
    )

    palette = get_active_palette()
    spec = get_active_theme()
    dark = st.context.theme.type == "dark"
    tokens = spec.dark if dark else spec.light
    node_height = max(_node_height((subtitles or {}).get(n), controls.get(n, [])) for n in names)
    positions = layered_positions(names, [(a, b) for a, b, _ in edges], direction, node_height)

    flow_key = f"{key_prefix}_flow"
    defaults = {
        n: {
            c["key"]: c.get("value")
            for c in controls.get(n, [])
            if c["type"] not in ("metric", "button")
        }
        for n in names
    }
    previous = getattr(st.session_state.get(flow_key), "inputs", None) or {}
    values = {
        n: {**d, **{k: v for k, v in previous.get(n, {}).items() if k in d}}
        for n, d in defaults.items()
    }

    def remember_click() -> None:
        node = getattr(st.session_state.get(flow_key), "clicked", None)
        if node:
            st.session_state[f"{key_prefix}_clicked"] = node
            st.session_state[f"{key_prefix}_open_node"] = on_click is not None

    payload = {
        "nodes": [
            {
                "id": n,
                "label": n,
                "subtitle": (subtitles or {}).get(n),
                "controls": controls.get(n, []),
                "x": positions[n][0],
                "y": positions[n][1],
            }
            for n in names
        ],
        "edges": [
            {"id": f"e{i}", "source": a, "target": b, "label": k}
            for i, (a, b, k) in enumerate(edges)
        ],
        "values": values,
        "focus": selected,
        "near": sorted(near),
        "direction": direction,
        "height": height,
        "dark": dark,
        "theme": {
            "primary": palette["primary"],
            "muted": palette["muted"],
            "success": palette["success"],
            "danger": palette["danger"],
            "text": tokens.text,
            "background": tokens.background,
            "surface": tokens.secondary_background,
            "border": tokens.border,
        },
    }
    result = _component()(
        key=flow_key,
        data=payload,
        default={"inputs": values},
        height=height,
        on_inputs_change=lambda: None,
        on_clicked_change=remember_click,
        on_action_change=lambda: None,
    )

    # Opened in the same run as the click: no extra rerun, so the modal stays open.
    if st.session_state.pop(f"{key_prefix}_open_node", False) and clicked and on_click:
        st.dialog(f"{on_click_title}: {clicked}")(on_click)(clicked)

    if selected:
        incoming = sorted({a for a, b, _ in edges if b == selected})
        outgoing = sorted({b for a, b, _ in edges if a == selected})
        with st.container(border=True):
            st.markdown(f"**{selected}**")
            if details and selected in details:
                st.markdown(details[selected])
            c1, c2 = st.columns(2)
            c1.caption("From: " + (", ".join(incoming) or "—"))
            c2.caption("To: " + (", ".join(outgoing) or "—"))
    elif show_filters:
        st.caption("Click a node or use Focus to see its connections.")

    current = getattr(result, "inputs", None) or values
    return DiagramResult(
        selected=selected,
        values={n: {**values.get(n, {}), **current.get(n, {})} for n in names},
        action=getattr(result, "action", None),
    )
