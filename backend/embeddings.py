from typing import Any, Dict

from chromadb import Documents, EmbeddingFunction, Embeddings
from chromadb.utils.embedding_functions import register_embedding_function
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

# Loading the model takes a few seconds, so each model is loaded only once
# and shared between embed() and the Chroma embedding function.
_models: Dict[str, SentenceTransformer] = {}


def _get_model(model_name: str = MODEL_NAME) -> SentenceTransformer:
    if model_name not in _models:
        _models[model_name] = SentenceTransformer(model_name)
    return _models[model_name]


def embed(text: str) -> list[float]:
    """Return the embedding of a single text as a list of floats."""
    return [float(x) for x in _get_model().encode(text)]


@register_embedding_function
class SentenceTransformerEmbeddingFunction(EmbeddingFunction):
    """Lets ChromaDB compute embeddings with sentence-transformers."""

    def __init__(self, model_name: str = MODEL_NAME):
        self._model_name = model_name
        self._model = _get_model(model_name)

    def __call__(self, input: Documents) -> Embeddings:
        return self._model.encode(input).tolist()

    @staticmethod
    def name() -> str:
        return "sentence-transformers-local"

    def get_config(self) -> Dict[str, Any]:
        return {"model_name": self._model_name}

    @staticmethod
    def build_from_config(config: Dict[str, Any]) -> "EmbeddingFunction":
        return SentenceTransformerEmbeddingFunction(config["model_name"])
