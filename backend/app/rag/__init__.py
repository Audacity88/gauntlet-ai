"""RAG helpers for AI avatar features.

Imports are lazy so that `import app.rag.llm` (and FastAPI startup) does not
hard-require numpy/sqlalchemy at process boot. Missing optional deps surface
when RAG endpoints are actually used.
"""

from typing import Any

__all__ = [
    "MessageChunker",
    "TextChunk",
    "EmbeddingGenerator",
    "RAGStorage",
    "RAGQueryProcessor",
    "ContextAssembler",
    "LLMProcessor",
]


def __getattr__(name: str) -> Any:
    if name in ("MessageChunker", "TextChunk"):
        from .chunker import MessageChunker, TextChunk

        return MessageChunker if name == "MessageChunker" else TextChunk
    if name == "EmbeddingGenerator":
        from .embeddings import EmbeddingGenerator

        return EmbeddingGenerator
    if name == "RAGStorage":
        from .storage import RAGStorage

        return RAGStorage
    if name == "RAGQueryProcessor":
        from .query import RAGQueryProcessor

        return RAGQueryProcessor
    if name == "ContextAssembler":
        from .context import ContextAssembler

        return ContextAssembler
    if name == "LLMProcessor":
        from .llm import LLMProcessor

        return LLMProcessor
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
