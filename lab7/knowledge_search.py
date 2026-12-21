"""Small help-desk knowledge search using the Haystack BM25 retriever."""
from haystack import Document
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore


def search_knowledge(documents: list[Document], query: str, top_k: int = 1) -> list[Document]:
    """Index the supplied articles and return ranked results for the query."""
    store = InMemoryDocumentStore(bm25_algorithm="BM25L")
    try:
        store.write_documents(documents)
        retriever = InMemoryBM25Retriever(document_store=store)
        return retriever.run(query=query, top_k=top_k, filters={"field": "meta.status", "operator": "==", "value": "active"})["documents"]
    finally:
        store.shutdown()
