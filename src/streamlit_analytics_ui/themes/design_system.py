"""Unified design system, dual light/dark palettes, Plotly theme, and UI state helpers."""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from streamlit_analytics_ui.themes.presets import (
    THEME_PRESETS,
    ThemeSpec,
    get_theme,
    render_theme_toml,
)

_ACTIVE_THEME: ThemeSpec = THEME_PRESETS["nimbus"]

_CUSTOM_CSS = """
<style>
.sau-card {
    border: 1px solid rgba(128, 128, 128, 0.22);
    border-radius: 0.75rem;
    padding: 0.9rem 1.05rem;
    background: var(--secondary-background-color, rgba(128, 128, 128, 0.04));
    margin-bottom: 0.75rem;
}
.sau-badge {
    display: inline-block;
    padding: 0.15rem 0.5rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    border: 1px solid rgba(128, 128, 128, 0.25);
}
</style>
"""


def set_active_theme(theme: str | ThemeSpec) -> ThemeSpec:
    """Set the active ThemeSpec for the current session."""
    global _ACTIVE_THEME
    spec = get_theme(theme) if isinstance(theme, str) else theme
    _ACTIVE_THEME = spec
    with contextlib.suppress(Exception):
        st.session_state["_sau_active_theme"] = spec
    return spec


def get_active_theme() -> ThemeSpec:
    """Return the active ThemeSpec (defaults to 'nimbus')."""
    try:
        stored = st.session_state.get("_sau_active_theme")
        if isinstance(stored, ThemeSpec):
            return stored
    except Exception:
        pass
    return _ACTIVE_THEME


def _is_light_theme() -> bool:
    try:
        theme_type = getattr(st.context.theme, "type", None)
        if theme_type in ("light", "dark"):
            return bool(theme_type == "light")
    except Exception:
        pass
    try:
        base = st.get_option("theme.base")
        return bool(base != "dark")
    except Exception:
        return True


def get_active_palette() -> dict[str, Any]:
    """Return the active light or dark palette from the current ThemeSpec."""
    spec = get_active_theme()
    tokens = spec.light if _is_light_theme() else spec.dark
    return {
        "primary": tokens.primary,
        "secondary": tokens.categorical[1] if len(tokens.categorical) > 1 else tokens.primary,
        "accent": tokens.categorical[2] if len(tokens.categorical) > 2 else tokens.primary,
        "danger": "#DC2626" if _is_light_theme() else "#F87171",
        "success": "#16A34A" if _is_light_theme() else "#34D399",
        "muted": "#71727F" if _is_light_theme() else "#8E90A2",
        "border": tokens.border,
        "categorical": tokens.categorical,
    }


# Backwards-compatible default alias
PALETTE = get_active_palette()


def inject_theme() -> None:
    """Inject minimal, light/dark-compatible CSS tokens once per rerun."""
    st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)


def _extract_font_family(font_str: str) -> str:
    if font_str.startswith("'") and "'" in font_str[1:]:
        return font_str.split("'")[1]
    return "Geist, Inter, sans-serif"


def apply_plotly_theme(fig: go.Figure, title: str | None = None) -> go.Figure:
    """Apply consistent, theme-aware enterprise styling to a Plotly figure."""
    is_light = _is_light_theme()
    spec = get_active_theme()
    palette = get_active_palette()
    grid_color = "rgba(20, 21, 28, 0.07)" if is_light else "rgba(233, 233, 241, 0.08)"
    font_family = _extract_font_family(spec.font)

    fig.update_layout(
        template="plotly_white" if is_light else "plotly_dark",
        title=title,
        colorway=palette["categorical"],
        margin=dict(l=24, r=24, t=44 if title else 24, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=f"{font_family}, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor=grid_color, zeroline=False),
        yaxis=dict(gridcolor=grid_color, zeroline=False),
    )
    return fig


def export_theme_toml(
    output_path: str | Path = ".streamlit/config.toml",
    theme: str | ThemeSpec = "nimbus",
) -> Path:
    """Write a dual light/dark Streamlit theme config to `output_path`."""
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render_theme_toml(theme), encoding="utf-8")
    return dest


def render_empty_state(message: str = "No data available for the current selection.") -> None:
    """Render a clean empty-state notice."""
    st.info(message)


def render_error_state(message: str) -> None:
    """Render a clean error-state notice."""
    st.error(message)
