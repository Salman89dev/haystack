# Lab 05 – System Selection and Reproducibility Record

## People and collaboration

- Student: Muhammad Salman
- Team name: Salman-Retrieval (proposed)
- Working mode: Individual
- GitHub handle and fork owner: Salman89dev
- Collaborator invitation: Not applicable
- Instructor approval: Pending

## First shortlist – catalogue only

| Candidate | Catalogue-based reason | Concern to investigate |
|---|---|---|
| Haystack | Python retrieval pipelines and offline BM25 search | Large codebase; credible relevance judgments and manageable scope |
| Surprise | Rating prediction with MovieLens and RMSE/MAE evaluation | Native extensions and source installation |
| Implicit | CPU-friendly collaborative filtering with several algorithms | Native build and handling of unobserved interactions |

## Evidence-based comparison

Y = Yes; P = Partial; N = No; U = Unknown. The following comparison distinguishes verified source information from planned evaluation.

| Criterion | Haystack | Surprise | Implicit |
|---|---|---|---|
| C1 Access/licence | Y: [Apache-2.0](https://github.com/deepset-ai/haystack), public source; separate data terms | Y: [BSD-3-Clause](https://github.com/NicolasHug/Surprise), separate data terms | Y: [MIT](https://github.com/benfred/implicit), separate data terms |
| C2 Reproducibility | Y: [v2.18.0](https://github.com/deepset-ai/haystack/tree/v2.18.0), editable install verified | P: [installation and dependencies](https://github.com/NicolasHug/Surprise/blob/master/pyproject.toml); tag and compiler not tested | P: [installation instructions](https://github.com/benfred/implicit), v0.7.3 available; native build not tested |
| C3 Source quality | Y: [BM25 document store](https://github.com/deepset-ai/haystack/blob/v2.18.0/haystack/document_stores/in_memory/document_store.py), multiple functions and validation paths | Y: Python and Cython algorithms in [source tree](https://github.com/NicolasHug/Surprise) | Y: CPU algorithms and Python/Cython code in [source tree](https://github.com/benfred/implicit) |
| C4 Functional tests | Y: [document-store tests](https://github.com/deepset-ai/haystack/blob/v2.18.0/test/document_stores/test_in_memory.py) and [retriever tests](https://github.com/deepset-ai/haystack/blob/v2.18.0/test/components/retrievers/test_in_memory_bm25_retriever.py) | P: tests/examples available in repo, not executed | P: tests/examples available in repo, not executed |
| C5 Ground truth | Y: [BEIR SciFact](https://github.com/beir-cellar/beir/wiki/Datasets-available) includes judged query-document relevance; archive retrieved and verified | Y: [MovieLens 100K](https://grouplens.org/datasets/movielens/100k/) user ratings; data terms apply | P: held-out interactions from MovieLens could be used, but relevance threshold and protocol must be defined |
| C6 Evaluation | Y: Recall@10 and MRR@10 using qrels, with fixed corpus | Y: RMSE/MAE and cross-validation in [README](https://github.com/NicolasHug/Surprise) | Y: ranking evaluation with appropriate held-out feedback; unobserved items are not proven negatives |
| C7 History | Y: [upstream pull requests](https://github.com/deepset-ai/haystack/pulls), public history | Y: [upstream pull requests](https://github.com/NicolasHug/Surprise/pulls) | Y: [upstream pull requests](https://github.com/benfred/implicit/pulls) |
| C8 DevOps | Y: [existing workflows](https://github.com/deepset-ai/haystack/tree/v2.18.0/.github/workflows), small CPU workflow feasible | P: automated test workflow feasible, native build requirements need checking | P: CI feasible, compiled dependencies may add complexity |
| C9 Setup feasibility | Y: local CPU-only setup and two functions successfully tested; Windows not yet tested | P: documented installation but Cython/NumPy compatibility needs testing | P: CPU wheels documented but editable source builds not verified |
| C10 Future labs | Y: scoped search component and benchmark data support all four labs | Y: explicit ratings and source history support appropriate investigations | P: useful algorithms and test data but source installation is an unresolved risk |

### Ground-truth verification

A functional oracle checks whether a defined operation behaves correctly (for example, retrieving only a document whose category matches the filter). A relevance judgment provides independent reference evidence about whether a retrieved document is actually relevant. The two are not interchangeable. The BEIR SciFact archive was downloaded and inspected: 5,183 corpus documents, 1,109 queries, and 339 test qrel rows (excluding header). These rows represent relevance judgments, not necessarily distinct queries. Dataset: https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip. The corpus and qrels will not be committed to the fork; data usage terms and upstream dataset rights must be respected. Evidence: lab5/evidence/scifact-check.txt.

## Decision

Preferred SUT: Haystack v2.18.0, scoped to the in-memory BM25 retrieval component rather than the entire framework. It can index documents and retrieve ranked results without an external API key, GPU, database server or pretrained model. The two baseline operations worked using the checked-out source.

Backup: Surprise, if the instructor rejects the proposed scope or Haystack cannot run in the target CI environment. Source installation must first be verified for the backup.

The class has another Haystack project, so the proposed individual perspective is maintainability and regression verification of metadata-filtered retrieval, an accuracy comparison of BM25 configurations (including BM25Plus if applicable), and a Lab 9 Track B study of change size versus integration time (R3) rather than the existing team's R5 topic. Instructor confirmation of this distinct scope and research direction is required.

## Repository provenance

- Upstream: https://github.com/deepset-ai/haystack
- Tag: v2.18.0
- Original commit: `06f4726c318ea01127e624794b08faa93f0878f5`
- Source permalink: https://github.com/deepset-ai/haystack/tree/06f4726c318ea01127e624794b08faa93f0878f5
- Working branch: `semester-investigation`, created from the pinned tag and pushed to the student fork
- Student fork: https://github.com/Salman89dev/haystack
- Remote branch: https://github.com/Salman89dev/haystack/tree/semester-investigation
- Published baseline commit: https://github.com/Salman89dev/haystack/commit/06f4726c318ea01127e624794b08faa93f0878f5
- Team registration and instructor approval: Pending.
- Licence: Apache-2.0; see upstream LICENSE.
- Baseline environment: Linux, Python 3.12.16, Git 2.56.1, Haystack 2.18.0. Windows Git 2.53.0.windows.1 verified; the pinned repository was cloned and the investigation branch successfully pushed from Windows. Haystack functional checks were executed on Linux, not on Windows.

## Actual execution

The upstream tag was cloned and installed in a Python virtual environment with `python -m pip install -e ./haystack`. The certificate bundle of the execution environment was used for Git HTTPS. The imported module path points to the local repository, not a separately installed Haystack wheel. `pip check` reported no broken requirements. The dependency list is saved in lab5/evidence/requirements-lock.txt.

Official usage documentation: [InMemoryBM25Retriever](https://docs.haystack.deepset.ai/docs/inmemorybm25retriever). Pinned implementation: [retriever source](https://github.com/deepset-ai/haystack/blob/v2.18.0/haystack/components/retrievers/in_memory/bm25_retriever.py).

| Operation | Exact command and inputs | Observed outcome | Status |
|---|---|---|---|
| Installation | `python -m venv .venv`; editable installation from the checked-out source | Package version 2.18.0; import from local source | Pass |
| Keyword retrieval | `python lab5/explore_bm25.py`; three in-memory documents; query "scientific computing", top_k=1 | Returned d1; BM25L score 2.1561 | Pass |
| Metadata-filtered retrieval | Same script; query "Python", category = wildlife | Returned only d3; score 0.5747 | Pass |

The functional script contains assertions for both outcomes. Full output: lab5/evidence/baseline.txt. These three toy documents serve as functional checks only, not a benchmark of retrieval accuracy.

## Feasibility for future labs – LLM-assisted assessment and verification

| Lab | Suitable? | Proposed work, tools and verified evidence | Main concern |
|---|---|---|---|
| 6 Static analysis/refactoring | Yes | Ruff or complementary complexity/duplication check, scoped to BM25 document store and retriever. Pinned source and test files verified; use GitHub Actions for pre/post scans and behavior tests. | Large repo; select actual observed issues, not assumed smells. |
| 7 DevOps | Yes | Run CPU-only metadata-filter retrieval in GitHub Actions, introduce a small controlled filter behavior change, verify detection and correction with regression tests. Existing workflows verified. | Review inherited workflows and avoid secrets or expensive integrations. |
| 8 AI quality | Yes | Compare two BM25 variants (source supports BM25L, BM25Okapi and BM25Plus), using the same SciFact corpus and test qrels. Compute Recall@10 and MRR@10. | Keep queries, filters, cutoffs and preprocessing fixed; qrels may be incomplete. |
| 9 Empirical study | Yes, subject to approval | R3: examine upstream PR change size and elapsed integration time, with documented sampling and Spearman correlation. | PR duration is not reviewer delay; review types, bots and PR complexity confound association. |

The LLM suggested offline BM25 retrieval, Ruff, GitHub Actions, SciFact qrels and a repository study. Verification against the pinned source confirmed the scoring variants, test files, CI configuration and successful CPU execution. The SciFact zip was downloaded and inspected. No paid LLM or neural embedding service is needed for this scope. Actual GitHub Actions execution, full benchmark evaluation and instructor approval are still unverified; they belong to the subsequent labs.

## Approval / action

- Date of record: 20 December 2026.
- Local software baseline: verified.
- Before Lab 6: commit this selection record to the published branch, register the individual team and obtain instructor approval.
- Instructor approval and team registration are not yet confirmed.
