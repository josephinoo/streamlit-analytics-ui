"""Custom exceptions for streamlit-analytics-ui."""


class AnalyticsUIError(Exception):
    """Base exception for all streamlit-analytics-ui errors."""


class UnsupportedDataFrameError(AnalyticsUIError):
    """Raised when an unsupported data object is passed instead of Pandas/Polars DataFrame."""


class InvalidColumnError(AnalyticsUIError):
    """Raised when a requested column does not exist or has an incompatible type."""


class EmptyDataError(AnalyticsUIError):
    """Raised when an operation cannot proceed on an empty DataFrame."""
