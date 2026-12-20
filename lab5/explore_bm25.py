"""Small functional baseline for pinned Haystack v2.18.0."""
import os
os.environ["HAYSTACK_TELEMETRY_ENABLED"] = "false"
from importlib.metadata import version
from pathlib import Path
import haystack
from haystack import Document
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore

print("Haystack:", version("haystack-ai"))
print("Source:", Path(haystack.__file__).resolve())
docs = [
    Document(id="d1", content="Python is used for data analysis and scientific computing.", meta={"category": "programming"}),
    Document(id="d2", content="Java is used for backend web services.", meta={"category": "programming"}),
    Document(id="d3", content="Python snakes live in warm habitats.", meta={"category": "wildlife"}),
]
store = InMemoryDocumentStore(bm25_algorithm="BM25L")
print("Written documents:", store.write_documents(docs))
retriever = InMemoryBM25Retriever(document_store=store)
first = retriever.run(query="scientific computing", top_k=1)["documents"]
print("Query scientific computing, top_k=1:", [(d.id, round(d.score, 4)) for d in first])
assert [d.id for d in first] == ["d1"]
filters = {"field": "meta.category", "operator": "==", "value": "wildlife"}
second = retriever.run(query="Python", filters=filters, top_k=3)["documents"]
print("Query Python, wildlife filter:", [(d.id, round(d.score, 4)) for d in second])
assert [d.id for d in second] == ["d3"]
print("Both functional checks passed.")
