"""Evaluate two Haystack BM25 variants on the complete BEIR SciFact test split."""
import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

import haystack
from haystack import Document
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore

URL = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
SHA256 = "536e14446a0ba56ed1398ab1055f39fe852686ecad24a6306c80c490fa8e0165"
K = 10
ALGORITHMS = ("BM25L", "BM25Okapi")


def metrics(ranked, relevant):
    assert relevant and len(ranked) <= K and len(ranked) == len(set(ranked))
    hits = [i for i, doc_id in enumerate(ranked, 1) if doc_id in relevant]
    return len(hits) / len(relevant), (1 / hits[0] if hits else 0.0)


def load_data(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest == SHA256, f"Unexpected dataset hash: {digest}"
    with zipfile.ZipFile(archive) as z:
        def records(name):
            return [json.loads(line) for line in z.read(f"scifact/{name}").decode("utf-8").splitlines() if line]

        corpus = records("corpus.jsonl")
        queries = records("queries.jsonl")
        qrels = defaultdict(set)
        with z.open("scifact/qrels/test.tsv") as raw:
            for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8"), delimiter="\t"):
                if int(row["score"]) > 0:
                    qrels[row["query-id"]].add(row["corpus-id"])

    texts = {str(q["_id"]): q["text"] for q in queries}
    ids = {str(d["_id"]) for d in corpus}
    assert len(corpus) == len(ids) == 5183
    assert len(queries) == len(texts) == 1109
    assert len(qrels) == 300 and sum(map(len, qrels.values())) == 339
    assert all(q in texts and texts[q].strip() and rel <= ids for q, rel in qrels.items())
    return corpus, texts, qrels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("lab8-data/scifact.zip"))
    parser.add_argument("--output", type=Path, default=Path("lab8-reports"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    module = Path(haystack.__file__).resolve()
    assert module == (root / "haystack" / "__init__.py").resolve()
    if os.environ.get("GITHUB_SHA"):
        assert sha == os.environ["GITHUB_SHA"]
    print(f"Checkout SHA: {sha}\nHaystack {haystack.__version__}: {module}", flush=True)

    # Check the metric implementation with known answers before evaluating.
    assert metrics(["x", "r1", "r2"], {"r1", "r2", "r3"}) == (2 / 3, 0.5)
    assert metrics(["x"], {"r1"}) == (0.0, 0.0)
    assert metrics([], {"r1"}) == (0.0, 0.0)
    if not args.archive.exists():
        args.archive.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(URL, headers={"User-Agent": "SciFact-educational-evaluation/1.0"})
        with urllib.request.urlopen(req, timeout=120) as response:
            args.archive.write_bytes(response.read())
    corpus, texts, qrels = load_data(args.archive)
    query_ids = sorted(qrels)
    print(f"Corpus: {len(corpus)}; test queries: {len(query_ids)}; positive judgments: {sum(map(len, qrels.values()))}", flush=True)
    rows = []
    summaries = []
    for algorithm in ALGORITHMS:
        store = InMemoryDocumentStore(bm25_algorithm=algorithm)
        try:
            docs = [Document(id=str(d["_id"]), content=f'{d["title"]} {d["text"]}'.strip()) for d in corpus]
            assert store.write_documents(docs) == len(corpus)
            retriever = InMemoryBM25Retriever(document_store=store, top_k=K, scale_score=False)
            algorithm_rows = []
            for index, qid in enumerate(query_ids, 1):
                ranked = [d.id for d in retriever.run(query=texts[qid])["documents"]]
                recall, mrr = metrics(ranked, qrels[qid])
                algorithm_rows.append({"algorithm": algorithm, "query_id": qid,
                                       "relevant_ids": sorted(qrels[qid]), "retrieved_ids": ranked,
                                       "recall_at_10": recall, "rr_at_10": mrr})
                if index % 50 == 0:
                    print(f"{algorithm}: {index}/{len(query_ids)} queries", flush=True)
            rows.extend(algorithm_rows)
            summaries.append({"algorithm": algorithm, "queries": len(algorithm_rows),
                              "recall_at_10": mean(r["recall_at_10"] for r in algorithm_rows),
                              "mrr_at_10": mean(r["rr_at_10"] for r in algorithm_rows),
                              "queries_with_hit": sum(r["rr_at_10"] > 0 for r in algorithm_rows),
                              "queries_without_hit": sum(r["rr_at_10"] == 0 for r in algorithm_rows),
                              "queries_full_recall": sum(r["recall_at_10"] == 1 for r in algorithm_rows)})
        finally:
            store.shutdown()

    report = {"checkout_sha": sha, "haystack_version": haystack.__version__, "module_path": str(module),
              "dataset_url": URL, "dataset_sha256": SHA256, "split": "test", "corpus_documents": len(corpus),
              "test_queries": len(query_ids), "positive_judgments": sum(map(len, qrels.values())),
              "top_k": K, "preprocessing": "title + space + abstract; Haystack default tokenizer and BM25 parameters",
              "scale_score": False, "results": summaries}
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (args.output / "per_query.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
