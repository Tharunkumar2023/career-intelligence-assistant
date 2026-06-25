from fastapi import APIRouter, HTTPException
from services.scoring import compute_match
from services.recommendations import recommend_learning_order

router = APIRouter()


@router.get("/analysis/gap")
def gap(resume_id: str, job_id: str):
    try:
        match = compute_match(resume_id, job_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    missing = match.get("missing_skills", [])
    recs = recommend_learning_order(missing)
    return {"resume_id": resume_id, "job_id": job_id, "missing_skills": missing, "recommendations": recs}
