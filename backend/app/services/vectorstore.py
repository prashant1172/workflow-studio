# backend/app/services/vectorstore.py
import os
from typing import List
from app.config import CHROMA_DIR
import chromadb
from chromadb.config import Settings
from app.services.embeddings import embed_texts

# Ensure directory exists
os.makedirs(CHROMA_DIR, exist_ok=True)

_client = chromadb.Client(Settings(persist_directory=CHROMA_DIR))
_collection = _client.get_or_create_collection(name="docs")

def add_texts_and_embed(texts: List[str], metadatas: List[dict]) -> List[str]:
    """
    Adds texts to chroma and returns list of assigned IDs.
    """
    embeddings = embed_texts(texts)
    base_count = _collection.count() or 0
    ids = [f"doc_{base_count + i + 1}" for i in range(len(texts))]
    _collection.add(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    return ids

def query_similar(query: str, k: int = 4) -> List[dict]:
    """
    Query chroma by embedding of query. Returns list of docs with metadata.
    """
    q_emb = embed_texts([query])[0]
    res = _collection.query(query_embeddings=[q_emb], n_results=k, include=["documents","metadatas"])
    docs = []
    docs_list = res.get("documents", [[]])[0]
    metas_list = res.get("metadatas", [[]])[0]
    for doc, meta in zip(docs_list, metas_list):
        docs.append({"text": doc, "meta": meta})
    return docs
