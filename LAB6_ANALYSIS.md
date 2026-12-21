# Lab #6 – Investigation Record

**Team / student:** Salman-Retrieval / Muhammad Salman (Salman89dev)  
**Mode:** Individual  
**Approved upstream project:** https://github.com/deepset-ai/haystack  
**Fork / working branch:** https://github.com/Salman89dev/haystack/tree/semester-investigation  
**Original Lab #5 version:** `06f4726c318ea01127e624794b08faa93f0878f5` (v2.18.0)  
**Lab #6 pre-refactoring baseline:** [48493c17da8e4a157aec0935e92f56a75504e266](https://github.com/Salman89dev/haystack/commit/48493c17da8e4a157aec0935e92f56a75504e266)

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

**Analysis configuration:** Both runs use Python 3.11 on GitHub Actions (Ubuntu 24.04), Ruff 0.14.4 with `--isolated --select C901,PLR0912,PLR0913,PLR0915` and default thresholds. The two files analyzed are `haystack/document_stores/in_memory/document_store.py` and `haystack/components/retrievers/in_memory/bm25_retriever.py`. All other files, tests, generated code and dependencies are outside the static-analysis scope. The same AST inspection script and regression fixture are used in each run. See the [workflow](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/.github/workflows/lab6-quality.yml).

**Baseline GitHub scan and tests:** [Run #1](https://github.com/Salman89dev/haystack/actions/runs/50919436249) — successful. The downloaded artifact contains the Ruff JSON, scoring duplication report, dependency list and test outputs.

| Selected smell | Found / not found / not assessable | Evidence | Interpretation |
|---|---|---|---|
| Long Method | Potential symptom; not confirmed | [Embedding scoring method](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L629); C901 complexity 11 > 10 | Complexity is above the threshold, but this is not proof of excessive method length. No PLR0912 or PLR0915 warnings were reported in scope. |
| Long Parameter List | Found by rule; concern uncertain | [Constructor](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L63); PLR0913 7 > 5 | Parameters expose distinct configuration choices. A redesign may affect users. |
| Duplicated Code | Found | [BM25L](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L224-L237), [BM25Okapi](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L282-L295), [BM25Plus](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L332-L345); [AST inspection script](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/lab6/inspect_scoring.py) | Three scoring methods repeat the same four-statement block. Their formulas differ, but the document-scoring process is shared. |

**Candidate issues inspected in source:**

| Candidate | File/entity permalink | Observation | Maintenance consequence / uncertainty |
|---|---|---|---|
| C1 | [Document store: scoring methods](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L194-L345) | The same statistics lookup, nested accumulation loops and result construction occur in three BM25 variants. | A change to this common logic may need to be applied in three places, increasing the possibility of inconsistent updates. |
| C2 | [Document store constructor](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L63) | Seven arguments according to Ruff. | More configuration to understand, but separate options are meaningful. A parameter-object refactor could break existing callers. |
| C3 | [Embedding similarity method](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/haystack/document_stores/in_memory/document_store.py#L629) | Cyclomatic complexity 11, above the configured limit of 10. | Several execution paths may complicate maintenance. The method is outside BM25 behavior covered by the current regression fixture. |

**Challenged warning / missed issue:** Ruff did not flag the repeated BM25 block using the chosen rules. The AST comparison and source inspection uncovered it. The constructor warning was kept rather than treating every large parameter list as debt that must be repaid. The AST check detects exact equality of a specific block across three methods, not all forms of duplication in the repository.

## Task 3 – Prioritize technical debt and plan refactoring

| Candidate | Expected future impact | Effort and behavior risk | Decision |
|---|---|---|---|
| C1 | Repeated maintenance effort if shared scoring logic changes; directly relevant to the selected BM25 component. | Low/moderate effort; risk of accidentally changing formula evaluation, floating-point accumulation or document order. | Prioritize: extract common logic without changing any individual formula. |
| C2 | Potential call-site complexity, but no demonstrated current defect. | Moderate effort and public API compatibility risk. | Defer; the existing configuration is useful. |
| C3 | Potential maintenance effort in embedding similarity computation. | Moderate effort; separate regression coverage needed. | Defer; the issue is outside the chosen BM25 behavior. |

| Contributor | Candidate | Refactoring | Expected benefit | Planned GitHub verification |
|---|---|---|---|---|
| Muhammad Salman / Salman89dev | C1 | Extract Method: move the common accumulation loop into a private helper. | One implementation to maintain while keeping the three variant-specific formulas separate. | Re-run the same Ruff and AST scans, all 18 fixed-input score/ranking comparisons, three empty-query checks, and both Lab 5 functional checks. |

## Task 4 – Refactor, verify and commit

The new private method [`_score_bm25_documents`](https://github.com/Salman89dev/haystack/blob/477958baadb718f844153e0cd6888d581dd3479c/haystack/document_stores/in_memory/document_store.py#L192-L212) accepts the documents, IDF values and a variant-specific term-frequency function. It performs the shared statistics lookup, score accumulation and result construction. The three BM25 methods retain their original formulas and call the helper. No intended retrieval behavior or public API is changed. The source change is limited to one file (26 insertions, 43 deletions, net reduction of 17 lines).

- **Baseline revision and run:** [Commit](https://github.com/Salman89dev/haystack/commit/48493c17da8e4a157aec0935e92f56a75504e266) · [GitHub Actions #1](https://github.com/Salman89dev/haystack/actions/runs/50919436249) (success).
- **Refactored revision:** [477958baadb718f844153e0cd6888d581dd3479c](https://github.com/Salman89dev/haystack/commit/477958baadb718f844153e0cd6888d581dd3479c).
- **After-refactoring scan and verification:** [GitHub Actions #2](https://github.com/Salman89dev/haystack/actions/runs/50921302370) (success).
- **Fixed expectations:** [baseline fixture](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/lab6/bm25_baseline.json) and [regression checker](https://github.com/Salman89dev/haystack/blob/48493c17da8e4a157aec0935e92f56a75504e266/lab6/check_bm25.py). No changes were made to these files during refactoring.

| Metric / check | Before (run #1) | After (run #2) | Interpretation |
|---|---:|---:|---|
| Exact repeated four-statement block groups | 1 | 0 | The selected duplication was removed. |
| Copies belonging to repeated groups | 3 | 0 | Three copies replaced by one common implementation; the remaining shared implementation is not a duplicate. |
| BM25L method source lines (incl. docstring) | 46 | 33 | Common logic extracted. |
| BM25Okapi method source lines | 57 | 44 | Common logic extracted. |
| BM25Plus method source lines | 49 | 36 | Common logic extracted. |
| Ruff findings (PLR0913 / C901) | 2 | 2 | Both unrelated findings remain. No new findings under these rules. |
| Fixed-input regression comparisons | 18/18 | 18/18 | Identical document IDs, order and scores within the specified tolerance (1e-10). |
| Empty-query checks | 3/3 | 3/3 | All three variants retain this behavior. |
| Lab 5 functional checks | 2/2 | 2/2 | Existing retrieval smoke checks still pass. |

The before and after regression output files match exactly. The same is true of the two Lab 5 smoke-check outputs. The two Ruff findings are still the constructor (7 > 5 arguments) and the embedding similarity method (complexity 11 > 10); the latter moves from line 629 to line 612. Both runs reported the same dependency versions apart from the checked-out project revision.

**Answers to the original GQM questions:**

- **Q1:** The repeated BM25 scoring procedure is the main actionable maintainability concern in the selected retrieval code. The other findings require more context before changing the implementation. A warning count alone does not identify which issue is worth fixing first.
- **Q2:** The shared helper removed the detected duplication while all chosen behavior checks passed. This makes changes to the common scoring procedure possible in one place instead of three.

**Conclusion and limits:** The targeted duplication has been removed. The two Ruff warnings remain because they concern different issues. The small regression fixture supports behavior preservation for its tested cases, not full equivalence for every possible input. The inspection does not measure overall repository duplication, real maintenance costs or retrieval effectiveness on a large dataset.

### Individual implementation commits – permanent GitHub links

| Contributor | Issue | Change | Permanent commit | GitHub Actions |
|---|---|---|---|---|
| Muhammad Salman / Salman89dev | C1 | Extract shared BM25 document scoring loop | [Refactoring commit](https://github.com/Salman89dev/haystack/commit/477958baadb718f844153e0cd6888d581dd3479c) | [Run #2](https://github.com/Salman89dev/haystack/actions/runs/50921302370) |

**Completed template location:** [LAB6_ANALYSIS.md](https://github.com/Salman89dev/haystack/blob/semester-investigation/LAB6_ANALYSIS.md).

**Template/report commit link:** https://github.com/Salman89dev/haystack/commit/4f111e971af5f43ea61d1e6f0a081d320ceb7b83

**Evidence preservation:** Both GitHub runs are linked above. Their downloaded artifacts (Ruff JSON, regression output, scope-specific duplication results, dependencies and Lab 5 check output) are retained for the final lab submission. Essential figures are recorded in the comparison table because workflow artifacts may expire.

