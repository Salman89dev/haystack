# R3 study evidence

- Upstream: deepset-ai/haystack.
- Query: merged:2025-01-01..2025-12-31 sort:created-desc.
- Retrieved: 2026-12-23 UTC (100 merged PRs; zero excluded).
- [Script revision](https://github.com/Salman89dev/haystack/commit/087dd95cc995c4c784e87ad6b9f86717017fba03).
- [Successful GitHub Actions run](https://github.com/Salman89dev/haystack/actions/runs/51442045070), artifact lab9-pr-study.
- Raw returned metadata in prs.json, derived measurements in prs.csv, aggregate statistics in summary.json, preliminary comparisons in pilot.json, and selected extreme PR metadata in extremes.json.
- The checkout, Python version and GitHub CLI version are preserved. The workflow log stays in the original artifact (the CLI status includes a masked credential field, not needed in version control).

Run from the root of the fork using Python 3.11:
```
python lab9/verify_results.py
```

This checks all 100 CSV records against the raw JSON and independently recomputes the descriptive statistics and Spearman coefficient. No network or new dependencies are needed.
