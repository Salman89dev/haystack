"""Characterization checks for three BM25 variants, preserving baseline output."""
import json
import math
from pathlib import Path
from haystack import Document
from haystack.document_stores.in_memory import InMemoryDocumentStore

def observe():
    results = {}
    for algorithm in ("BM25L", "BM25Okapi", "BM25Plus"):
        store = InMemoryDocumentStore(bm25_algorithm=algorithm)
        store.write_documents([
            Document(id="d1", content="Python scientific computing data analysis", meta={"group":"tech"}),
            Document(id="d2", content="Python programming language", meta={"group":"tech"}),
            Document(id="d3", content="Python snakes live in warm habitats", meta={"group":"nature"}),
            Document(id="d4", content="Java backend services", meta={"group":"tech"}),
            Document(id="d5", content=None, meta={"group":"tech"}),
        ])
        cases = {
            "science": {"query":"scientific computing", "top_k":1},
            "python": {"query":"python", "top_k":5},
            "filtered": {"query":"python", "filters":{"field":"meta.group","operator":"==","value":"nature"}, "top_k":3},
            "scaled": {"query":"python", "top_k":3, "scale_score":True},
            "missing_filter": {"query":"python", "filters":{"field":"meta.group","operator":"==","value":"missing"}},
            "repeated": {"query":"python python", "top_k":2},
        }
        for name, kwargs in cases.items():
            docs = store.bm25_retrieval(**kwargs)
            results[f"{algorithm}/{name}"] = [[d.id, d.score] for d in docs]
            assert all(d.id != "d5" for d in docs)
            if name == "science":
                assert [d.id for d in docs] == ["d1"]
            if name == "filtered":
                assert all(d.id == "d3" for d in docs)
            if name == "missing_filter":
                assert docs == []
        try:
            store.bm25_retrieval(query="")
        except ValueError:
            pass
        else:
            raise AssertionError("Empty query should be rejected.")
        store.shutdown()
    return results

if __name__ == "__main__":
    actual = observe()
    expected = json.loads(Path("lab6/bm25_baseline.json").read_text(encoding="utf-8"))
    assert actual.keys() == expected.keys()
    for case, rows in actual.items():
        old = expected[case]
        assert [x[0] for x in rows] == [x[0] for x in old], case
        assert all(math.isclose(a[1], b[1], rel_tol=1e-10, abs_tol=1e-10) for a,b in zip(rows,old)), case
        print(f"PASS {case}: {rows}")
    print(f"Passed {len(actual)} baseline comparisons and empty-query checks for all three variants.")
