from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retriever import retrieve_chunks
from services.generator import generate_answer
from services.scoring import compute_match

router = APIRouter()


class ChatRequest(BaseModel):
    resume_id: str
    job_id: str
    question: str


@router.post("/chat")
def chat(req: ChatRequest):
    # retrieve from job and resume collections
    try:
        job_hits = retrieve_chunks(req.job_id, req.question, top_k=5)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    try:
        resume_hits = retrieve_chunks(req.resume_id, req.question, top_k=5)
    except RuntimeError:
        resume_hits = []

    # merge and deduplicate by id
    combined = []
    seen = set()
    for h in job_hits + resume_hits:
        key = (h.get("id"), h.get("document"))
        if key not in seen:
            seen.add(key)
            combined.append(h)

    try:
        match_data = compute_match(req.resume_id, req.job_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Match computation failed: {e}")

    generated = generate_answer(req.question, combined, match_data)
    return {
        "resume_id": req.resume_id,
        "job_id": req.job_id,
        "question": req.question,
        "answer": generated.get("answer", ""),
        "sources": generated.get("sources", []),
        "missing_skills": match_data.get("missing_skills", []),
    }
