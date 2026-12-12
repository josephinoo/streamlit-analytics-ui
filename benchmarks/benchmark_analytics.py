"""Performance benchmarks for streamlit-analytics-ui at 10K, 100K, and 1M rows."""

from __future__ import annotations

import time

import polars as pl

from streamlit_analytics_ui.analytics.anomalies import detect_anomalies
from streamlit_analytics_ui.analytics.metrics import compute_metric_summary
from streamlit_analytics_ui.analytics.profiling import profile_dataset
from streamlit_analytics_ui.analytics.statistics import compute_correlation_matrix
from streamlit_analytics_ui.datasets.sample import load_sample_data


def run_benchmark(n_rows: int) -> None:
    t0 = time.perf_counter()
    pdf = load_sample_data(n_rows=n_rows, backend="pandas")
    pldf = pl.from_pandas(pdf)
    gen_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    compute_metric_summary(pdf, "revenue", comparison="previous_period")
    kpi_pd = time.perf_counter() - t1

    t2 = time.perf_counter()
    compute_metric_summary(pldf, "revenue", comparison="previous_period")
    kpi_pl = time.perf_counter() - t2

    t3 = time.perf_counter()
    profile_dataset(pdf)
    prof_pd = time.perf_counter() - t3

    t4 = time.perf_counter()
    profile_dataset(pldf)
    prof_pl = time.perf_counter() - t4

    t5 = time.perf_counter()
    compute_correlation_matrix(pdf)
    corr_pd = time.perf_counter() - t5

    t6 = time.perf_counter()
    detect_anomalies(pdf, "revenue", method="zscore")
    anom_pd = time.perf_counter() - t6

    print(
        f"rows={n_rows:>9,} | gen={gen_time:.3f}s | "
        f"kpi(pd={kpi_pd:.3f}s, pl={kpi_pl:.3f}s) | "
        f"profile(pd={prof_pd:.3f}s, pl={prof_pl:.3f}s) | "
        f"corr={corr_pd:.3f}s | zscore={anom_pd:.3f}s"
    )


if __name__ == "__main__":
    for size in (10_000, 100_000, 1_000_000):
        run_benchmark(size)
