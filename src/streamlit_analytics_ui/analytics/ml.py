"""Machine learning feature & evaluation analytics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from streamlit_analytics_ui.adapters.dataframe import (
    get_columns_by_kind,
    to_pandas,
    validate_columns,
)


@dataclass(frozen=True)
class ClassificationSummary:
    """Classification metrics and confusion matrix."""

    accuracy: float
    precision_macro: float
    recall_macro: float
    f1_macro: float
    confusion_matrix: pd.DataFrame
    class_distribution: pd.Series


def compute_feature_importance(
    data: Any,
    target: str,
    features: list[str] | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    """Compute feature importance against a numeric target.

    Uses scikit-learn RandomForestRegressor if available, otherwise falls back
    to absolute Pearson correlation.
    """
    validate_columns(data, [target])
    num_cols = features if features is not None else get_columns_by_kind(data, "numeric")
    num_cols = [c for c in num_cols if c != target]
    if not num_cols:
        return pd.DataFrame(columns=["feature", "importance", "method"])

    pdf = to_pandas(data, [*num_cols, target]).dropna()
    if len(pdf) < 5:
        return pd.DataFrame(columns=["feature", "importance", "method"])

    x = pdf[num_cols]
    y = pdf[target]

    try:
        from sklearn.ensemble import RandomForestRegressor

        rf = RandomForestRegressor(n_estimators=50, max_depth=8, random_state=seed, n_jobs=-1)
        rf.fit(x, y)
        imp = rf.feature_importances_
        method = "random_forest"
    except ImportError:
        corrs = x.corrwith(y).abs().fillna(0.0)
        total = float(corrs.sum())
        imp = (corrs / total).to_numpy() if total > 0 else np.zeros(len(num_cols))
        method = "abs_correlation"

    return (
        pd.DataFrame({"feature": num_cols, "importance": imp, "method": method})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )


def evaluate_classification(y_true: Any, y_pred: Any) -> ClassificationSummary:
    """Compute classification metrics and confusion matrix."""
    y_t = pd.Series(y_true).reset_index(drop=True)
    y_p = pd.Series(y_pred).reset_index(drop=True)
    if len(y_t) != len(y_p) or len(y_t) == 0:
        raise ValueError("y_true and y_pred must be non-empty and of equal length.")

    cm = pd.crosstab(y_t, y_p, rownames=["Actual"], colnames=["Predicted"])
    accuracy = float((y_t == y_p).mean())

    labels = sorted(set(y_t.unique()).union(set(y_p.unique())), key=str)
    precisions, recalls, f1s = [], [], []
    for lbl in labels:
        tp = int(((y_t == lbl) & (y_p == lbl)).sum())
        fp = int(((y_t != lbl) & (y_p == lbl)).sum())
        fn = int(((y_t == lbl) & (y_p != lbl)).sum())
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        precisions.append(prec)
        recalls.append(rec)
        f1s.append(f1)

    return ClassificationSummary(
        accuracy=round(accuracy, 4),
        precision_macro=round(float(np.mean(precisions)), 4),
        recall_macro=round(float(np.mean(recalls)), 4),
        f1_macro=round(float(np.mean(f1s)), 4),
        confusion_matrix=cm,
        class_distribution=y_t.value_counts(),
    )
