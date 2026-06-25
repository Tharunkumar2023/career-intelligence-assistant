from fastapi import APIRouter, HTTPException
from pathlib import Path
from services.pdf_parser import extract_text_from_file
from services.chunker import chunk_text
from loguru import logger
import json

router = APIRouter()


@router.post("/process/resume/{file_id}/chunks")
def process_resume_chunks(file_id: str):
    uploads_dir = Path.cwd() / "data" / "uploads"
    
    # Try to find the file with any extension (.pdf or .txt)
    file_path = None
    for ext in ['.pdf', '.txt']:
        candidate = uploads_dir / f"{file_id}{ext}"
        if candidate.exists():
            file_path = candidate
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    try:
        text = extract_text_from_file(str(file_path))
    except Exception as e:
        logger.error(f"Failed to extract text from {file_path}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
    
    chunks = chunk_text(text)
    chunks_dir = Path.cwd() / "data" / "chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    out_path = chunks_dir / f"{file_id}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Processed {len(chunks)} chunks for file {file_id}")
    return {"file_id": file_id, "chunks": len(chunks), "sample": chunks[0] if chunks else None}
