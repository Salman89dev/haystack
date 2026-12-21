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

**Selected function/component:** [InMemoryBM25Retriever.run](https://github.com/Salman89dev/haystack/blob/6d2d959e44fed88a99e98c721dc5401de66dd084/haystack/components/retrievers/in_memory/bm25_retriever.py), called by the new application-facing function `search_knowledge` in `lab7/knowledge_search.py`. It indexes real text documents and returns ranked results using the approved project's BM25 functionality.

**Representative input and baseline expectation:** Three small help-desk articles with IDs archived-password, active-password and active-vpn. The first is archived, the other two are active. Searching for "password reset" with top_k=1 returns archived-password under the original unfiltered contract.

**Planned small behavior change:** Require article metadata status=active at retrieval time. The password query should return active-password rather than an archived article. This is a plausible application requirement because outdated instructions should not be recommended. The BM25 algorithm and test corpus remain unchanged.

**What must still work unchanged?** Searching for "vpn connection" with top_k=1 must still return active-vpn, and both queries must return exactly one document.

## 2. Baseline: deploy and execute on GitHub

The workflow checks out the source, uses Ubuntu 24.04 and Python 3.11, installs the project in editable mode, runs pip check and executes the case. The checker verifies the module is loaded from the repository and the SHA matches the workflow commit. Actual GitHub evidence and outcomes will be recorded after the baseline run.

## 3. Controlled change and verification

Pending baseline GitHub evidence. The plan is to make the application-facing filter change, challenge the unchanged baseline contract, then verify the new contract with the same corpus and unchanged VPN/top-k invariant.

## 4. Engineering judgment and submission

Pending verification, pull request and merge into semester-investigation.

**LLM assistance:** ChatGPT assisted with selecting a bounded scenario, drafting the workflow, Python scripts, checks and investigation record. GitHub-hosted execution and verification evidence are to be collected from the actual fork before completing this record.
