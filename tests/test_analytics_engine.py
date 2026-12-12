"""Tests for pure analytics engine modules."""

import numpy as np
import pandas as pd

from streamlit_analytics_ui.analytics.ai import (
    CHAT_TOOL_SCHEMAS,
    answer_data_question,
    generate_insights,
    plan_data_response,
)
from streamlit_analytics_ui.analytics.anomalies import detect_anomalies
from streamlit_analytics_ui.analytics.metrics import compute_metric_summary
from streamlit_analytics_ui.analytics.ml import (
    compute_feature_importance,
    evaluate_classification,
)
from streamlit_analytics_ui.analytics.profiling import profile_dataset
from streamlit_analytics_ui.analytics.quality import (
    detect_distribution_drift,
    evaluate_data_quality,
)
from streamlit_analytics_ui.analytics.statistics import (
    compare_two_groups,
    compute_correlation_matrix,
    top_correlated_pairs,
)
from streamlit_analytics_ui.analytics.statistics import test_normality as check_normality
from streamlit_analytics_ui.datasets.sample import load_sample_data


def test_metrics_summary_pandas_and_polars() -> None:
    pdf = load_sample_data(n_rows=200, backend="pandas")
    pldf = load_sample_data(n_rows=200, backend="polars")

    s_pd = compute_metric_summary(pdf, "revenue", agg="sum", comparison="previous_period", target=1000.0)
    s_pl = compute_metric_summary(pldf, "revenue", agg="sum", comparison="previous_period", target=1000.0)

    assert abs(s_pd.value - s_pl.value) < 1e-6
    assert s_pd.delta is not None
    assert s_pd.sparkline is not None and len(s_pd.sparkline) > 0
    assert s_pd.target_attainment_pct is not None


def test_profiling_and_quality_on_empty_and_populated() -> None:
    empty = pd.DataFrame({"a": pd.Series(dtype="float64")})
    ov_empty, prof_empty = profile_dataset(empty)
    assert ov_empty.rows == 0
    assert prof_empty == []

    q_empty = evaluate_data_quality(empty)
    assert q_empty.score == 0.0

    df = load_sample_data(n_rows=300)
    ov, profs = profile_dataset(df)
    assert ov.rows == 300
    assert ov.columns == 8
    assert len(profs) == 8

    q = evaluate_data_quality(df)
    assert 0.0 <= q.score <= 100.0


def test_statistics_correlation_normality_and_hypothesis() -> None:
    df = load_sample_data(n_rows=300)
    corr = compute_correlation_matrix(df, method="pearson")
    assert not corr.empty
    pairs = top_correlated_pairs(corr, top_n=3)
    assert len(pairs) == 3

    norm = check_normality(df, "revenue")
    assert norm.test_name == "Shapiro-Wilk"

    res = compare_two_groups(df, "revenue", "category", "Software", "Hardware", parametric=False)
    assert res.test_name == "Mann-Whitney U"
    assert 0.0 <= res.p_value <= 1.0


def test_anomaly_detection_methods() -> None:
    df = load_sample_data(n_rows=300)
    for method in ("zscore", "iqr", "isolation_forest", "lof"):
        res = detect_anomalies(df, "revenue", method=method)  # type: ignore[arg-type]
        assert res.total_points > 0
        assert len(res.mask) == res.total_points


def test_drift_ml_and_ai_insights() -> None:
    df = load_sample_data(n_rows=300)
    drift = detect_distribution_drift(df[:150], df[150:], columns=["revenue"])
    assert len(drift) == 1

    fi = compute_feature_importance(df, target="revenue")
    assert not fi.empty

    y_true = np.array([0, 1, 0, 1, 1, 0])
    y_pred = np.array([0, 1, 0, 0, 1, 1])
    cls = evaluate_classification(y_true, y_pred)
    assert 0.0 <= cls.accuracy <= 1.0

    insights = generate_insights(df)
    assert len(insights) >= 1

    assert "rows" in answer_data_question(df, "Summarize this dataset")
    assert "Data Quality Score" in answer_data_question(df, "Check data quality")
    assert "Top Correlated Pairs" in answer_data_question(df, "Show correlations")
    assert "anomalies" in answer_data_question(df, "Detect anomalies in revenue")
    assert "revenue" in answer_data_question(df, "Total revenue by country")

    assert len(CHAT_TOOL_SCHEMAS) == 8
    assert plan_data_response(df, "Show distribution of revenue").tool_calls[0].name == "render_distribution"
    assert plan_data_response(df, "Show correlations").tool_calls[0].name == "render_correlation"
    assert plan_data_response(df, "Detect anomalies in revenue").tool_calls[0].name == "render_anomalies"
    assert plan_data_response(df, "Check data quality").tool_calls[0].name == "render_data_quality"
    assert plan_data_response(df, "Show revenue trend over time").tool_calls[0].name == "render_time_series"
