"""Enterprise security: PII detection, masking, and role-based access control (RBAC)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from streamlit_analytics_ui.adapters.dataframe import detect_backend, get_schema

_PII_PATTERNS: dict[str, re.Pattern[str]] = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "credit_card": re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
    "iban": re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b"),
    "ssn_like": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
}

_SENSITIVE_COLUMN_NAMES: frozenset[str] = frozenset(
    {
        "full_name",
        "first_name",
        "last_name",
        "address",
        "phone",
        "phone_number",
        "dni",
        "passport",
        "tax_id",
        "account_number",
        "birth_date",
        "dob",
    }
)


@dataclass(frozen=True)
class AccessPolicy:
    """Role-based access control policy for DataFrames and UI components."""

    role: str
    hidden_columns: frozenset[str] = field(default_factory=frozenset)
    allow_export: bool = True
    mask_pii_columns: bool = True


def detect_pii_columns(data: Any, sample_size: int = 200) -> dict[str, list[str]]:
    """Scan string/categorical columns for common PII patterns (email, card, IBAN, SSN)."""
    backend = detect_backend(data)
    findings: dict[str, list[str]] = {}

    for col in get_schema(data):
        if col.kind != "categorical":
            continue
        if backend == "pandas":
            vals = data[col.name].dropna().astype(str).head(sample_size).tolist()
        else:
            vals = data[col.name].drop_nulls().cast(str).head(sample_size).to_list()

        matched = [
            pii_type
            for pii_type, pat in _PII_PATTERNS.items()
            if any(pat.search(v) for v in vals)
        ]
        if col.name.strip().lower() in _SENSITIVE_COLUMN_NAMES:
            matched.append("sensitive_column_name")
        if matched:
            findings[col.name] = matched
    return findings


def _mask_value(val: Any) -> Any:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return val
    s = str(val)
    if "@" in s:
        user, _, domain = s.partition("@")
        return f"{user[:2]}***@{domain}" if len(user) > 2 else f"***@{domain}"
    if len(s) <= 4:
        return "****"
    return f"{'*' * (len(s) - 4)}{s[-4:]}"


def mask_pii(data: Any, columns: list[str] | None = None) -> Any:
    """Mask PII columns in a Pandas or Polars DataFrame, preserving the input type."""
    backend = detect_backend(data)
    target_cols = columns if columns is not None else list(detect_pii_columns(data).keys())
    if not target_cols:
        return data

    if backend == "pandas":
        out = data.copy()
        for col in target_cols:
            if col in out.columns:
                out[col] = out[col].map(_mask_value)
        return out

    import polars as pl

    exprs = [
        pl.col(c).cast(pl.Utf8).map_elements(_mask_value, return_dtype=pl.Utf8).alias(c)
        for c in target_cols
        if c in data.columns
    ]
    return data.with_columns(exprs) if exprs else data


def apply_access_policy(data: Any, policy: AccessPolicy) -> Any:
    """Apply RBAC column hiding and optional PII masking to a DataFrame."""
    backend = detect_backend(data)
    out = data
    if policy.hidden_columns:
        if backend == "pandas":
            keep = [c for c in out.columns if str(c) not in policy.hidden_columns]
            out = out[keep]
        else:
            keep = [c for c in out.columns if c not in policy.hidden_columns]
            out = out.select(keep)

    if policy.mask_pii_columns:
        out = mask_pii(out)
    return out
