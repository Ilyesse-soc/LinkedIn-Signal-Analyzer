from __future__ import annotations

from functools import lru_cache


@lru_cache
def get_embedder():
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer("all-MiniLM-L6-v2")
    except Exception:
        return None
