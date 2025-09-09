# backend/app/services/embeddings.py
from typing import List
from app.config import OPENAI_API_KEY
try:
    from openai import OpenAI
except Exception:
    OpenAI = None

EMBED_MODEL = "text-embedding-3-small"

def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Return list of embeddings, one per input text.
    If OPENAI_API_KEY is not provided, return dummy low-dim vectors (dev fallback).
    """
    if not OPENAI_API_KEY or OpenAI is None:
        # fallback vector -- small deterministic vector per text (for dev)
        return [[float((sum(ord(c) for c in t) % 100)/100.0) for _ in range(1536)] for t in texts]

    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [item.embedding for item in resp.data]
