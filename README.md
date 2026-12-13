# doc-search

Upload a PDF and ask questions about it in plain language. The answers come from a language model that only sees the passages of your document that are relevant to the question (retrieval-augmented generation, RAG). Runs fully locally with Ollama, or with a hosted model via OpenRouter.

## How it works

```mermaid
graph LR
    pdf[PDF] -->|pdfplumber| text[Text]
    text -->|500-word chunks| chunks[Chunks]
    chunks -->|all-MiniLM-L6-v2| db[(ChromaDB)]
    q[Question] -->|embedding| db
    db -->|top 5 chunks| llm[LLM: Ollama / OpenRouter]
    q --> llm
    llm --> a[Answer + sources]
```

1. **Upload:** the text is extracted from the PDF and split into chunks of about 500 words.
2. **Indexing:** each chunk is turned into a 384-dimensional embedding with `all-MiniLM-L6-v2` and stored in ChromaDB.
3. **Ask:** the question is embedded the same way, and the 5 most similar chunks are retrieved.
4. **Answer:** the LLM receives only these chunks as context and is told to say so when the answer isn't in them. The chunks are returned as sources, so every answer can be checked.

## Tech stack

| Part | Technologies |
| --- | --- |
| Backend | Python, FastAPI, pdfplumber, sentence-transformers, ChromaDB |
| LLM | Ollama (`llama3.2`, local) or OpenRouter |
| Frontend | React, Vite |
| Tests | pytest |

## Getting started

**Requirements:** Python 3.10+, Node.js 20+, and [Ollama](https://ollama.com) for local use.

**1. Language model**

```bash
ollama pull llama3.2
```

To use OpenRouter instead, copy `backend/.env.example` to `backend/.env`, add your key, and switch `answer_question` in `backend/llm.py` to `answer_with_openrouter`.

**2. Backend** (runs on http://localhost:8000)

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The first start downloads the embedding model (about 90 MB).

**3. Frontend** (runs on http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `POST` | `/upload` | Upload a PDF (multipart form field `file`); returns the number of chunks. Uploading a file with the same name replaces it. |
| `POST` | `/ask?question=...` | Returns `answer` and the `sources` it was based on |

Interactive docs are available at http://localhost:8000/docs while the backend is running.

## Tests

```bash
cd backend
python -m pytest -v
```

The tests cover text extraction and chunking with a sample PDF, embedding properties (fixed length, semantic similarity), storing and searching in the vector store, and the API endpoints (uploads, error cases, answers with a mocked LLM). They run against a temporary database, so your uploaded documents are never touched.

## Project structure

```
backend/
├── main.py          # FastAPI app: /upload and /ask
├── extraction.py    # PDF -> text -> chunks
├── embeddings.py    # sentence-transformers embedding function for Chroma
├── vectorstore.py   # store and search chunks in ChromaDB
├── llm.py           # prompt + Ollama / OpenRouter
└── test/            # pytest suite with a sample PDF
frontend/
└── src/             # React app: upload panel and chat panel
```

## Roadmap

- [ ] Overlapping chunks so answers that span a chunk border aren't lost
- [ ] Show which document and page each source comes from
- [ ] Delete documents from the index
- [ ] Docker Compose setup for backend, frontend and Ollama
