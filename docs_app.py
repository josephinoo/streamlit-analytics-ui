"""Live documentation app: renders docs/*.md and runs each component example.

Run locally with `streamlit run docs_app.py`.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Iterator
from functools import partial
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit import config

import streamlit_analytics_ui as sau

DOCS = Path(__file__).resolve().parent / "docs"
REPO = "https://github.com/josephinoo/streamlit-analytics-ui"
GUIDES = {"Catalog": "component-catalog", "Theming": "theming", "Architecture": "architecture"}


GROUP_ICONS = {
    "Layout": "dashboard",
    "Metrics": "monitoring",
    "Filtering": "filter_alt",
    "Tables": "table",
    "Profiling and quality": "verified",
    "Statistics": "functions",
    "Visualization": "bar_chart",
    "Anomalies and ML": "model_training",
    "Executive": "business_center",
    "AI": "auto_awesome",
}


def icon(group: str) -> str:
    return f":material/{GROUP_ICONS.get(group, 'widgets')}:"


def theme_options(table: dict, prefix: str = "theme") -> Iterator[tuple[str, object]]:
    for key, value in table.items():
        if isinstance(value, dict):
            yield from theme_options(value, f"{prefix}.{key}")
        else:
            yield f"{prefix}.{key}", value


def apply_theme() -> None:
    """Restyle native widgets too: they read Streamlit config, not the library's ThemeSpec."""
    toml = tomllib.loads(sau.render_theme_toml(sau.get_theme(st.session_state["theme"])))
    for key, value in theme_options(toml["theme"]):
        # shortcut: config is process-wide, so every visitor sees the last theme picked;
        # Streamlit has no per-session theme API.
        config.set_option(key, value)
    st.session_state["_theme_changed"] = True


def current_theme() -> str:
    primary = st.get_option("theme.light.primaryColor")
    return next(
        (n for n in sau.list_themes() if sau.get_theme(n).light.primary == primary), "nimbus"
    )


def read_doc(relative: str) -> str:
    """Return a markdown file with links between .md files reduced to their text."""
    text = (DOCS / relative).read_text(encoding="utf-8")
    return re.sub(r"\[([^\]]+)\]\([^)]*\.md\)", r"\1", text)


def component_groups() -> dict[str, list[str]]:
    """Component names by group, taken from the docs index so there is one source of truth."""
    groups: dict[str, list[str]] = {}
    group = ""
    for line in (DOCS / "components" / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            group = line[3:]
        elif match := re.match(r"- \[`(\w+)`\]", line):
            groups.setdefault(group, []).append(match[1])
    return groups


def component_page(name: str) -> None:
    intro, rest = read_doc(f"components/{name}.md").split("## Example", 1)
    code = re.search(r"```python\n(.*?)```", rest, re.S)
    assert code, f"{name}.md has no python example"
    group = next(g for g, names in component_groups().items() if name in names)

    st.badge(group, icon=icon(group))
    st.title(f"`sau.{name}`", anchor=False)
    st.markdown(intro.split("\n", 1)[1])  # first line is the markdown H1

    preview, source = st.tabs([":material/play_arrow: Live example", ":material/code: Code"])
    with preview, st.container(border=True):
        exec(code[1], {})  # trusted: our own docs files, never user input
    source.code(code[1], language="python")

    st.markdown(rest[code.end() :])


def home_page(component_pages: dict) -> None:
    st.title("Analytics components for Streamlit", anchor=False)
    st.markdown(
        "KPIs, filters, charts, data quality and ML diagnostics in one line each, "
        "with **pandas** and **Polars** support."
    )
    with st.container(horizontal=True):
        st.badge(f"{sum(map(len, component_groups().values()))} components", icon=":material/widgets:")
        st.badge(f"{len(sau.list_themes())} themes", icon=":material/palette:", color="violet")
        st.badge(f"v{sau.__version__}", icon=":material/sell:", color="green")
    st.code('pip install "streamlit-analytics-ui[polars,ml,quality]"', language="bash")

    df = sau.load_sample_data()
    sau.metric_grid(df, ["revenue", "profit", "orders", "customers"])
    sau.time_series_explorer(df, date_column="date", value_column="revenue")

    st.header("Browse components", anchor=False)
    columns = st.columns(3)
    for i, (group, names) in enumerate(component_groups().items()):
        with columns[i % 3], st.container(border=True):
            st.subheader(f"{icon(group)} {group}", anchor=False)
            for name in names:
                if name in component_pages:
                    st.page_link(component_pages[name], label=f"`{name}`")
                else:
                    st.markdown(f"`{name}`")


# Mirrors docs/architecture.md (GitHub shows its text diagram instead).
# name: (modules shown in the node, role, public API examples)
LAYERS = {
    "your app": ("your Streamlit script", "Calls `sau.*` inside its own layout.",
                 "analytics_dashboard"),
    "themes": ("presets · design_system", "Color tokens, Plotly styling, empty and error states.",
               "create_theme, export_theme_toml"),
    "components": ("metrics · filters · tables · charts · ml · quality · diagrams · ai",
                   "Widgets, session state and rendering. No analytical logic worth testing alone.",
                   "metric_grid, smart_filter, data_table, diagram, ask_ai"),
    "analytics": ("metrics · profiling · statistics · quality · anomalies · ml · ai",
                  "Pure functions returning values and DataFrames. Never imports Streamlit.",
                  "generate_insights, plan_data_response"),
    "enterprise": ("security · audit · export · i18n · pushdown",
                   "Governance helpers, usable without the UI.",
                   "apply_access_policy, mask_pii, export_dataframe, query_sql"),
    "adapters": ("dataframe", "Backend detection, column kinds and sampling for pandas and Polars.",
                 "internal"),
}
FLOWS = [
    ("your app", "components", "DataFrame"),
    ("themes", "components", "style"),
    ("components", "analytics", "compute"),
    ("components", "enterprise", "policy, export"),
    ("analytics", "adapters", "read columns"),
    ("enterprise", "adapters", "read schema"),
]


def layer_dialog(name: str) -> None:
    modules, role, api = LAYERS[name]
    st.markdown(role)
    st.markdown("**Modules**")
    st.pills("Modules", modules.split(" · "), label_visibility="collapsed", key=f"mods_{name}")
    st.markdown(f"**API:** {api}")


def architecture_diagram() -> None:
    edges = pd.DataFrame(FLOWS, columns=["source", "target", "flow"])
    sau.diagram(
        edges,
        label="flow",
        subtitles={name: role for name, (_, role, _) in LAYERS.items()},
        details={
            name: f"**Modules:** {modules}\n\n**API:** {api}"
            for name, (modules, _, api) in LAYERS.items()
        },
        title="",
        height=560,
        on_click=layer_dialog,
        on_click_title="Layer",
        key_prefix="arch",
    )


def guide_page(slug: str) -> None:
    text = read_doc(f"{slug}.md")
    if slug != "architecture":
        st.markdown(text)
        return
    before, rest = text.split("```text", 1)
    st.markdown(before)
    architecture_diagram()
    st.markdown(rest.split("```", 1)[1])


def main() -> None:
    st.set_page_config(
        page_title="streamlit-analytics-ui docs",
        page_icon=":material/insights:",
        layout="wide",
    )
    groups = component_groups()
    component_pages = {
        name: st.Page(partial(component_page, name), title=name, url_path=name, icon=icon(group))
        for group, names in groups.items()
        for name in names
    }
    home = st.Page(
        partial(home_page, component_pages), title="Home", icon=":material/home:", default=True
    )
    guides = [
        st.Page(partial(guide_page, slug), title=title, url_path=slug, icon=":material/article:")
        for title, slug in GUIDES.items()
    ]
    pages = {"Start": [home, *guides]}
    for group, names in groups.items():
        pages[group] = [component_pages[name] for name in names]
    page = st.navigation(pages)

    themes = sau.list_themes()
    theme = st.sidebar.selectbox(
        "Theme", themes, index=themes.index(current_theme()), key="theme", on_change=apply_theme
    )
    # The theme is sent to the browser before callbacks run, so one more run is needed.
    if st.session_state.pop("_theme_changed", False):
        st.rerun()
    st.sidebar.link_button("GitHub", REPO, icon=":material/code:", width="stretch")
    with sau.analytics_dashboard(theme=theme):
        page.run()


if __name__ == "__main__":
    main()
