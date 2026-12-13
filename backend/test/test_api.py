from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
from vectorstore import _collection

TEST_PDF = Path(__file__).parent / "test_document.pdf"

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def empty_db_and_fake_llm(monkeypatch):
    """Start every test with an empty database and without calling a real LLM."""
    existing = _collection.get()["ids"]
    if existing:
        _collection.delete(ids=existing)
    monkeypatch.setattr(main, "answer_question", lambda q, chunks: f"answer to: {q}")


def upload_test_pdf():
    with open(TEST_PDF, "rb") as f:
        return client.post("/upload", files={"file": ("test_document.pdf", f, "application/pdf")})


def test_upload_returns_filename_and_chunks():
    response = upload_test_pdf()
    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "test_document.pdf"
    assert body["chunks"] == 1
    assert "Nordwind" in body["preview"]


def test_uploading_the_same_file_twice_replaces_it():
    upload_test_pdf()
    second = upload_test_pdf().json()
    assert second["total_in_db"] == second["chunks"]


def test_upload_rejects_non_pdf():
    response = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert response.status_code == 400


def test_upload_rejects_broken_pdf():
    response = client.post("/upload", files={"file": ("broken.pdf", b"not a pdf", "application/pdf")})
    assert response.status_code == 400


def test_ask_before_upload_gives_clear_error():
    response = client.post("/ask", params={"question": "Who is the CEO?"})
    assert response.status_code == 404


def test_ask_returns_answer_and_sources():
    upload_test_pdf()
    response = client.post("/ask", params={"question": "Wer ist Katharina Voss?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "answer to: Wer ist Katharina Voss?"
    assert len(body["sources"]) >= 1
