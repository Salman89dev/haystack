# Lab 9 — R3 pilot protocol (before data collection)

Student: Muhammad Salman / Salman89dev, Salman-Retrieval.  
Study: retrospective case study of upstream deepset-ai/haystack, not the fork's coursework PRs.

**Research question:** Among a bounded sample of Haystack pull requests merged in 2025, is final change size associated with elapsed integration duration?

**Protocol:** Use the first 100 merged PRs returned by GitHub search for the inclusive 2025 calendar year, ordered by creation time descending (a bounded, nonrandom sample; retain actual returned records). Include all returned merged PRs with valid timestamps and nonnegative additions/deletions, irrespective of type or author. Record exclusions if any. One PR is one observation. Size = additions + deletions at final PR state, in lines; integration duration = (mergedAt - createdAt) in hours. Neither metric measures actual coding/review effort. No arbitrary outlier removal.

**Expectation:** Exploratory association; larger changes may take longer, but review activity, change type, automated dependency updates, and project activity could confound the relationship. Summarize duration using median and inclusive quartiles; calculate Spearman rank correlation using average ranks for ties. Inspect the two fastest and two slowest PRs (ties resolved by PR number) and up to three preliminary PR records. Report an observational association, not causation or an opening-time prediction.

**Related work:** Zhang, X., Yu, Y., Wang, T., Rastogi, A., & Wang, H. (2022). Pull request latency explained: an empirical overview. Empirical Software Engineering, 27, 126. https://doi.org/10.1007/s10664-022-10143-4. Preprint https://arxiv.org/abs/2108.09946 (abstract, factor table, Table 3). The paper differentiates opening-time and closing-time measurements and evaluates many factors across contexts; this pilot adapts only the change-size/latency measurement.

**Procedure:** Run authenticated GitHub CLI in the temporary runner, check a small sample of PR timestamps and line counts against individual PR records, then fetch the full bounded sample. Save raw returned fields, CSV, metrics, and selected extreme PR metadata. No credentials in outputs. The Word report will include a visual and links to the evidence.
