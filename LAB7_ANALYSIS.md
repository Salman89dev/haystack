# Lab #7 — From Code to Operation: Investigation Record

**Team:** Salman-Retrieval  
**Student:** Muhammad Salman — @Salman89dev (individual)  
**Fork / working branch:** https://github.com/Salman89dev/haystack/tree/lab7-delivery (from semester-investigation)  
**Upstream project and pinned version:** https://github.com/deepset-ai/haystack — v2.18.0, `06f4726c318ea01127e624794b08faa93f0878f5`  
**Starting revision after Lab 6:** [6d2d959e44fed88a99e98c721dc5401de66dd084](https://github.com/Salman89dev/haystack/commit/6d2d959e44fed88a99e98c721dc5401de66dd084)

## 1. Stakeholder, goal and selected functionality

**Stakeholder concern:** Sam, Release Engineer, needs confidence that the code from our fork installs and runs in a clean environment and that the delivery checks can identify and verify a change in retrieval behavior.

**GQM goal:** Analyze the deployment and execution of a Haystack BM25-based help-desk knowledge search for the purpose of evaluating delivery confidence, with respect to reproducibility and detection of behavioral changes, from the viewpoint of Sam, in the context of the approved fork on a GitHub-hosted Ubuntu runner.

| Question | Question wording | Evidence / measurement and why it helps |
|---|---|---|
| Q1 | Can the checked-out fork be installed and used to retrieve a meaningful result in a fresh runner? | Checkout SHA, source module path, Python and dependency versions, installation status, actual retrieved document ID and successful checks. |
| Q2 | Can an automated check distinguish an intentional change in article eligibility while preserving an unaffected retrieval case? | Before/after IDs and article status, old and new contract assertions, identical VPN query and top-k invariant. |

**Selected function/component:** [InMemoryBM25Retriever.run](https://github.com/Salman89dev/haystack/blob/6d2d959e44fed88a99e98c721dc5401de66dd084/haystack/components/retrievers/in_memory/bm25_retriever.py), called by the new application-facing function `search_knowledge` in [`lab7/knowledge_search.py`](https://github.com/Salman89dev/haystack/blob/2deb576a16862fdd83f0d390a095a58e2690484d/lab7/knowledge_search.py). It indexes real text documents and returns ranked results using the approved project's BM25 functionality.

**Representative input and baseline expectation:** Three small help-desk articles with IDs archived-password, active-password and active-vpn. The first is archived, the other two are active. Searching for "password reset" with top_k=1 returns archived-password under the original unfiltered contract.

**Planned small behavior change:** Require article metadata status=active at retrieval time. The password query should return active-password rather than an archived article. This is a plausible application requirement because outdated instructions should not be recommended. The BM25 algorithm and test corpus remain unchanged.

**What must still work unchanged?** Searching for "vpn connection" with top_k=1 must still return active-vpn, and both queries must return exactly one document.

## 2. Baseline: deploy and execute on GitHub

| Evidence | Baseline |
|---|---|
| Baseline commit SHA | [2deb576a16862fdd83f0d390a095a58e2690484d](https://github.com/Salman89dev/haystack/commit/2deb576a16862fdd83f0d390a095a58e2690484d) |
| Workflow | [lab7-delivery.yml](https://github.com/Salman89dev/haystack/blob/2deb576a16862fdd83f0d390a095a58e2690484d/.github/workflows/lab7-delivery.yml) |
| Environment | GitHub-hosted Ubuntu 24.04, Python 3.11.18, Haystack 2.18.0, NumPy 2.4.6; CPU-only. Full installed dependency versions are preserved in the artifact. |
| Installation and source verification | Actions checks out the commit, runs `python -m pip install -e .` and `python -m pip check`. The checker verifies the checkout SHA against GITHUB_SHA and the imported module against the checkout path. The observed module was `/home/runner/work/haystack/haystack/haystack/__init__.py`. |
| Functional case | [check_delivery.py](https://github.com/Salman89dev/haystack/blob/2deb576a16862fdd83f0d390a095a58e2690484d/lab7/check_delivery.py) creates three text articles, indexes them with InMemoryDocumentStore, and calls the application-facing BM25 retriever for password and VPN queries. |
| Expected vs observed | Password: archived-password as expected (archived, score 1.5287421710). VPN: active-vpn as expected (active, score 2.2427498163). Both queries return exactly one document. |
| Checks | Baseline password contract and independent VPN/top-k invariant passed. |
| Actions run | [Run #1 — success](https://github.com/Salman89dev/haystack/actions/runs/50927178753). |

The installed source was actually executed in a fresh runner and produced the expected results, rather than only being imported. This establishes delivery feasibility for this small component and its case, not the deployability of every Haystack integration.

## 3. Controlled change and verification

**Source/function changed:** [search_knowledge](https://github.com/Salman89dev/haystack/blob/0413e0284c93e4a5dbb87b23d4006dc889d147a4/lab7/knowledge_search.py) — the application-facing function adds a filter to the existing call to InMemoryBM25Retriever.run:

```python
retriever.run(query=query, top_k=top_k,
              filters={"field": "meta.status", "operator": "==", "value": "active"})
```

**Reason for change:** Archived help-desk articles may contain outdated instructions. Restrict results to active articles before ranking and returning them. Neither the core BM25 formulas nor the input documents are modified.

**Code-change commit:** [0413e0284c93e4a5dbb87b23d4006dc889d147a4](https://github.com/Salman89dev/haystack/commit/0413e0284c93e4a5dbb87b23d4006dc889d147a4). The subsequent [contract update](https://github.com/Salman89dev/haystack/commit/25911a24e1e5b6bb8f5113aa79c6e86fc5f2bf70) changes only the expected contract from baseline to active-only.

| Item | Before | After |
|---|---|---|
| Same input | Three fixed articles; password reset and vpn connection queries, top_k=1 | Same articles, text, metadata, queries and top_k |
| Expected behavior | All articles eligible; archived-password is top result | Only active articles eligible; active-password is top result |
| Observed password result | archived-password (archived), 1.5287421710 | active-password (active), 1.1273735702 |
| Automated case check | Baseline password assertion passed | Active-only password assertion passed; old result explicitly rejected |
| Unchanged regression/invariant | active-vpn, score 2.2427498163; exactly one result per query | active-vpn, same score; exactly one result per query |
| GitHub Actions | [Run #1](https://github.com/Salman89dev/haystack/actions/runs/50927178753) — success | [Run #3](https://github.com/Salman89dev/haystack/actions/runs/50928954242) — success |
| Commit SHA | [2deb576a16862fdd83f0d390a095a58e2690484d](https://github.com/Salman89dev/haystack/commit/2deb576a16862fdd83f0d390a095a58e2690484d) | [25911a24e1e5b6bb8f5113aa79c6e86fc5f2bf70](https://github.com/Salman89dev/haystack/commit/25911a24e1e5b6bb8f5113aa79c6e86fc5f2bf70) |

**Challenge run:** [Run #2](https://github.com/Salman89dev/haystack/actions/runs/50928300995) executed the changed code with the unchanged baseline contract at [0413e0284c93e4a5dbb87b23d4006dc889d147a4](https://github.com/Salman89dev/haystack/commit/0413e0284c93e4a5dbb87b23d4006dc889d147a4). The VPN/top-k invariant passed. The password assertion failed because it expected archived-password but received active-password. GitHub Actions reported failure (exit code 1), confirming that the check detected the changed result rather than silently accepting it. The score for the changed password case was 1.1273735702, the same as the final run.

The next commit updated only the expected contract. The unchanged script then checked the new password ID, the active status of the results, explicit rejection of the old password result, and the original VPN/top-k invariant. Run #3 passed. This is an intentional change in an observable application behavior, not a change to the test data or an unrelated test fix.

**Unexpected failures:** The dedicated Lab 7 runs had no unexpected failures. The inherited Check Release Notes workflow failed because a release note was missing: https://github.com/Salman89dev/haystack/actions/runs/50930603261. This was separate from the successful delivery verification. Run #2 was deliberately challenged with the old expectation, not an installation problem. The GitHub artifacts from all three runs preserve the exact checkout, Python version, installed dependency versions and behavior output. The baseline and final dependency lists match apart from the editable project's revision.

## 4. Engineering judgment and submission

**Answer Q1:** Yes for the selected component. The Ubuntu workflow installed the fork in editable mode, checked the actual source path and commit, and verified meaningful document retrieval under both contracts.

**Answer Q2:** Yes for the selected case. The old password expectation failed after the eligibility change, the new expectation passed, and the unchanged VPN/top-k invariant passed throughout.

**Release decision:** Accept the active-only application change for this bounded use case. It meets the intended contract and maintains the independent regression check. The deliberately failing intermediate commit is not the final version.

**Important limitation:** The fixture has only three articles and two queries. It does not show behavior for all possible queries, missing metadata, an all-archived corpus, or larger datasets. This is delivery and behavioral evidence, not a production deployment, retrieval accuracy benchmark or comprehensive regression suite. Dependency versions were recorded, not fully locked before installation.

| GitHub evidence | Link |
|---|---|
| Lab #7 pull request within the fork | https://github.com/Salman89dev/haystack/pull/1 |
| Merged commit on semester-investigation | https://github.com/Salman89dev/haystack/commit/dd7dc5a83f353e6607d3c91aff4dce6ae0cdfb56 |
| Final analysis on merged branch | [LAB7_ANALYSIS.md](https://github.com/Salman89dev/haystack/blob/semester-investigation/LAB7_ANALYSIS.md) |
| Muhammad Salman — baseline pipeline and case | [Baseline commit](https://github.com/Salman89dev/haystack/commit/2deb576a16862fdd83f0d390a095a58e2690484d) |
| Muhammad Salman — behavior change | [Filter commit](https://github.com/Salman89dev/haystack/commit/0413e0284c93e4a5dbb87b23d4006dc889d147a4) |
| Muhammad Salman — new contract verification | [Contract commit](https://github.com/Salman89dev/haystack/commit/25911a24e1e5b6bb8f5113aa79c6e86fc5f2bf70) |

**LLM assistance:** ChatGPT assisted with selecting the bounded scenario, drafting the workflow, Python scripts, checks and investigation record. I ran the checker in Windows PowerShell, applied the filter, changed the contract, committed and pushed the three revisions using my GitHub account, and obtained the actual GitHub Actions artifacts. The results above are based on those executions.

**Submission:** The individual submission text file will contain my full name, fork URL, merged commit URL and final analysis URL. For non-attending students, submission is at the end of classes.
