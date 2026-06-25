from fastapi import APIRouter, HTTPException
from pathlib import Path
from loguru import logger
import os
import shutil

try:
    import chromadb
except Exception:
    chromadb = None

router = APIRouter()


@router.delete("/data/delete/{file_id}")
def delete_data(file_id: str):
    """Delete uploaded PDF/TXT, chunk file, and chroma collection for a given file_id."""
    deleted = {"uploads": False, "chunks": False, "chroma_collection": False}
    uploads_dir = Path.cwd() / "data" / "uploads"
    chunks_path = Path.cwd() / "data" / "chunks" / f"{file_id}.json"

    for ext in ['.pdf', '.txt']:
        uploads_path = uploads_dir / f"{file_id}{ext}"
        if uploads_path.exists():
            try:
                uploads_path.unlink()
                deleted["uploads"] = True
                break
            except Exception as e:
                logger.warning(f"Failed to delete upload file: {e}")

    if chunks_path.exists():
        try:
            chunks_path.unlink()
            deleted["chunks"] = True
        except Exception as e:
            logger.warning(f"Failed to delete chunk file: {e}")

    if chromadb is not None:
        try:
            from services.chroma_client import get_chroma_client

            persist_dir = str(Path.cwd() / "data" / "chroma")
            client = get_chroma_client(persist_dir)
            collection_name = f"chunks_{file_id}"
            try:
                client.delete_collection(name=collection_name)
                deleted["chroma_collection"] = True
            except Exception:
                # best-effort: ignore if collection missing
                logger.debug(f"Chroma collection {collection_name} not deleted (may not exist)")
        except Exception as e:
            logger.warning(f"Chroma client error during deletion: {e}")

    if not any(deleted.values()):
        raise HTTPException(status_code=404, detail="No data found for file_id")

    return {"file_id": file_id, "deleted": deleted}


@router.delete("/data/reset")
def reset_data():
    """Delete all uploaded files, chunks, and chroma persistence for a fresh workspace."""
    uploads_dir = Path.cwd() / "data" / "uploads"
    chunks_dir = Path.cwd() / "data" / "chunks"
    chroma_dir = Path.cwd() / "data" / "chroma"
    deleted = {"uploads": 0, "chunks": 0, "chroma": False}

    if uploads_dir.exists():
        for path in uploads_dir.glob('*'):
            try:
                path.unlink()
                deleted["uploads"] += 1
            except Exception as e:
                logger.warning(f"Failed to delete upload file {path}: {e}")

    if chunks_dir.exists():
        for path in chunks_dir.glob('*.json'):
            try:
                path.unlink()
                deleted["chunks"] += 1
            except Exception as e:
                logger.warning(f"Failed to delete chunk file {path}: {e}")

    if chroma_dir.exists():
        try:
            shutil.rmtree(chroma_dir)
            deleted["chroma"] = True
        except Exception as e:
            logger.warning(f"Failed to delete chroma directory {chroma_dir}: {e}")

    return {"deleted": deleted}
    if chromadb is not None:
        try:
            from services.chroma_client import get_chroma_client

            persist_dir = str(Path.cwd() / "data" / "chroma")
            client = get_chroma_client(persist_dir)
            collection_name = f"chunks_{file_id}"
            try:
                client.delete_collection(name=collection_name)
                deleted["chroma_collection"] = True
            except Exception:
                # best-effort: ignore if collection missing
                logger.debug(f"Chroma collection {collection_name} not deleted (may not exist)")
        except Exception as e:
            logger.warning(f"Chroma client error during deletion: {e}")

    if not any(deleted.values()):
        raise HTTPException(status_code=404, detail="No data found for file_id")

    return {"file_id": file_id, "deleted": deleted}
