# Theming & Custom Design System

`streamlit-analytics-ui` includes **4 dual presets (Light + Dark)** inspired by Streamlit's official demos, plus a **Theme Builder** so every team can create its own brand design.

## Included Presets

| Preset | Style | Typography | Accent |
| :--- | :--- | :--- | :--- |
| `nimbus` (default) | Modern SaaS BI | `Geist` + `Geist Mono` | Indigo (`#5B5BD6`) |
| `ivory` | Editorial / calm | `Source Serif 4` + `DM Sans` | Clay (`#B85636`) |
| `cairn_lab` | Editorial analytics | `Fraunces` + `Instrument Sans` | Burnt Orange (`#C2410C`), pill buttons |
| `cairn` | Operational / Enterprise | `Plus Jakarta Sans` + `JetBrains Mono` | Teal (`#007A6D`) |

## Using a Preset

1. Export `.streamlit/config.toml` in your project:

```python
import streamlit_analytics_ui as sau

sau.export_theme_toml(".streamlit/config.toml", theme="cairn")
```

2. Optionally, pass the preset to the dashboard to sync Plotly charts as well:

```python
with sau.analytics_dashboard("My Dashboard", theme="cairn"):
    ...
```

## Creating Your Own Design (`create_theme`)

You can derive any preset and customize colors, fonts, or radii without writing TOML by hand:

```python
import streamlit_analytics_ui as sau

brand_theme = sau.create_theme(
    "my_brand",
    base="nimbus",
    primary_light="#0F62FE",
    primary_dark="#4589FF",
    button_radius="full",
)

# Export to .streamlit/config.toml
sau.export_theme_toml(".streamlit/config.toml", theme=brand_theme)

# And use it in the dashboard
with sau.analytics_dashboard("Analytics", theme=brand_theme):
    ...
```
