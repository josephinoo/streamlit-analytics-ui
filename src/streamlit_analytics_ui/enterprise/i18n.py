"""Internationalization (EN/ES/PT) and regional number/currency formatting."""

from __future__ import annotations

_TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "filters": "Filters",
        "reset": "Reset",
        "export": "Export",
        "certified": "Certified Metric",
        "showing_rows": "Showing rows",
    },
    "es": {
        "filters": "Filtros",
        "reset": "Reiniciar",
        "export": "Exportar",
        "certified": "Métrica Certificada",
        "showing_rows": "Mostrando filas",
    },
    "pt": {
        "filters": "Filtros",
        "reset": "Redefinir",
        "export": "Exportar",
        "certified": "Métrica Certificada",
        "showing_rows": "Mostrando linhas",
    },
}


def t(key: str, lang: str = "en") -> str:
    """Translate a UI key into EN, ES, or PT (falls back to EN)."""
    bundle = _TRANSLATIONS.get(lang, _TRANSLATIONS["en"])
    return bundle.get(key, _TRANSLATIONS["en"].get(key, key))


def format_number(val: float, locale: str = "en", currency: str | None = None) -> str:
    """Format a number with compact suffixes and regional decimal/thousand separators."""
    if abs(val) >= 1_000_000:
        num_str = f"{val / 1_000_000:,.2f}M"
    elif abs(val) >= 1_000:
        num_str = f"{val:,.1f}"
    else:
        num_str = f"{val:,.2f}"

    if locale in ("es", "pt"):
        num_str = num_str.replace(",", "_").replace(".", ",").replace("_", ".")

    if currency:
        return f"{currency}{num_str}"
    return num_str
