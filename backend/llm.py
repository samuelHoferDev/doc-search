import os

import requests
from dotenv import load_dotenv

load_dotenv()

# --- OpenRouter (hosted) ---
_OR_API_KEY = os.environ.get("OPENROUTER_API_KEY")
_OR_URL = "https://openrouter.ai/api/v1/chat/completions"
_OR_MODEL = "liquid/lfm-2.5-2.6b:free"

# --- Ollama (local) ---
_OLLAMA_URL = "http://localhost:11434/api/generate"
_OLLAMA_MODEL = "llama3.2"

_TIMEOUT = 120   # seconds; local models can be slow on the first request


def _build_prompt(question: str, context_chunks: list[str]) -> str:
    """Same prompt for both backends."""
    context = "\n\n".join(context_chunks)
    return f"""Beantworte die Frage nur basierend auf diesem Kontext. Wenn die Antwort nicht im Kontext steht, antworte mit: Steht nicht im Kontext.

Kontext:
{context}

Frage: {question}"""


def answer_with_openrouter(question: str, context_chunks: list[str]) -> str:
    if not _OR_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set (see backend/.env.example)")

    response = requests.post(
        url=_OR_URL,
        headers={
            "Authorization": f"Bearer {_OR_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": _OR_MODEL,
            "messages": [{"role": "user", "content": _build_prompt(question, context_chunks)}],
        },
        timeout=_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def answer_with_ollama(question: str, context_chunks: list[str]) -> str:
    response = requests.post(
        url=_OLLAMA_URL,
        json={
            "model": _OLLAMA_MODEL,
            "prompt": _build_prompt(question, context_chunks),
            "stream": False,
        },
        timeout=_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["response"]


# The backend used by main.py is chosen here:
answer_question = answer_with_ollama   # or: answer_with_openrouter
