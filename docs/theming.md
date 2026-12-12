# Theming & Custom Design System

`streamlit-analytics-ui` incluye **4 presets duales (Light + Dark)** inspirados en los demos oficiales de Streamlit, además de un **Theme Builder** para que cada equipo cree su propio diseño de marca.

## Presets Incluidos

| Preset | Estilo | Tipografía | Acento |
| :--- | :--- | :--- | :--- |
| `nimbus` (default) | SaaS BI moderno | `Geist` + `Geist Mono` | Indigo (`#5B5BD6`) |
| `ivory` | Editorial / calmado | `Source Serif 4` + `DM Sans` | Clay (`#B85636`) |
| `cairn_lab` | Analítico editorial | `Fraunces` + `Instrument Sans` | Burnt Orange (`#C2410C`), botones pill |
| `cairn` | Operacional / Enterprise | `Plus Jakarta Sans` + `JetBrains Mono` | Teal (`#007A6D`) |

## Usar un Preset

1. Exporta el `.streamlit/config.toml` en tu proyecto:

```python
import streamlit_analytics_ui as sau

sau.export_theme_toml(".streamlit/config.toml", theme="cairn")
```

2. Opcionalmente, pasa el preset al dashboard para sincronizar también los gráficos Plotly:

```python
with sau.analytics_dashboard("Mi Dashboard", theme="cairn"):
    ...
```

## Crear tu Propio Diseño (`create_theme`)

Puedes derivar cualquier preset y personalizar colores, fuentes o radios sin escribir TOML a mano:

```python
import streamlit_analytics_ui as sau

brand_theme = sau.create_theme(
    "mi_marca",
    base="nimbus",
    primary_light="#0F62FE",
    primary_dark="#4589FF",
    button_radius="full",
)

# Exportar a .streamlit/config.toml
sau.export_theme_toml(".streamlit/config.toml", theme=brand_theme)

# Y usarlo en el dashboard
with sau.analytics_dashboard("Analytics", theme=brand_theme):
    ...
```
