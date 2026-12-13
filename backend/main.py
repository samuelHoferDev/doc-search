from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from extraction import chunk_text, extract_text
from llm import answer_question
from vectorstore import count, search, store_chunks

app = FastAPI(title="doc-search")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # local development; restrict this before deploying
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"API": "Running!", "chunks_in_db": count()}


@app.post("/upload")
async def upload(file: UploadFile):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    try:
        text = extract_text(file)
    except Exception:
        raise HTTPException(status_code=400, detail="The file could not be read as a PDF.")

    chunks = chunk_text(text, chunk_size=500)
    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="No text found in this PDF. Scanned documents are not supported.",
        )

    store_chunks(chunks, filename=file.filename)
    return {
        "filename": file.filename,
        "chunks": len(chunks),
        "preview": chunks[0][:200],
        "total_in_db": count(),
    }


@app.post("/ask")
async def ask(question: str):
    if not question.strip():
        raise HTTPException(status_code=400, detail="The question is empty.")

    chunks = search(question, n_results=5)
    if not chunks:
        raise HTTPException(status_code=404, detail="Upload a document first.")

    try:
        answer = answer_question(question, chunks)
    except Exception as err:
        raise HTTPException(status_code=502, detail=f"The language model is not reachable: {err}")

    return {"answer": answer, "sources": chunks}
