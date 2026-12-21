# Lab #6 – Investigation Record

**Team / student:** Salman-Retrieval / Muhammad Salman (Salman89dev)  
**Mode:** Individual  
**Approved upstream project:** https://github.com/deepset-ai/haystack  
**Fork / working branch:** https://github.com/Salman89dev/haystack/tree/semester-investigation  
**Original Lab #5 version:** `06f4726c318ea01127e624794b08faa93f0878f5` (v2.18.0)  
**Source revision before Lab 6:** [fc5d99b5752bcf8ee341b96f737cffd24f97da50](https://github.com/Salman89dev/haystack/commit/fc5d99b5752bcf8ee341b96f737cffd24f97da50). The baseline workflow commit will be recorded separately before any source refactoring.

## Task 1 – Stakeholder, GQM and code smell selection

**Alex, Software Maintainer:** “Our software keeps evolving. Future contributors need to understand and modify its components, but certain design choices might make that work unnecessarily difficult. Please investigate possible code smells, identify maintainability concerns worth addressing, and demonstrate a focused improvement without changing the software's intended behavior.”

**Goal:** Analyze the Haystack in-memory document store and BM25 retriever for the purpose of improving their implementation, with respect to maintainability (modifiability and analysability), from the viewpoint of Alex, in the context of CPU-based document retrieval in Haystack v2.18.0.

| Question | Measurement or observation | Rationale |
|---|---|---|
| Q1: Which implementation structures in the selected component create plausible difficulties for future maintenance? | Ruff complexity, branch, statement and argument findings; exact repeated statement block counts; manual source inspection | Locate candidate problems and distinguish a genuine maintenance concern from an ordinary warning. |
| Q2: Can a focused refactoring reduce a verified maintenance concern while preserving the selected retrieval behavior? | Before/after identical scan scope, duplicated scoring-block counts, fixed-input regression comparisons of document IDs, order and scores | Check structural change and behavior separately. Passing checks alone cannot prove full equivalence or future maintenance savings. |

| Selected smell | Lecture slides | Why relevant | Investigation |
|---|---|---|---|
| Long Method | 38–41 | Many responsibilities and nested branches may increase change difficulty | Ruff C901, PLR0912 and PLR0915 as symptoms; manual method inspection |
| Long Parameter List | 47 | Many independent parameters may complicate calls and change | Ruff PLR0913; examine whether the parameters serve legitimate distinct configuration |
| Duplicated Code | 78–80 | Copies of a scoring procedure could require coordinated updates | Exact four-statement AST comparison across the three scoring methods; inspect corresponding source manually |

**Primary tool:** [Ruff](https://docs.astral.sh/ruff/) 0.14.4, executed on GitHub Actions. Complementary evidence: a small Python AST block comparison and manual source inspection (not a general-purpose duplication scanner). Rules are used as indicators rather than diagnoses.

## Task 2 – Detect and investigate code smells

**Planned configuration:** two handwritten source files, `haystack/document_stores/in_memory/document_store.py` and `haystack/components/retrievers/in_memory/bm25_retriever.py`. Ruff uses `--isolated` with C901, PLR0912, PLR0913 and PLR0915 to avoid inherited rule exclusions; default thresholds. The remaining repository, tests and generated files are outside the static-analysis scope. GitHub Action runs CPU-only with Python 3.11.

**Baseline GitHub run:** Pending execution of the workflow; do not treat local preview as the assessed scan.

The fixed regression fixture covers three BM25 variants across six queries/configurations each. Expected scores are captured from the unchanged source; the same expected JSON will be preserved for post-refactoring checking. This is a characterization test, not an accuracy benchmark.

Task 2 findings, candidate source links and actual GitHub output will be completed after the baseline run.

## Task 3 – Prioritize technical debt and plan refactoring

Pending assessment of the baseline GitHub findings. Compare at least two investigated candidates and document why a selected improvement is worth the effort and risk.

## Task 4 – Refactor, verify and commit

Pending. Source changes must not be made before the baseline scan and regression checks have been recorded. The after-refactoring scan must use the same tool rules, scope and regression expectations.

