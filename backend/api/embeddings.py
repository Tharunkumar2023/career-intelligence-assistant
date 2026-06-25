from fastapi import APIRouter, HTTPException
from pathlib import Path
from services.embeddings import embed_texts
import json
from loguru import logger

router = APIRouter()

try:
    import chromadb
except Exception:
    chromadb = None


@router.post(
    "/embeddings/{file_id}/index",
    responses={
        200: {"description": "Embedding and persistence completed successfully."},
        404: {"description": "Chunks not found. Run chunking first."},
        500: {"description": "Internal server error while indexing embeddings."},
    },
)
def index_chunks(file_id: str):
    try:
        chunks_path = Path.cwd() / "data" / "chunks" / f"{file_id}.json"
        if not chunks_path.exists():
            raise HTTPException(status_code=404, detail="Chunks not found. Run chunking first.")

        with open(chunks_path, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        texts = [c.get("text", "") for c in chunks]
        logger.info(f"Embedding {len(texts)} chunks for file {file_id}")
        vectors = embed_texts(texts)

        if chromadb is None:
            logger.warning("chromadb not available; skipping vector persistence")
            return {"file_id": file_id, "indexed": len(texts), "note": "chromadb not installed"}

        from services.chroma_client import get_chroma_client

        persist_dir = str(Path.cwd() / "data" / "chroma")
        client = get_chroma_client(persist_dir)
        collection_name = f"chunks_{file_id}"
        try:
            collection = client.get_collection(name=collection_name)
        except Exception:
            collection = client.create_collection(name=collection_name)

        ids = [str(c.get("chunk_id")) for c in chunks]
        metadatas = [{"start": c.get("start"), "end": c.get("end")} for c in chunks]
        documents = [c.get("text") for c in chunks]

        embeddings = [vec.tolist() for vec in vectors]
        collection.add(ids=ids, metadatas=metadatas, documents=documents, embeddings=embeddings)
        logger.info(f"Indexed {len(ids)} vectors into collection {collection_name}")
        return {"file_id": file_id, "indexed": len(ids)}
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to index embeddings for file %s", file_id)
        raise HTTPException(status_code=500, detail=f"Embedding indexing failed: {exc}")
