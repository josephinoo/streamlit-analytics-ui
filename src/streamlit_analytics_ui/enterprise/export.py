"""Corporate data export (CSV, Parquet, Excel) with classification metadata."""

from __future__ import annotations

from io import BytesIO
from typing import Any, Literal

from streamlit_analytics_ui.adapters.dataframe import to_pandas

ExportFormat = Literal["csv", "parquet", "xlsx"]


def export_dataframe(
    data: Any,
    fmt: ExportFormat = "csv",
    classification: str | None = None,
) -> tuple[bytes, str, str]:
    """Serialize a Pandas or Polars DataFrame to CSV, Parquet, or Excel.

    Returns `(payload_bytes, filename, mime_type)`.
    """
    pdf = to_pandas(data)
    prefix = f"{classification.lower().replace(' ', '_')}_" if classification else ""

    if fmt == "csv":
        payload = pdf.to_csv(index=False).encode("utf-8")
        return payload, f"{prefix}export.csv", "text/csv"

    if fmt == "parquet":
        buf = BytesIO()
        pdf.to_parquet(buf, index=False)
        return buf.getvalue(), f"{prefix}export.parquet", "application/octet-stream"

    if fmt == "xlsx":
        buf = BytesIO()
        try:
            pdf.to_excel(buf, index=False)
        except ImportError as exc:
            raise ImportError(
                "openpyxl is required for Excel (.xlsx) export. Install with: pip install openpyxl"
            ) from exc
        return (
            buf.getvalue(),
            f"{prefix}export.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    raise ValueError(f"Unsupported export format: {fmt}")
