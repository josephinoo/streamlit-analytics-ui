# Contributing to `streamlit-analytics-ui`

We welcome contributions! Please follow these guidelines:

1. **Setup**:
   ```bash
   uv venv
   uv pip install -e ".[dev]"
   ```
2. **Quality checks** before opening a PR:
   ```bash
   .venv/bin/pytest -q
   .venv/bin/ruff check src tests examples benchmarks
   .venv/bin/mypy src
   ```
3. **Architecture**:
   - Keep pure analytical logic in `src/streamlit_analytics_ui/analytics/` (no `streamlit` imports).
   - Keep Streamlit rendering in `src/streamlit_analytics_ui/components/`.
   - Ensure every new feature supports both Pandas and Polars DataFrames and includes tests.
