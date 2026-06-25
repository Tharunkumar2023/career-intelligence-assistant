from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
import os
import json
from pathlib import Path
from services.pdf_parser import extract_text_from_file
from services.chunker import chunk_text
from services.embeddings import embed_texts
from services.chroma_client import get_chroma_client
from loguru import logger

router = APIRouter()


@router.post("/upload/resume")
async def upload_resume(file: UploadFile = File(...)):
    try:
        # Validate file type
        if file.content_type not in ['application/pdf', 'text/plain', 'application/octet-stream']:
            raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")

        file_id = str(uuid.uuid4())
        base_dir = Path(os.getcwd()) / "data" / "uploads"
        base_dir.mkdir(parents=True, exist_ok=True)

        original_ext = Path(file.filename or "").suffix.lower()
        if original_ext not in ['.pdf', '.txt']:
            original_ext = '.pdf'

        path = base_dir / f"{file_id}{original_ext}"

        with open(path, "wb") as f:
            content = await file.read()
            f.write(content)

        try:
            text = extract_text_from_file(str(path))
        except Exception as e:
            logger.error(f"Failed to extract text from {file.filename}: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

        if not text or len(text.strip()) == 0:
            raise HTTPException(status_code=400, detail="No text could be extracted from the file")

        # Auto-chunk uploaded file so resume chunks exist for matching
        try:
            chunks = chunk_text(text)
            chunks_dir = Path(os.getcwd()) / "data" / "chunks"
            chunks_dir.mkdir(parents=True, exist_ok=True)
            chunks_path = chunks_dir / f"{file_id}.json"
            with open(chunks_path, "w", encoding="utf-8") as f:
                json.dump(chunks, f, ensure_ascii=False, indent=2)
            logger.info(f"Auto-chunked file {file_id} into {len(chunks)} chunks")

            # Auto-index resume embeddings so chat retrieval can use resume and job data.
            try:
                persist_dir = str(Path(os.getcwd()) / "data" / "chroma")
                client = get_chroma_client(persist_dir)
                collection_name = f"chunks_{file_id}"
                try:
                    collection = client.get_collection(name=collection_name)
                except Exception:
                    collection = client.create_collection(name=collection_name)

                texts = [c.get("text", "") for c in chunks]
                vectors = embed_texts(texts)
                ids = [str(c.get("chunk_id")) for c in chunks]
                metadatas = [{"start": c.get("start"), "end": c.get("end")} for c in chunks]
                documents = [c.get("text", "") for c in chunks]
                embeddings = [vec.tolist() for vec in vectors]

                collection.add(ids=ids, metadatas=metadatas, documents=documents, embeddings=embeddings)
                logger.info(f"Auto-indexed resume chunks into collection {collection_name}")
            except Exception as e:
                logger.warning(f"Failed to auto-index resume embeddings for {file_id}: {e}")

        except Exception as e:
            logger.error(f"Failed to chunk file {file_id}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to chunk file: {str(e)}")

        preview = text[:800]
        logger.info(f"Successfully uploaded and chunked file {file_id} ({original_ext})")
        return {"id": file_id, "text_preview": preview}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
