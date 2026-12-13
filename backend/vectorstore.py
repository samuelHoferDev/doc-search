import os
from pathlib import Path

import chromadb

from embeddings import SentenceTransformerEmbeddingFunction

# Store the database next to this file, so it doesn't depend on the folder
# uvicorn is started from. CHROMA_PATH overrides it (used by the tests).
_DB_PATH = os.environ.get("CHROMA_PATH", str(Path(__file__).parent / "chroma_db"))

_client = chromadb.PersistentClient(path=_DB_PATH)

_collection = _client.get_or_create_collection(
    name="documents",
    embedding_function=SentenceTransformerEmbeddingFunction(),
)


def generate_ids(num_of_chunks: int, filename: str) -> list[str]:
    """One stable ID per chunk, e.g. report.pdf_1, report.pdf_2, ..."""
    return [f"{filename}_{i}" for i in range(1, num_of_chunks + 1)]


def store_chunks(chunks: list[str], filename: str) -> None:
    """Calculates embeddings for all chunks and stores them in Chroma.

    Uploading a file with the same name again replaces its old chunks.
    """
    delete_document(filename)
    _collection.add(
        documents=chunks,
        ids=generate_ids(len(chunks), filename),
        metadatas=[{"filename": filename} for _ in chunks],
    )


def delete_document(filename: str) -> None:
    """Removes all chunks of one document."""
    _collection.delete(where={"filename": filename})


def search(query: str, n_results: int = 5) -> list[str]:
    """Finds the chunks most similar to a question."""
    if count() == 0:
        return []
    results = _collection.query(
        query_texts=[query],
        n_results=min(n_results, count()),
    )
    return results["documents"][0]


def count() -> int:
    return _collection.count()
