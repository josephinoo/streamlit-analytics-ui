# Architecture

`streamlit-analytics-ui` keeps the math apart from the UI: every component reads a DataFrame,
asks a pure function for the result, and draws it with native Streamlit and Plotly.

## Layers

```text
                     your Streamlit app
                             |
                             v
  components/   widgets, layout, charts          <--  themes/   presets, Plotly styling
        |                  |
        v                  v
  analytics/            enterprise/
  metrics, profiling,   access policy, PII masking, audit,
  statistics, quality,  export, i18n, lazy/SQL pushdown
  anomalies, ml, ai
        |                  |
        +--------+---------+
                 v
  adapters/     pandas and Polars detection, schema, sampling
```

| Layer | Does | Must not |
| :--- | :--- | :--- |
| `components/` | Widgets, session state, rendering | Hold analytical logic worth testing on its own |
| `analytics/` | Returns values and DataFrames | Import Streamlit |
| `adapters/` | Hides the pandas/Polars difference | Import Streamlit |
| `enterprise/` | Governance helpers, usable without the UI | |
| `themes/` | Color tokens, Plotly styling, empty and error states | |

`datasets/` provides the sample data used by the docs, examples and tests.

## What happens on a rerun

1. The component checks for empty input and picks columns by kind (`numeric`, `categorical`,
   `datetime`, `boolean`).
2. Widgets are keyed with `key_prefix`, so two instances can live on one page.
3. An `analytics/` function computes the result. Profiling and correlation are cached with
   `st.cache_data`.
4. The figure goes through `apply_plotly_theme` and is drawn.

## Design decisions

**Native Streamlit, no custom frontend.** No React build to maintain or break.

**pandas and Polars.** The backend is detected by class name, so Polars stays optional.
`smart_filter` returns the same type it received. Other functions convert only what they need.

**Sampling.** The browser slows down long before the server does. Distribution, scatter and
anomaly plots sample above `max_points` (10,000); anomaly plots keep every anomaly.
`data_table` and `pivot_explorer` sample above `max_rows`, so their totals and exports are partial.

**Optional dependencies.** `ml` (scikit-learn) is needed for Isolation Forest and Local Outlier
Factor. Feature importance and ROC/PR fall back to NumPy/pandas without it.

**Local AI by default.** `ask_ai` uses a rule-based planner. Data only leaves the machine if you
pass an external `ChatProvider`; PII is masked by default before that.

## Theming limits

`analytics_dashboard(theme=...)` changes the library's chart palette. Native colors, fonts and
buttons come from Streamlit's config: generate it with `export_theme_toml`.

## Adding a component

1. Put the logic in `analytics/` with a test.
2. Add the widget under `components/`, with a `key_prefix` and an empty state.
3. Export it in `__init__.py`.
4. Add `docs/components/<name>.md` with a `python` example, and list it in the index.
   The docs app picks it up and tests it.
