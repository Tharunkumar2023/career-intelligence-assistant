from pathlib import Path
from typing import List, Dict
from loguru import logger

try:
    import chromadb
except Exception:
    chromadb = None


def retrieve_chunks(file_id: str, query: str, top_k: int = 5) -> List[Dict]:
    if chromadb is None:
        raise RuntimeError("chromadb not installed")
    from services.chroma_client import get_chroma_client

    persist_dir = str(Path.cwd() / "data" / "chroma")
    client = get_chroma_client(persist_dir)
    collection_name = f"chunks_{file_id}"
    try:
        collection = client.get_collection(name=collection_name)
    except Exception:
        logger.warning(f"Collection {collection_name} not found; returning no retrieval results")
        return []

    result = collection.query(query_texts=[query], n_results=top_k)
    ids = result.get("ids", [[]])[0]
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    out = []
    for i in range(len(ids)):
        out.append({
            "id": ids[i],
            "document": documents[i],
            "metadata": metadatas[i],
            "distance": distances[i],
        })
    return out
