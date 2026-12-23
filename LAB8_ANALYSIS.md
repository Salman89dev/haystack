# Lab #8 — AI Output Quality Investigation

## 1. Team and evaluation goal

| Field | Details |
|---|---|
| Team / student and GitHub handle | Salman-Retrieval / Muhammad Salman — @Salman89dev (individual) |
| Fork / working branch | https://github.com/Salman89dev/haystack/tree/lab8-evaluation (from semester-investigation) |
| Evaluated system, source component | Haystack v2.18.0, [InMemoryBM25Retriever.run](https://github.com/Salman89dev/haystack/blob/6ebc1a14276f7b7016f55c870babd540f73d4bc7/haystack/components/retrievers/in_memory/bm25_retriever.py), backed by the [in-memory document store](https://github.com/Salman89dev/haystack/blob/6ebc1a14276f7b7016f55c870babd540f73d4bc7/haystack/document_stores/in_memory/document_store.py). |
| Source revision | Evaluated revision: [0fa0a44567b411bca811ad9ee03cd800a19b413c](https://github.com/Salman89dev/haystack/commit/0fa0a44567b411bca811ad9ee03cd800a19b413c). Original upstream version: v2.18.0; includes the Lab 6 behavior-preserving scoring refactor. |
| Stakeholder concern | Maya, AI Quality Lead, needs evidence that the retrieval feature finds scientific documents relevant to a query, not merely that the software runs. |
| GQM goal | Analyze Haystack's in-memory BM25 retrieval for the purpose of evaluating and comparing output quality, with respect to the completeness and ranking of relevant scientific evidence, from the viewpoint of Maya, in the context of the approved fork on a CPU-only GitHub Actions runner using the SciFact test split. |

| ID | Focused question | Metric(s) and why appropriate |
|---|---|---|
| Q1 | How completely does BM25L retrieve the judged relevant scientific documents within the first ten results? | Mean Recall@10, the primary metric; higher means more known relevant documents recovered. |
| Q2 | Does replacing BM25L with BM25Okapi on the same corpus and queries improve top-ten retrieval completeness or the position of the first relevant result? | Recall@10 and MRR@10; higher MRR means the first relevant result tends to appear nearer the top. |

## 2. Evaluation data and procedure

| Item | Investigation |
|---|---|
| Dataset and official source | [SciFact original project](https://github.com/allenai/scifact), distributed for retrieval evaluation by [BEIR](https://github.com/beir-cellar/beir/wiki/Datasets-available). [Archive](https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip), SHA-256 `536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165`. |
| Reference outcomes | Positive test qrels (score > 0) identify judged relevant query-document pairs. Unjudged documents are not necessarily irrelevant in reality; the metrics measure retrieval against the available judgments. |
| Scope | Full corpus: 5,183 scientific abstracts and titles. The archive has 1,109 queries in total, but only the 300 distinct queries with positive test judgments (339 positive pairs) are evaluated. |
| Split and leakage | Official BEIR test qrels only. No training or tuning on the test judgments; both configurations are selected in advance. The whole fixed corpus is indexed without using judgments. Query and corpus IDs are checked against the qrels. |
| Model and settings | Haystack v2.18.0 keyword-based BM25, no trained model or external embedding service. K=10, raw scores, same title + abstract text, default tokenizer and BM25 parameters, same index corpus order and query order. |
| Controlled comparison | BM25L (default) vs BM25Okapi. Only the BM25 algorithm setting changes. |

For each test query q, let R be the set of judged relevant documents and T the first ten returned document IDs. Recall@10 = |T intersect R| / |R|. Reciprocal rank@10 = 1/rank of the first judged relevant document among the first ten, or 0 if no hit. Both metrics are macro-averaged over all 300 test queries, including zero-hit queries. Results are evaluated as returned by the component, without forced padding if it returns fewer than ten items. The checker validates two simple metric examples and an empty-ranking case.

## 3. GitHub execution and measured results

**Evaluation script:** [evaluate_scifact.py](https://github.com/Salman89dev/haystack/blob/0fa0a44567b411bca811ad9ee03cd800a19b413c/lab8/evaluate_scifact.py).  
**Workflow:** [lab8-quality.yml](https://github.com/Salman89dev/haystack/blob/0fa0a44567b411bca811ad9ee03cd800a19b413c/.github/workflows/lab8-quality.yml).  
**GitHub Actions run:** [Lab8 — SciFact retrieval quality](https://github.com/Salman89dev/haystack/actions/runs/51370077228) — success.  
**Runner / runtime:** Ubuntu 24.04, Python 3.11.18, Haystack 2.18.0, NumPy 2.4.6, CPU only. The workflow checked out the exact fork revision above, installed it with `python -m pip install -e .`, ran `pip check`, and verified the source SHA and module path (`/home/runner/work/haystack/haystack/haystack/__init__.py`).  
**Result artifact:** [lab8-scifact-report](https://github.com/Salman89dev/haystack/actions/runs/51370077228/artifacts/17677708063), also accessible in the run's Artifacts section. It contains the dataset SHA, scope, summary, all 600 per-query records, version list and evaluation log. The core results are retained here in case the artifact expires.

| Evaluation | Queries | Mean Recall@10 | MRR@10 | Queries with at least one hit | Queries with no hits |
|---|---:|---:|---:|---:|---:|
| BM25L | 300 | 0.778833 | 0.622927 | 239 | 61 |
| BM25Okapi | 300 | 0.785667 | 0.619212 | 242 | 58 |
| Difference (Okapi − L) | Same | +0.006833 | −0.003716 | +3 | −3 |

BM25L recovered every judged relevant document in the top ten for 228 queries; BM25Okapi did so for 230. Compared per query, Okapi had higher recall on 5 queries, lower recall on 4, and equal recall on 291. Its reciprocal rank improved on 20, worsened on 23, and stayed equal on 257. Both algorithms missed every judged relevant document on 56 queries.

**One meaningful difference:** For test query ID 1245, BM25L missed its judged relevant document (ID 7662395), while BM25Okapi returned it at rank 8 (recall 1.0, reciprocal rank 0.125). The reverse also occurs: query 768 had its judged document (ID 6421792) at rank 5 in BM25L but not in Okapi's top ten. These are examples from the actual per-query output, not synthetic cases.

**Verification:** All 600 ranking records were cross-checked against the downloaded test qrels. Recomputed recall, reciprocal rank, hit counts and macro means match the GitHub summary; IDs were valid, and rankings contained no duplicates and at most ten entries. The initial local feasibility experiment produced identical per-query output. No execution issue occurred in the dedicated Lab 8 run. The separate inherited release-notes check failed because a release note was missing: https://github.com/Salman89dev/haystack/actions/runs/51371598542.

## 4. Interpretation and engineering decision

**Answer to Q1:** BM25L recovered an average 77.8833% of the known relevant documents per test query within the first ten positions. Its MRR@10 was 0.622927. In 61 of 300 queries it found no judged relevant document in the top ten, showing that a successful workflow does not imply consistently good retrieval.

**Answer to Q2:** BM25Okapi slightly improved the primary recall metric to 78.5667% (approximately +0.68 percentage points) and reduced zero-hit queries from 61 to 58. MRR decreased from 0.622927 to 0.619212 (approximately −0.37 percentage points on a 0–100 scale). The result is a small trade-off, not an overall improvement across both metrics.

**Main limitation / validity concern:** The evaluation uses available SciFact relevance judgments, which may omit other useful documents. A document not judged relevant is not necessarily irrelevant in practice. The 300 queries concern scientific evidence; this does not establish performance on other domains or for actual users. No uncertainty test was performed, so the small observed differences should not be treated as statistically reliable superiority.

**Engineering decision and next useful investigation:** Retain BM25L as the default for now and consider BM25Okapi as a candidate when retrieving as much evidence as possible is the priority. Okapi had marginally better recall but worse first-hit ranking. Inspect the 56 queries missed by both configurations, then conduct a larger or independently held-out comparison (including a paired uncertainty estimate) before selecting a new default. This evaluation does not change the retrieval source or production configuration.

## 5. Final GitHub evidence and contributions

| Item | Link / contribution |
|---|---|
| Final LAB8_ANALYSIS.md | [Merged branch report](https://github.com/Salman89dev/haystack/blob/semester-investigation/LAB8_ANALYSIS.md) |
| Pull request URL | https://github.com/Salman89dev/haystack/pull/2 |
| Merged-commit URL | https://github.com/Salman89dev/haystack/commit/93bc808601b61e6cdb4ab814c8c6a19d6e9b0cf7 |
| Muhammad Salman — meaningful contribution | [Evaluation script, workflow and initial record commit](https://github.com/Salman89dev/haystack/commit/0fa0a44567b411bca811ad9ee03cd800a19b413c) |
| LLM assistance | ChatGPT helped draft the evaluation script, workflow and investigation record, and assisted in independently recomputing the per-query metrics from the artifact and test qrels. I committed and pushed the evaluation, obtained the GitHub Actions results under my account, and the reported numbers are from the actual run. |

