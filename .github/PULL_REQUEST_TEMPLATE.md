## Summary
Describe what this PR changes and why.

## Checklist
- [ ] Pure analytics logic stays in `src/streamlit_analytics_ui/analytics/` (no `streamlit` imports).
- [ ] Supports both `pandas.DataFrame` and `polars.DataFrame`.
- [ ] `.venv/bin/pytest -q` passes.
- [ ] `.venv/bin/ruff check src tests examples benchmarks` passes.
- [ ] `.venv/bin/mypy src` passes.
