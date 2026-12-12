"""Tests for theme presets, custom theme builder, and TOML rendering."""

import tomllib
from pathlib import Path

import pytest

from streamlit_analytics_ui import (
    create_theme,
    export_theme_toml,
    get_theme,
    list_themes,
    render_theme_toml,
)


def test_builtin_presets_available() -> None:
    names = list_themes()
    assert set(names) == {"nimbus", "ivory", "cairn_lab", "cairn"}
    for name in names:
        spec = get_theme(name)
        assert spec.name == name
        assert len(spec.light.categorical) == 8
        assert len(spec.dark.categorical) == 8

    with pytest.raises(ValueError, match="Unknown theme"):
        get_theme("nonexistent")


def test_create_custom_theme_does_not_mutate_base() -> None:
    base_before = get_theme("nimbus").light.primary
    custom = create_theme(
        "acme_brand",
        base="nimbus",
        primary_light="#0F62FE",
        primary_dark="#4589FF",
        button_radius="full",
    )
    assert custom.name == "acme_brand"
    assert custom.light.primary == "#0F62FE"
    assert custom.dark.primary == "#4589FF"
    assert custom.button_radius == "full"
    assert get_theme("nimbus").light.primary == base_before


def test_render_and_export_valid_toml(tmp_path: Path) -> None:
    for name in list_themes():
        toml_str = render_theme_toml(name)
        parsed = tomllib.loads(toml_str)
        assert "theme" in parsed
        assert "light" in parsed["theme"]
        assert "dark" in parsed["theme"]

    out_file = tmp_path / ".streamlit" / "config.toml"
    written = export_theme_toml(out_file, theme="cairn_lab")
    assert written.is_file()
    parsed_file = tomllib.loads(written.read_text(encoding="utf-8"))
    assert parsed_file["theme"]["buttonRadius"] == "full"
