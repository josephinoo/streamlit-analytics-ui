"""Theme presets and custom theme builder for streamlit-analytics-ui."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ColorTokens:
    """Color tokens for a single mode (light or dark)."""

    primary: str
    background: str
    secondary_background: str
    text: str
    link: str
    border: str
    code_background: str
    code_text: str
    categorical: list[str]
    dataframe_border: str
    dataframe_header_bg: str
    dataframe_header_text: str


@dataclass(frozen=True)
class ThemeSpec:
    """Complete dual light/dark theme specification."""

    name: str
    description: str
    font: str
    heading_font: str
    code_font: str
    base_font_size: int
    base_radius: str
    button_radius: str
    show_widget_border: bool
    show_sidebar_border: bool
    metric_value_font_size: str
    metric_value_font_weight: int
    light: ColorTokens
    dark: ColorTokens


THEME_PRESETS: dict[str, ThemeSpec] = {
    "nimbus": ThemeSpec(
        name="nimbus",
        description="Modern SaaS BI: Geist typography, compact spacing, indigo accent.",
        font="'Geist':https://fonts.googleapis.com/css2?family=Geist:wght@100..900&display=swap",
        heading_font="'Geist':https://fonts.googleapis.com/css2?family=Geist:wght@100..900&display=swap",
        code_font="'Geist Mono':https://fonts.googleapis.com/css2?family=Geist+Mono:wght@100..900&display=swap",
        base_font_size=14,
        base_radius="0.75rem",
        button_radius="0.6rem",
        show_widget_border=True,
        show_sidebar_border=True,
        metric_value_font_size="1.85rem",
        metric_value_font_weight=650,
        light=ColorTokens(
            primary="#5B5BD6",
            background="#FFFFFF",
            secondary_background="#F4F4F8",
            text="#14151C",
            link="#4F4FC4",
            border="#E4E4EC",
            code_background="#F4F4F8",
            code_text="#3E3F52",
            categorical=[
                "#5B5BD6",
                "#0F9D8A",
                "#E2590F",
                "#D6409F",
                "#0B84E5",
                "#B87A00",
                "#8E4EC6",
                "#E5484D",
            ],
            dataframe_border="#E4E4EC",
            dataframe_header_bg="#F7F7FA",
            dataframe_header_text="#5A5B6B",
        ),
        dark=ColorTokens(
            primary="#5E5CE6",
            background="#0B0C11",
            secondary_background="#16171F",
            text="#E9E9F1",
            link="#A3A6FF",
            border="#262833",
            code_background="#16171F",
            code_text="#C9CADB",
            categorical=[
                "#6E6AE8",
                "#14A08C",
                "#E5641A",
                "#D9529F",
                "#2F8FE8",
                "#BC8000",
                "#9A6BE0",
                "#E5534B",
            ],
            dataframe_border="#262833",
            dataframe_header_bg="#12131A",
            dataframe_header_text="#A4A5B8",
        ),
    ),
    "ivory": ThemeSpec(
        name="ivory",
        description="Editorial & calm: Source Serif 4 headings, DM Sans body, warm ivory surfaces.",
        font="'DM Sans':https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300..700&display=swap",
        heading_font="'Source Serif 4':https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400..700&display=swap",
        code_font="'IBM Plex Mono':https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap",
        base_font_size=15,
        base_radius="0.9rem",
        button_radius="0.65rem",
        show_widget_border=True,
        show_sidebar_border=True,
        metric_value_font_size="1.7rem",
        metric_value_font_weight=500,
        light=ColorTokens(
            primary="#B85636",
            background="#FAF9F5",
            secondary_background="#F0EEE6",
            text="#1F1E1B",
            link="#A64B2D",
            border="#E3DFD4",
            code_background="#F0EEE6",
            code_text="#4A463C",
            categorical=[
                "#B85636",
                "#4A6FA5",
                "#5E8A3C",
                "#B98A2E",
                "#7D4E7E",
                "#C46A2D",
                "#B5402F",
                "#73726C",
            ],
            dataframe_border="#E3DFD4",
            dataframe_header_bg="#F3F1EA",
            dataframe_header_text="#4A463C",
        ),
        dark=ColorTokens(
            primary="#D47455",
            background="#171614",
            secondary_background="#22201D",
            text="#F2EFE9",
            link="#E28B6E",
            border="#34312C",
            code_background="#22201D",
            code_text="#D7D2C8",
            categorical=[
                "#D47455",
                "#6A8FC4",
                "#7EA85B",
                "#D4A74A",
                "#9C6E9D",
                "#DC854A",
                "#D15C4B",
                "#94928B",
            ],
            dataframe_border="#34312C",
            dataframe_header_bg="#1D1B18",
            dataframe_header_text="#C4BEB4",
        ),
    ),
    "cairn_lab": ThemeSpec(
        name="cairn_lab",
        description="Analytical editorial: Fraunces serif headings, Instrument Sans, pill buttons.",
        font="'Instrument Sans':https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400..700&display=swap",
        heading_font="'Fraunces':https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..800&display=swap",
        code_font="'JetBrains Mono':https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@100..800&display=swap",
        base_font_size=14,
        base_radius="large",
        button_radius="full",
        show_widget_border=True,
        show_sidebar_border=False,
        metric_value_font_size="1.85rem",
        metric_value_font_weight=600,
        light=ColorTokens(
            primary="#C2410C",
            background="#FBF9F4",
            secondary_background="#F2EDE3",
            text="#1F1A14",
            link="#B23C0B",
            border="#E5DDCF",
            code_background="#F2EDE3",
            code_text="#4A4036",
            categorical=[
                "#C2410C",
                "#0369A1",
                "#3F7D20",
                "#B7791F",
                "#7C3AED",
                "#B91C1C",
                "#0F766E",
                "#7A7268",
            ],
            dataframe_border="#E5DDCF",
            dataframe_header_bg="#F5F0E6",
            dataframe_header_text="#4A4036",
        ),
        dark=ColorTokens(
            primary="#EA580C",
            background="#141210",
            secondary_background="#201C18",
            text="#F4EFE8",
            link="#FB923C",
            border="#332D26",
            code_background="#201C18",
            code_text="#D6CFC4",
            categorical=[
                "#EA580C",
                "#38BDF8",
                "#65A30D",
                "#FBBF24",
                "#A78BFA",
                "#F87171",
                "#2DD4BF",
                "#9C9488",
            ],
            dataframe_border="#332D26",
            dataframe_header_bg="#1A1714",
            dataframe_header_text="#C4BCB0",
        ),
    ),
    "cairn": ThemeSpec(
        name="cairn",
        description="Operational enterprise: Plus Jakarta Sans, crisp teal accent, cool surfaces.",
        font="'Plus Jakarta Sans':https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@200..800&display=swap",
        heading_font="'Plus Jakarta Sans':https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@200..800&display=swap",
        code_font="'JetBrains Mono':https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@100..800&display=swap",
        base_font_size=14,
        base_radius="0.75rem",
        button_radius="0.6rem",
        show_widget_border=True,
        show_sidebar_border=True,
        metric_value_font_size="1.75rem",
        metric_value_font_weight=700,
        light=ColorTokens(
            primary="#007A6D",
            background="#FFFFFF",
            secondary_background="#F2F6F5",
            text="#0F1A19",
            link="#007A6D",
            border="#E1E8E6",
            code_background="#F2F6F5",
            code_text="#33403E",
            categorical=[
                "#007A6D",
                "#0B84E5",
                "#EA580C",
                "#7C5BD6",
                "#CA8A04",
                "#DC2626",
                "#16A34A",
                "#6B7472",
            ],
            dataframe_border="#E1E8E6",
            dataframe_header_bg="#F5F8F7",
            dataframe_header_text="#33403E",
        ),
        dark=ColorTokens(
            primary="#14B8A6",
            background="#0A100F",
            secondary_background="#131C1B",
            text="#E7F0EE",
            link="#2DD4BF",
            border="#23312F",
            code_background="#131C1B",
            code_text="#C0CECB",
            categorical=[
                "#14B8A6",
                "#3B9BFF",
                "#FB923C",
                "#A78BFA",
                "#FACC15",
                "#F87171",
                "#34D399",
                "#8A9694",
            ],
            dataframe_border="#23312F",
            dataframe_header_bg="#0F1716",
            dataframe_header_text="#A3B3B0",
        ),
    ),
}


def list_themes() -> list[str]:
    """Return available built-in theme preset names."""
    return list(THEME_PRESETS.keys())


def get_theme(name: str) -> ThemeSpec:
    """Return a built-in ThemeSpec by name."""
    if name not in THEME_PRESETS:
        available = ", ".join(list_themes())
        raise ValueError(f"Unknown theme '{name}'. Available themes: {available}")
    return THEME_PRESETS[name]


def create_theme(
    name: str,
    *,
    base: str = "nimbus",
    primary_light: str | None = None,
    primary_dark: str | None = None,
    background_light: str | None = None,
    background_dark: str | None = None,
    font: str | None = None,
    heading_font: str | None = None,
    code_font: str | None = None,
    base_radius: str | None = None,
    button_radius: str | None = None,
    categorical_light: list[str] | None = None,
    categorical_dark: list[str] | None = None,
) -> ThemeSpec:
    """Create a custom ThemeSpec by overriding an existing preset."""
    base_spec = get_theme(base)
    new_light = replace(
        base_spec.light,
        primary=primary_light or base_spec.light.primary,
        link=primary_light or base_spec.light.link,
        background=background_light or base_spec.light.background,
        categorical=categorical_light if categorical_light is not None else list(base_spec.light.categorical),
    )
    new_dark = replace(
        base_spec.dark,
        primary=primary_dark or base_spec.dark.primary,
        link=primary_dark or base_spec.dark.link,
        background=background_dark or base_spec.dark.background,
        categorical=categorical_dark if categorical_dark is not None else list(base_spec.dark.categorical),
    )
    return replace(
        base_spec,
        name=name,
        description=f"Custom theme '{name}' based on '{base}'.",
        font=font or base_spec.font,
        heading_font=heading_font or base_spec.heading_font,
        code_font=code_font or base_spec.code_font,
        base_radius=base_radius or base_spec.base_radius,
        button_radius=button_radius or base_spec.button_radius,
        light=new_light,
        dark=new_dark,
    )


def _format_toml_list(items: list[str]) -> str:
    quoted = ",\n".join(f'    "{item}"' for item in items)
    return f"[\n{quoted},\n]"


def _render_mode_block(section: str, tokens: ColorTokens) -> str:
    return (
        f"[{section}]\n"
        f'primaryColor = "{tokens.primary}"\n'
        f'backgroundColor = "{tokens.background}"\n'
        f'secondaryBackgroundColor = "{tokens.secondary_background}"\n'
        f'codeBackgroundColor = "{tokens.code_background}"\n'
        f'textColor = "{tokens.text}"\n'
        f'linkColor = "{tokens.link}"\n'
        f'borderColor = "{tokens.border}"\n'
        f'codeTextColor = "{tokens.code_text}"\n'
        f"chartCategoricalColors = {_format_toml_list(tokens.categorical)}\n"
        f'dataframeBorderColor = "{tokens.dataframe_border}"\n'
        f'dataframeHeaderBackgroundColor = "{tokens.dataframe_header_bg}"\n'
        f'dataframeHeaderTextColor = "{tokens.dataframe_header_text}"\n'
        f"\n"
        f"[{section}.sidebar]\n"
        f'backgroundColor = "{tokens.secondary_background}"\n'
        f'secondaryBackgroundColor = "{tokens.background}"\n'
        f'codeBackgroundColor = "{tokens.code_background}"\n'
        f'textColor = "{tokens.text}"\n'
        f'borderColor = "{tokens.border}"\n'
        f'primaryColor = "{tokens.primary}"\n'
        f'linkColor = "{tokens.link}"\n'
    )


def render_theme_toml(theme: str | ThemeSpec = "nimbus") -> str:
    """Render a complete Streamlit `.streamlit/config.toml` string for a ThemeSpec."""
    spec = get_theme(theme) if isinstance(theme, str) else theme
    return (
        f"# {spec.name} — {spec.description}\n\n"
        f"[theme]\n"
        f'font = "{spec.font}"\n'
        f'headingFont = "{spec.heading_font}"\n'
        f'codeFont = "{spec.code_font}"\n'
        f"baseFontSize = {spec.base_font_size}\n"
        f"baseFontWeight = 400\n"
        f'codeFontSize = "13px"\n'
        f'metricValueFontSize = "{spec.metric_value_font_size}"\n'
        f"metricValueFontWeight = {spec.metric_value_font_weight}\n"
        f'baseRadius = "{spec.base_radius}"\n'
        f'buttonRadius = "{spec.button_radius}"\n'
        f"showWidgetBorder = {'true' if spec.show_widget_border else 'false'}\n"
        f"showSidebarBorder = {'true' if spec.show_sidebar_border else 'false'}\n"
        f"linkUnderline = false\n"
        f'paddingTop = "1rem"\n'
        f'paddingBottom = "3rem"\n\n'
        f"[theme.sidebar]\n"
        f'paddingTop = "1rem"\n'
        f'paddingBottom = "1.5rem"\n\n'
        + _render_mode_block("theme.light", spec.light)
        + "\n"
        + _render_mode_block("theme.dark", spec.dark)
    )
