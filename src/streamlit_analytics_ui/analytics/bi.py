"""Pure analytical computations for BI visuals (ribbon, decomposition tree, scorecard)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import pandas as pd

from streamlit_analytics_ui.adapters.dataframe import row_count, to_pandas, validate_columns
from streamlit_analytics_ui.analytics.metrics import AggFunc, compute_metric_summary


@dataclass(frozen=True)
class DecompositionNode:
    """Single node inside a hierarchical metric decomposition tree."""

    node_id: str
    label: str
    dimension: str
    value: float
    pct_of_total: float
    pct_of_parent: float


@dataclass(frozen=True)
class DecompositionTreeResult:
    """Computed decomposition tree nodes and edge DataFrame."""

    nodes: dict[str, DecompositionNode]
    edges: pd.DataFrame


def _agg_series(series: pd.Series, agg: Literal["sum", "mean", "count"]) -> float:
    if series.empty:
        return 0.0
    if agg == "sum":
        return float(series.sum())
    if agg == "mean":
        return float(series.mean())
    if agg == "count":
        return float(series.count())
    raise ValueError(f"Unsupported aggregation: {agg}")


def compute_ribbon_ranks(
    data: Any,
    period: str,
    category: str,
    value: str,
    top_n: int = 8,
) -> pd.DataFrame:
    """Compute per-period rank and share percentage for the top-N categories."""
    validate_columns(data, [period, category, value])
    cols = [period, category, value]
    if row_count(data) == 0:
        return pd.DataFrame(columns=[period, category, value, "rank", "share_pct"])

    pdf = to_pandas(data, cols).dropna(subset=[period, category, value])
    if pdf.empty:
        return pd.DataFrame(columns=[period, category, value, "rank", "share_pct"])

    pdf[category] = pdf[category].astype(str)
    top_cats = (
        pdf.groupby(category, as_index=False)[value]
        .sum()
        .sort_values(value, ascending=False)
        .head(max(1, top_n))[category]
        .tolist()
    )
    filtered = pdf[pdf[category].isin(top_cats)]
    grouped = filtered.groupby([period, category], as_index=False)[value].sum()

    periods = sorted(grouped[period].unique().tolist())
    full_index = pd.MultiIndex.from_product([periods, top_cats], names=[period, category])
    complete = (
        grouped.set_index([period, category])
        .reindex(full_index, fill_value=0.0)
        .reset_index()
    )

    complete["rank"] = (
        complete.groupby(period)[value]
        .rank(method="first", ascending=False)
        .astype(int)
    )
    period_totals = complete.groupby(period)[value].transform("sum")
    complete["share_pct"] = complete[value].where(period_totals == 0, (complete[value] / period_totals) * 100.0)
    complete.loc[period_totals == 0, "share_pct"] = 0.0
    return complete.sort_values([period, "rank"]).reset_index(drop=True)


def compute_decomposition_tree(
    data: Any,
    metric: str,
    dimensions: list[str],
    agg: Literal["sum", "mean", "count"] = "sum",
    top_n: int = 4,
) -> DecompositionTreeResult:
    """Build a multi-level metric decomposition tree across ordered dimensions."""
    clean_dims = list(dict.fromkeys(dimensions))
    validate_columns(data, [metric, *clean_dims])
    empty_edges = pd.DataFrame(columns=["source", "target", "label", "weight"])
    if row_count(data) == 0:
        return DecompositionTreeResult(nodes={}, edges=empty_edges)

    pdf = to_pandas(data, [metric, *clean_dims]).dropna(subset=[metric])
    if pdf.empty:
        return DecompositionTreeResult(nodes={}, edges=empty_edges)

    total = _agg_series(pdf[metric], agg)
    root_id = "Total"
    nodes: dict[str, DecompositionNode] = {
        root_id: DecompositionNode(
            node_id=root_id,
            label="Total",
            dimension="Total",
            value=total,
            pct_of_total=100.0 if total != 0 else 0.0,
            pct_of_parent=100.0 if total != 0 else 0.0,
        )
    }
    edge_rows: list[dict[str, Any]] = []
    frontier: list[tuple[str, pd.DataFrame, float]] = [(root_id, pdf, total)]

    for dim in clean_dims:
        next_frontier: list[tuple[str, pd.DataFrame, float]] = []
        for parent_id, subset, parent_val in frontier:
            work = subset.copy()
            work[dim] = work[dim].fillna("Unknown").astype(str)
            grouped = (
                work.groupby(dim, as_index=False)[metric]
                .agg(agg)
                .sort_values(metric, ascending=False)
                .head(max(1, top_n))
            )
            for row in grouped.itertuples(index=False):
                cat_val = str(getattr(row, dim))
                child_val = float(getattr(row, metric))
                node_id = cat_val if parent_id == root_id else f"{parent_id} · {cat_val}"
                pct_total = (child_val / total * 100.0) if total != 0 else 0.0
                pct_parent = (child_val / parent_val * 100.0) if parent_val != 0 else 0.0
                nodes[node_id] = DecompositionNode(
                    node_id=node_id,
                    label=cat_val,
                    dimension=dim,
                    value=child_val,
                    pct_of_total=pct_total,
                    pct_of_parent=pct_parent,
                )
                edge_rows.append(
                    {
                        "source": parent_id,
                        "target": node_id,
                        "label": f"{pct_parent:.1f}%",
                        "weight": max(child_val, 0.0),
                    }
                )
                next_frontier.append((node_id, work[work[dim] == cat_val], child_val))
        frontier = next_frontier

    edges = pd.DataFrame(edge_rows) if edge_rows else empty_edges
    return DecompositionTreeResult(nodes=nodes, edges=edges)


def compute_scorecard_rows(
    data: Any,
    goals: list[dict[str, Any]],
    date_column: str | None = None,
    at_risk_pct: float = 85.0,
) -> pd.DataFrame:
    """Evaluate goal definitions against `data` and return a scorecard summary DataFrame."""
    cols = ["goal", "owner", "current", "target", "attainment_pct", "delta_pct", "status", "trend"]
    if not goals or row_count(data) == 0:
        return pd.DataFrame(columns=cols)

    rows: list[dict[str, Any]] = []
    for g in goals:
        metric = str(g["metric"])
        label = str(g.get("label") or metric.replace("_", " ").title())
        agg: AggFunc = g.get("agg", "sum")
        target = float(g.get("target", 0.0))
        owner = str(g.get("owner", ""))
        direction = str(g.get("direction", "above"))

        summary = compute_metric_summary(
            data=data,
            column=metric,
            agg=agg,
            comparison="previous_period",
            date_column=date_column,
            target=target if target != 0 else None,
        )
        current = float(summary.value)
        if direction == "below":
            if target == 0:
                attainment = 100.0 if current <= 0 else 0.0
            elif current <= 0:
                attainment = 100.0
            else:
                attainment = min(200.0, (target / current) * 100.0)
            if current <= target:
                status = "On Track"
            elif attainment >= at_risk_pct:
                status = "At Risk"
            else:
                status = "Off Track"
        else:
            if target == 0:
                attainment = 100.0 if current >= 0 else 0.0
            else:
                attainment = (current / target) * 100.0
            if current >= target:
                status = "On Track"
            elif attainment >= at_risk_pct:
                status = "At Risk"
            else:
                status = "Off Track"

        rows.append(
            {
                "goal": label,
                "owner": owner,
                "current": round(current, 2),
                "target": round(target, 2),
                "attainment_pct": round(max(0.0, attainment), 1),
                "delta_pct": round(summary.delta_pct, 1) if summary.delta_pct is not None else None,
                "status": status,
                "trend": summary.sparkline or [],
            }
        )
    return pd.DataFrame(rows, columns=cols)
