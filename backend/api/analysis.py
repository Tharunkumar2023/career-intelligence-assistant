from fastapi import APIRouter, HTTPException
from services.scoring import compute_match

router = APIRouter()


@router.get("/analysis/match")
def match(resume_id: str, job_id: str):
    try:
        result = compute_match(resume_id, job_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return result
