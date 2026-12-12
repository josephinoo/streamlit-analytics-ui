"""Banking & Enterprise Compliance BI Example (RBAC, PII masking, certified KPIs, Audit)."""

import pandas as pd
import streamlit as st

import streamlit_analytics_ui as sau

st.set_page_config(
    page_title="Banking Compliance BI",
    page_icon=":material/account_balance:",
    layout="wide",
)

df = pd.DataFrame(
    {
        "customer_email": ["ana@bank.com", "luis@corp.es", "maria@fin.org", "carlos@biz.com"],
        "iban": ["ES9121000418450200051332", "DE89370400440532013000", "ES12345678901234567890", "FR7630006000011234567890189"],
        "country": ["Spain", "Germany", "Spain", "France"],
        "volume_eur": [125_000.0, 340_500.0, 89_200.0, 210_000.0],
        "risk_score": [0.12, 0.45, 0.08, 0.31],
    }
)

audit = sau.InMemoryAuditLogger()

with sau.analytics_dashboard("Banking Compliance BI", theme="cairn"):
    role = st.segmented_control("Active Role", ["Analyst (Masked)", "Compliance Officer"], default="Analyst (Masked)") or "Analyst (Masked)"
    policy = sau.AccessPolicy(
        role=role,
        hidden_columns=frozenset({"risk_score"}) if role == "Analyst (Masked)" else frozenset(),
        allow_export=(role == "Compliance Officer"),
        mask_pii_columns=(role == "Analyst (Masked)"),
    )

    c1, c2 = st.columns(2)
    with c1:
        sau.kpi_card(
            df,
            "volume_eur",
            label="Total Volume",
            certified=True,
            definition="Audited sum of settled EUR volume.",
            currency="€",
            locale="es",
        )
    with c2:
        sau.kpi_card(
            df,
            "risk_score",
            label="Avg Risk Score",
            agg="mean",
            certified=True,
            definition="Mean internal credit risk score.",
        )

    sau.data_table(
        df,
        title="Customer Ledger",
        policy=policy,
        audit_logger=audit,
        classification="CONFIDENTIAL",
        export_format="parquet",
    )
