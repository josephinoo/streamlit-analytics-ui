"""Sample dataset generator for demos, documentation, and tests."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
import pandas as pd


def load_sample_data(
    n_rows: int = 5_000,
    seed: int = 42,
    backend: Literal["polars", "pandas"] = "polars",
) -> Any:
    """Generate a realistic e-commerce analytics dataset (Polars by default).

    Includes dates, countries, categories, revenue, profit, orders, customers,
    controlled missing values, and a few injected anomalies.
    """
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=365, freq="D")
    sampled_dates = rng.choice(dates, size=n_rows)

    countries = rng.choice(
        ["United States", "Germany", "United Kingdom", "Canada", "Spain", "Japan"],
        size=n_rows,
        p=[0.35, 0.18, 0.17, 0.12, 0.10, 0.08],
    )
    categories = rng.choice(
        ["Software", "Hardware", "Services", "Training"],
        size=n_rows,
        p=[0.40, 0.25, 0.25, 0.10],
    )
    channels = rng.choice(["Organic", "Paid Search", "Partner", "Direct"], size=n_rows)

    orders = rng.integers(1, 25, size=n_rows).astype(float)
    unit_price = rng.lognormal(mean=4.2, sigma=0.55, size=n_rows)
    revenue = np.round(orders * unit_price, 2)
    margin = rng.uniform(0.18, 0.52, size=n_rows)
    profit = np.round(revenue * margin, 2)
    customers = np.maximum(1, np.round(orders * rng.uniform(0.6, 1.0, size=n_rows))).astype(int)

    # Inject a few realistic anomalies
    if n_rows >= 50:
        anomaly_idx = rng.choice(n_rows, size=max(3, n_rows // 250), replace=False)
        revenue[anomaly_idx] *= rng.uniform(6.0, 12.0, size=len(anomaly_idx))
        profit[anomaly_idx] = np.round(revenue[anomaly_idx] * 0.45, 2)

    df = pd.DataFrame(
        {
            "date": pd.to_datetime(sampled_dates),
            "country": countries,
            "category": categories,
            "channel": channels,
            "revenue": revenue,
            "profit": profit,
            "orders": orders,
            "customers": customers,
        }
    ).sort_values("date", kind="mergesort").reset_index(drop=True)

    # Inject ~1.5% missing values in channel and profit for profiling/quality demos
    if n_rows >= 20:
        null_mask = rng.random(n_rows) < 0.015
        df.loc[null_mask, "channel"] = None
        null_profit = rng.random(n_rows) < 0.01
        df.loc[null_profit, "profit"] = np.nan

    if backend == "pandas":
        return df

    import polars as pl

    return pl.from_pandas(df)
