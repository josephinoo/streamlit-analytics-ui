"""Extensible anomaly detection algorithms (separated from UI)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

from streamlit_analytics_ui.adapters.dataframe import to_numpy_1d, validate_columns

AnomalyMethod = Literal["zscore", "iqr", "isolation_forest", "lof"]


@dataclass(frozen=True)
class AnomalyResult:
    """Structured output of an anomaly detection run."""

    method: AnomalyMethod
    column: str
    total_points: int
    anomaly_count: int
    anomaly_pct: float
    mask: np.ndarray  # boolean array of length total_points
    scores: np.ndarray  # numeric anomaly score
    summary: str
    caveat: str = (
        "Statistical or ML anomaly flags indicate unusual observations relative to the "
        "chosen model/threshold, not guaranteed errors or causal defects."
    )


def detect_anomalies(
    data: Any,
    column: str,
    method: AnomalyMethod = "zscore",
    threshold: float = 3.0,
    contamination: float = 0.02,
    seed: int = 42,
) -> AnomalyResult:
    """Detect anomalies on a numeric column using Z-score, IQR, Isolation Forest, or LOF."""
    validate_columns(data, [column])
    arr = to_numpy_1d(data, column, dropna=True).astype(float)
    n = len(arr)

    if n < 4:
        mask = np.zeros(n, dtype=bool)
        scores = np.zeros(n, dtype=float)
        return AnomalyResult(
            method=method,
            column=column,
            total_points=n,
            anomaly_count=0,
            anomaly_pct=0.0,
            mask=mask,
            scores=scores,
            summary=f"Insufficient data ({n} points) for {method} anomaly detection.",
        )

    if method == "zscore":
        mean = float(np.mean(arr))
        std = float(np.std(arr, ddof=1))
        if std == 0:
            scores = np.zeros(n, dtype=float)
            mask = np.zeros(n, dtype=bool)
        else:
            scores = np.abs((arr - mean) / std)
            mask = scores > threshold
    elif method == "iqr":
        q25, q75 = np.percentile(arr, [25, 75])
        iqr = float(q75 - q25)
        if iqr == 0:
            scores = np.zeros(n, dtype=float)
            mask = np.zeros(n, dtype=bool)
        else:
            lower = q25 - threshold * iqr
            upper = q75 + threshold * iqr
            dist = np.maximum(lower - arr, arr - upper)
            scores = np.maximum(0.0, dist / iqr)
            mask = (arr < lower) | (arr > upper)
    elif method in ("isolation_forest", "lof"):
        try:
            from sklearn.ensemble import IsolationForest
            from sklearn.neighbors import LocalOutlierFactor
        except ImportError as exc:
            raise ImportError(
                f"scikit-learn is required for '{method}'. "
                "Install with: pip install 'streamlit-analytics-ui[ml]'"
            ) from exc

        x = arr.reshape(-1, 1)
        if method == "isolation_forest":
            model = IsolationForest(contamination=contamination, random_state=seed)
            preds = model.fit_predict(x)
            scores = -model.decision_function(x)
            mask = preds == -1
        else:
            n_neighbors = min(20, max(2, n - 1))
            model_lof = LocalOutlierFactor(n_neighbors=n_neighbors, contamination=contamination)
            preds = model_lof.fit_predict(x)
            scores = -model_lof.negative_outlier_factor_
            mask = preds == -1
    else:
        raise ValueError(f"Unsupported anomaly method: {method}")

    count = int(np.sum(mask))
    pct = (count / n) * 100.0 if n > 0 else 0.0
    summary = (
        f"Detected {count:,} anomalies ({pct:.2f}% of {n:,} non-null observations) "
        f"in '{column}' using {method}."
    )
    return AnomalyResult(
        method=method,
        column=column,
        total_points=n,
        anomaly_count=count,
        anomaly_pct=round(pct, 2),
        mask=mask,
        scores=scores,
        summary=summary,
    )
