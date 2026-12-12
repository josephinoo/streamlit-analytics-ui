"""Optional local AI / rule-based insight generation (zero API keys required)."""

from __future__ import annotations

from typing import Any, Protocol

from streamlit_analytics_ui.analytics.profiling import profile_dataset
from streamlit_analytics_ui.analytics.statistics import (
    compute_correlation_matrix,
    top_correlated_pairs,
)


class InsightProvider(Protocol):
    """Protocol for pluggable dataset insight generators."""

    def summarize(self, data: Any) -> list[str]:
        """Return a list of plain-language analytical insights."""
        ...


class RuleBasedInsightProvider:
    """Deterministic, local-only insight generator requiring no external API."""

    def summarize(self, data: Any) -> list[str]:
        overview, profiles = profile_dataset(data)
        if overview.rows == 0:
            return ["Dataset is empty (0 rows)."]

        insights = [
            f"Dataset contains {overview.rows:,} rows and {overview.columns} columns "
            f"({overview.missing_pct:.2f}% missing cells, {overview.duplicate_rows:,} duplicate rows)."
        ]
        if overview.constant_columns:
            insights.append(
                f"Constant columns detected (consider dropping): {', '.join(overview.constant_columns)}."
            )

        high_outliers = [
            p for p in profiles if p.outlier_count_iqr is not None and p.outlier_count_iqr > 0
        ]
        if high_outliers:
            top = max(high_outliers, key=lambda p: p.outlier_count_iqr or 0)
            insights.append(
                f"Column '{top.name}' has {top.outlier_count_iqr:,} potential IQR outliers."
            )

        corr = compute_correlation_matrix(data)
        pairs = top_correlated_pairs(corr, top_n=1)
        if not pairs.empty:
            row = pairs.iloc[0]
            insights.append(
                f"Strongest linear correlation: '{row['column_a']}' & '{row['column_b']}' "
                f"(r = {row['correlation']:.2f})."
            )
        return insights


def generate_insights(data: Any, provider: InsightProvider | None = None) -> list[str]:
    """Generate dataset insights using the given provider or the default local provider."""
    active = provider if provider is not None else RuleBasedInsightProvider()
    return active.summarize(data)
