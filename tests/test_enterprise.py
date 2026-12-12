"""Tests for all 5 Enterprise & Banking pillars."""

import json
from pathlib import Path

import pandas as pd
import polars as pl
from streamlit.testing.v1 import AppTest

import streamlit_analytics_ui as sau


def test_pii_detection_masking_and_rbac_pandas_and_polars() -> None:
    pdf = pd.DataFrame(
        {
            "email": ["alice@bank.com", "bob@corp.com"],
            "iban": ["ES9121000418450200051332", "DE89370400440532013000"],
            "secret_score": [0.9, 0.2],
            "amount": [100.0, 200.0],
        }
    )
    findings = sau.detect_pii_columns(pdf)
    assert "email" in findings
    assert "iban" in findings

    policy = sau.AccessPolicy(
        role="analyst",
        hidden_columns=frozenset({"secret_score"}),
        allow_export=False,
        mask_pii_columns=True,
    )
    secured_pd = sau.apply_access_policy(pdf, policy)
    assert "secret_score" not in secured_pd.columns
    assert "@" in secured_pd["email"].iloc[0]
    assert "alice" not in secured_pd["email"].iloc[0]

    pldf = pl.from_pandas(pdf)
    secured_pl = sau.apply_access_policy(pldf, policy)
    assert isinstance(secured_pl, pl.DataFrame)
    assert "secret_score" not in secured_pl.columns
    assert "alice" not in secured_pl["email"][0]


def test_audit_logger_export_lazy_and_i18n(tmp_path: Path) -> None:
    log_path = tmp_path / "audit.jsonl"
    logger = sau.JsonLineAuditLogger(log_path)
    logger.log(sau.AuditEvent(action="export_data", actor="auditor", resource="ledger"))
    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["action"] == "export_data"

    lf = pl.LazyFrame({"a": [1, 2, 3, 4, 5]})
    collected = sau.collect_lazy(lf, max_rows=3)
    assert isinstance(collected, pl.DataFrame)
    assert len(collected) == 3

    payload, fname, _ = sau.export_dataframe(collected, fmt="parquet", classification="INTERNAL")
    assert fname == "internal_export.parquet"
    assert len(payload) > 0

    assert sau.t("certified", lang="es") == "Métrica Certificada"
    assert sau.format_number(1234.5, locale="es", currency="€") == "€1.234,5"


def test_banking_compliance_example_renders() -> None:
    app_path = Path(__file__).resolve().parent.parent / "examples" / "banking_compliance_bi.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception


def test_ask_ai_masks_pii_before_external_provider() -> None:
    df = pd.DataFrame({"email": ["secret@bank.com"], "amount": [500.0]})
    seen: list[str] = []

    class MockProvider:
        def answer(self, data: pd.DataFrame, question: str, history: list[dict[str, str]]) -> str:
            seen.append(str(data["email"].iloc[0]))
            return "ok"

    sau.answer_data_question(df, "Summarize", provider=MockProvider())
    assert len(seen) == 1
    assert "secret@bank.com" not in seen[0]
    assert "***@bank.com" in seen[0]


def test_sensitive_column_name_pii_detection() -> None:
    df = pd.DataFrame({"full_name": ["Ana Perez"], "dni": ["12345678A"], "country": ["Spain"]})
    findings = sau.detect_pii_columns(df)
    assert "full_name" in findings
    assert "dni" in findings
    assert "country" not in findings
    masked = sau.mask_pii(df)
    assert masked["full_name"].iloc[0] != "Ana Perez"
