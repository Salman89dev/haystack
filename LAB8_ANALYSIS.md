# Lab #8 — AI Output Quality Investigation

## 1. Team and evaluation goal

| Field | Details |
|---|---|
| Team / student and GitHub handle | Salman-Retrieval / Muhammad Salman — @Salman89dev (individual) |
| Fork / working branch | https://github.com/Salman89dev/haystack/tree/lab8-evaluation (from semester-investigation) |
| Evaluated system, source component | Haystack v2.18.0, [InMemoryBM25Retriever.run](https://github.com/Salman89dev/haystack/blob/6ebc1a14276f7b7016f55c870babd540f73d4bc7/haystack/components/retrievers/in_memory/bm25_retriever.py), backed by the [in-memory document store](https://github.com/Salman89dev/haystack/blob/6ebc1a14276f7b7016f55c870babd540f73d4bc7/haystack/document_stores/in_memory/document_store.py). |
| Source revision | Starting revision after Lab 7: `6ebc1a14276f7b7016f55c870babd540f73d4bc7`. Exact evaluation commit will be recorded from the run. |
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

Pending the GitHub-hosted run. The workflow installs Haystack from the checked-out commit, checks the module path and source SHA, downloads and validates the SciFact archive, runs both algorithms on the same split, and preserves the numeric summary, per-query rankings/metrics, environment and log. No dataset files are committed.

## 4. Interpretation and engineering decision

Pending measured GitHub results.

## 5. Final GitHub evidence and contributions

Pending workflow and pull request. ChatGPT helped draft the evaluation script, workflow and initial investigation record. The submitted conclusions will be based on the actual GitHub evaluation and checked against its per-query results.
