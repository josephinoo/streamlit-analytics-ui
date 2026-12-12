# Modern Dashboard Design Patterns (2024–2026 Research)

This guide translates recent **IEEE VIS / IEEE TVCG (2024–2026)** visualization research into concrete patterns using `streamlit-analytics-ui` (`sau`).

## Research Foundations

1. **Drillboards** *(Shin, Na & Elmqvist — IEEE TVCG / VIS 2026)*
   - *Adaptive Visualization Dashboards for Dynamic Personalization*: Dashboards should adapt to user roles, tasks, and exploration depth rather than forcing one static layout.
   - **In `sau`**: Combine `sau.AccessPolicy` (role-based column hiding & PII masking), `sau.smart_filter(..., presets=..., sync_url=True)`, and `sau.data_table(..., enable_row_detail=True)`.
2. **The Future of Visualization Dashboards in the Age of Generative AI** *(Dhanoa, Dai & Elmqvist — 2026)*
   - Dashboards are shifting from static grids to **question-driven, conversational experiences**, where humans focus on curation, governance, and validation.
   - **In `sau`**: Use `sau.ask_ai(df)` (with `CHAT_TOOL_SCHEMAS` and automatic PII masking) alongside `sau.kpi_card(..., certified=True, definition="...")` for governed trust.
3. **Dashboard Vision** *(Yang, Hou, Li, Chang & Zeng — IEEE TVCG / VIS)*
   - Eye-tracking saliency models show users scan **top-left KPIs and status alerts first**; visual clutter degrades comprehension.
   - **In `sau`**: Place `sau.alert_banner(...)` and `sau.metric_grid(...)` at the top, use `nimbus` / `cairn` / `ivory` / `cairn_lab` themes, and keep secondary views in `st.tabs`.
4. **ChartGPT** *(IEEE VIS 2024)* & **DracoGPT** *(Wang, Gordon, Battle & Heer)*
   - Natural-language intent should map to constrained, valid visual encodings rather than arbitrary charts.
   - **In `sau`**: `sau.plan_data_response()` maps user questions to validated `sau` component tools (`render_distribution`, `render_correlation`, `render_anomalies`, `render_time_series`, etc.).

## Recommended 4-Layer Layout

```python
with sau.analytics_dashboard("Executive BI", theme="cairn"):
    # 1. Saliency-first alerts & certified KPIs
    sau.alert_banner([...])
    sau.metric_grid(df, metrics=["revenue", "profit", "orders"], comparison="previous_period")

    # 2. Adaptive, shareable filtering
    filtered = sau.smart_filter(df, columns=["country", "category", "date"], sync_url=True)

    # 3. Diagnostic & comparative views
    sau.waterfall_explorer(...)
    sau.pareto_explorer(filtered)

    # 4. Details-on-demand & conversational exploration
    sau.data_table(filtered, enable_row_detail=True)
    sau.ask_ai(filtered)
```
