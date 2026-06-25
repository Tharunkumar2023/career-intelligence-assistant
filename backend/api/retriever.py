from fastapi import APIRouter, HTTPException
from services.retriever import retrieve_chunks

router = APIRouter()


@router.get("/retrieve/{file_id}")
def retrieve(file_id: str, q: str, k: int = 5):
    try:
        results = retrieve_chunks(file_id, q, top_k=k)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"file_id": file_id, "query": q, "results": results}
