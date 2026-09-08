"""
RAG pipeline: loads files from knowledge/, chunks them, retrieves relevant
context for a given user query.
"""

import os

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "knowledge")


def load_documents():
    docs = []
    if not os.path.exists(KNOWLEDGE_DIR):
        return docs
    for filename in os.listdir(KNOWLEDGE_DIR):
        filepath = os.path.join(KNOWLEDGE_DIR, filename)
        if filename.endswith(".txt"):
            with open(filepath, "r", encoding="utf-8") as f:
                docs.append({"source": filename, "content": f.read()})
        # TODO: add PDF / PPTX / DOCX extraction here (reuse your existing extractors)
    return docs


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def retrieve_context(query: str, top_k: int = 3) -> str:
    """
    Very simple keyword-based retrieval placeholder.
    Replace with embeddings + cosine similarity for better accuracy.
    """
    docs = load_documents()
    scored = []

    query_words = set(query.lower().split())

    for doc in docs:
        for chunk in chunk_text(doc["content"]):
            chunk_words = set(chunk.lower().split())
            score = len(query_words & chunk_words)
            if score > 0:
                scored.append((score, chunk, doc["source"]))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored[:top_k]

    if not top_chunks:
        return ""

    return "\n\n".join(f"[{src}] {chunk}" for _, chunk, src in top_chunks)
