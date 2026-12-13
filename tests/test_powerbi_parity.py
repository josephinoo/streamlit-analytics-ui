"""Tests for Power BI parity features across Phases A, B, and C (Polars + Pandas)."""

from __future__ import annotations

import pandas as pd
import polars as pl
from streamlit.testing.v1 import AppTest

from streamlit_analytics_ui.analytics.bi import (
    compute_decomposition_tree,
    compute_ribbon_ranks,
    compute_scorecard_rows,
)


def test_compute_ribbon_ranks_polars_and_pandas() -> None:
    pdf = pd.DataFrame(
        {
            "period": ["Q1", "Q1", "Q2", "Q2"],
            "cat": ["A", "B", "A", "B"],
            "val": [100.0, 50.0, 40.0, 120.0],
        }
    )
    pldf = pl.from_pandas(pdf)

    res_pd = compute_ribbon_ranks(pdf, period="period", category="cat", value="val")
    res_pl = compute_ribbon_ranks(pldf, period="period", category="cat", value="val")
    pd.testing.assert_frame_equal(res_pd, res_pl)

    q1_a = res_pd[(res_pd["period"] == "Q1") & (res_pd["cat"] == "A")].iloc[0]
    q2_b = res_pd[(res_pd["period"] == "Q2") & (res_pd["cat"] == "B")].iloc[0]
    assert int(q1_a["rank"]) == 1
    assert int(q2_b["rank"]) == 1
    assert abs(float(res_pd[res_pd["period"] == "Q1"]["share_pct"].sum()) - 100.0) < 1e-6


def test_compute_decomposition_tree_unique_nodes_and_empty() -> None:
    df = pl.DataFrame(
        {
            "country": ["US", "US", "ES", "ES"],
            "category": ["Software", "Hardware", "Software", "Hardware"],
            "revenue": [200.0, 100.0, 150.0, 50.0],
        }
    )
    tree = compute_decomposition_tree(df, metric="revenue", dimensions=["country", "category"])
    assert "Total" in tree.nodes
    assert tree.nodes["Total"].value == 500.0
    # Shared leaf label "Software" under US vs ES must produce distinct node IDs
    assert "US · Software" in tree.nodes
    assert "ES · Software" in tree.nodes
    assert len(tree.edges) == 6

    empty_tree = compute_decomposition_tree(df.head(0), metric="revenue", dimensions=["country"])
    assert empty_tree.nodes == {}
    assert empty_tree.edges.empty


def test_compute_scorecard_rows_directions_and_zero_target() -> None:
    df = pd.DataFrame(
        {
            "revenue": [50.0, 60.0, 70.0, 80.0],
            "cost": [10.0, 10.0, 10.0, 10.0],
        }
    )
    rows = compute_scorecard_rows(
        df,
        goals=[
            {"metric": "revenue", "target": 260.0, "owner": "Sales"},
            {"metric": "cost", "target": 30.0, "direction": "below", "owner": "Ops"},
            {"metric": "cost", "target": 0.0, "direction": "below"},
        ],
    )
    assert rows.loc[0, "status"] == "On Track"
    assert rows.loc[1, "status"] == "Off Track"  # 40 > 30 and 30/40 = 75% < 85%
    assert rows.loc[2, "attainment_pct"] == 0.0


def test_phase_b_and_c_components_render_without_exceptions() -> None:
    script = """
import pandas as pd
import polars as pl
import streamlit_analytics_ui as sau

df = sau.load_sample_data(n_rows=160).with_columns(pl.col("date").dt.strftime("%Y-%m").alias("month"))

sau.gauge_explorer(df, column="revenue", target=50_000, warn_threshold=40_000, critical_threshold=60_000)
sau.gauge_explorer(value=72.5, max_value=100.0, target=80.0, key_prefix="gauge_scalar")
sau.combo_explorer(df, x="country", bar_y="revenue", line_y="orders", group_by="category")
sau.ribbon_explorer(df, period="month", category="country", value="revenue")

tasks = pd.DataFrame({
    "task": ["Phase 1", "Phase 2", "Bad Task"],
    "start": ["2025-01-01", "2025-01-10", "2025-02-10"],
    "end": ["2025-01-15", "2025-01-25", "2025-02-01"],
    "team": ["Data", "BI", "QA"],
})
sau.gantt_explorer(tasks, task="task", start="start", end="end", color="team")

sau.decomposition_tree(df, metric="revenue", dimensions=["country", "category"], top_n=2, view="Tree", key_prefix="dt_tree")
sau.decomposition_tree(df, metric="revenue", dimensions=["country", "category"], top_n=2, view="Sankey", key_prefix="dt_sankey")

sau.scorecard_explorer(
    df,
    goals=[
        {"metric": "revenue", "label": "Revenue", "target": 100_000, "owner": "Sales"},
        {"metric": "orders", "label": "Orders", "target": 2_000, "owner": "Ops"},
    ],
)
"""
    at = AppTest.from_string(script, default_timeout=45).run()
    assert not at.exception, at.exception
