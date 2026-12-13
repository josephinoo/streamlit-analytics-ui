"""Integration tests for Streamlit UI components and example apps using AppTest."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


@pytest.mark.parametrize(
    "example_name",
    [
        "demo_app.py",
        "saas_executive_bi.py",
        "ml_operations_monitor.py",
        "editorial_financial_report.py",
    ],
)
def test_example_apps_render_without_exceptions(example_name: str) -> None:
    app_path = EXAMPLES_DIR / example_name
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception, f"{example_name} raised: {at.exception}"


def _render_twice() -> None:
    import numpy as np
    import pandas as pd

    import streamlit_analytics_ui as sau

    rng = np.random.default_rng(0)
    df = pd.DataFrame({"a": rng.normal(size=50), "b": rng.normal(size=50), "c": rng.integers(0, 3, 50), "d": rng.integers(0, 3, 50)})
    y_true = rng.integers(0, 2, 50)
    for i in range(2):
        p = f"k{i}"
        sau.drift_explorer(df, df * 1.1, key_prefix=f"{p}_drift")
        sau.classification_report_view(y_true, y_true, key_prefix=f"{p}_cls")
        sau.roc_pr_explorer(y_true, rng.random(50), key_prefix=f"{p}_roc")
        sau.regression_residuals_view(df["a"], df["b"], key_prefix=f"{p}_reg")
        sau.waterfall_explorer(["x", "y"], [1.0, 2.0], key_prefix=f"{p}_wf")
        sau.funnel_explorer(["x", "y"], [10.0, 5.0], key_prefix=f"{p}_fn")
        sau.cohort_heatmap(df, "c", "d", "a", key_prefix=f"{p}_co")


def test_components_render_twice_without_duplicate_ids() -> None:
    at = AppTest.from_function(_render_twice, default_timeout=30)
    at.run()
    assert not at.exception, at.exception


def _diagrams() -> None:
    import polars as pl

    import streamlit_analytics_ui as sau

    edges = pl.DataFrame({"from": ["a", "b", None], "to": ["b", "c", "a"], "n": [1, 2, 3]})
    sau.diagram(edges, source="from", target="to", label="n", key_prefix="one")
    sau.diagram(edges, source="from", target="to", direction="right", show_filters=False, key_prefix="two")
    sau.diagram(edges.clear(), source="from", target="to", key_prefix="empty")


def test_diagram_accepts_polars_and_empty_input() -> None:
    at = AppTest.from_function(_diagrams, default_timeout=30).run()
    assert not at.exception, at.exception


def test_layered_positions_do_not_overlap_and_point_one_way() -> None:
    from streamlit_analytics_ui.components.diagrams.flow import layered_positions

    names = ["app", "themes", "components", "analytics", "enterprise", "adapters"]
    links = [("app", "components"), ("themes", "components"), ("components", "analytics"),
             ("components", "enterprise"), ("analytics", "adapters"), ("enterprise", "adapters")]
    pos = layered_positions(names, links, "down")
    assert len(set(pos.values())) == len(names)
    assert all(pos[a][1] < pos[b][1] for a, b in links)
    assert pos == layered_positions(names, links, "down")  # deterministic

    cyclic = layered_positions(["a", "b"], [("a", "b"), ("b", "a")], "right")
    assert len(set(cyclic.values())) == 2


def _diagram_with_focus() -> None:
    import pandas as pd

    import streamlit_analytics_ui as sau

    edges = pd.DataFrame({"source": ["a", "b"], "target": ["b", "c"], "kind": ["x", "y"]})
    sau.diagram(edges, label="kind", details={"b": "middle"}, key_prefix="d")


def test_diagram_filters_dialog_applies() -> None:
    at = AppTest.from_function(_diagram_with_focus, default_timeout=30).run()
    at.button(key="d_open").click().run()
    at.selectbox(key="d_focus").select("b").run()
    at.button(key="d_apply").click().run()
    assert not at.exception, at.exception
    assert at.session_state["d_filters"]["focus"] == "b"
    assert any("middle" in m.value for m in at.markdown)
    assert at.button(key="d_open").label == "Filters (1)"


def _diagram_with_modal() -> None:
    import pandas as pd
    import streamlit as st

    import streamlit_analytics_ui as sau

    def edit(node: str) -> None:
        st.text_input("Note", key="note_input")
        st.markdown(f"editing {node}")

    edges = pd.DataFrame({"source": ["a"], "target": ["b"]})
    sau.diagram(edges, on_click=edit, key_prefix="m")


def test_diagram_click_opens_modal_once() -> None:
    at = AppTest.from_function(_diagram_with_modal, default_timeout=30)
    at.session_state["m_clicked"] = "a"  # what a click stores
    at.session_state["m_open_node"] = True
    at.run()
    assert not at.exception, at.exception
    assert any("editing a" in m.value for m in at.markdown)
    at.run()
    assert not any("editing a" in m.value for m in at.markdown)


def _diagram_with_controls() -> None:
    import pandas as pd
    import streamlit as st

    import streamlit_analytics_ui as sau

    edges = pd.DataFrame({"source": ["a"], "target": ["b"]})
    res = sau.diagram(
        edges,
        controls={"a": [{"type": "metric", "key": "m", "label": "M", "value": 1, "delta": "+2%"},
                        {"type": "slider", "key": "s", "value": 5}]},
        key_prefix="c",
    )
    st.session_state["res"] = res


def test_diagram_controls_return_defaults() -> None:
    at = AppTest.from_function(_diagram_with_controls, default_timeout=30).run()
    assert not at.exception, at.exception
    res = at.session_state["res"]
    assert res.values == {"a": {"s": 5}, "b": {}}
    assert res.action is None


def test_diagram_rejects_unknown_control() -> None:
    import pandas as pd

    import streamlit_analytics_ui as sau

    with pytest.raises(ValueError, match="type"):
        sau.diagram(pd.DataFrame({"source": ["a"], "target": ["b"]}),
                    controls={"a": [{"type": "chart", "key": "x"}]})
