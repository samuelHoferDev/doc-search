import pytest
from vectorstore import store_chunks, count, search, _collection


@pytest.fixture(autouse=True)
def cleanup():
    """Runs automatically before and after every test in this file."""
    _clear_collection()
    yield
    _clear_collection()


def _clear_collection():
    existing = _collection.get()["ids"]
    if existing:
        _collection.delete(ids=existing)


def test_store_chunks_increases_count():
    assert count() == 0
    store_chunks(["First Chunk.", "Second Chunk."], filename="test.pdf")
    assert count() == 2


def test_search_finds_relevant_chunk():
    store_chunks(
        [
            "The company was founded in Bremen in 1994.",
            "There are 28 days holiday per calendar year.",
            "The service desk can be reached on extension 4200.",
        ],
        filename="test.pdf",
    )
    results = search("How many days holiday do I have?", n_results=1)
    assert "28" in results[0]