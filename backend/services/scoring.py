from pathlib import Path
from typing import Dict, List
import json
import numpy as np
from .embeddings import embed_texts
from .skills import extract_skills


def _cosine_similarity_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    # normalize
    a_norm = a / np.linalg.norm(a, axis=1, keepdims=True)
    b_norm = b / np.linalg.norm(b, axis=1, keepdims=True)
    return np.clip(np.dot(a_norm, b_norm.T), -1.0, 1.0)


def compute_match(resume_id: str, job_id: str, top_k_support: int = 5) -> Dict:
    resume_chunks_path = Path.cwd() / "data" / "chunks" / f"{resume_id}.json"
    job_chunks_path = Path.cwd() / "data" / "chunks" / f"{job_id}.json"
    if not resume_chunks_path.exists() or not job_chunks_path.exists():
        raise FileNotFoundError("Chunks for resume or job not found. Run chunking first.")

    resume_chunks = json.loads(resume_chunks_path.read_text(encoding="utf-8"))
    job_chunks = json.loads(job_chunks_path.read_text(encoding="utf-8"))

    resume_texts = [c.get("text", "") for c in resume_chunks]
    job_texts = [c.get("text", "") for c in job_chunks]

    # embed
    resume_vecs = embed_texts(resume_texts)
    job_vecs = embed_texts(job_texts)

    sims = _cosine_similarity_matrix(resume_vecs, job_vecs)
    # for each job chunk, take max similarity to any resume chunk
    max_per_job = sims.max(axis=0) if sims.size else np.array([])
    if max_per_job.size == 0:
        score = 0.0
    else:
        score = float(np.mean(max_per_job)) * 100.0

    # supporting snippets: pick top job chunks by their max similarity
    top_idxs = np.argsort(-max_per_job)[:top_k_support]
    supports = []
    for idx in top_idxs:
        supports.append({
            "job_chunk_index": int(idx),
            "job_text": job_texts[int(idx)],
            "similarity": float(max_per_job[int(idx)]),
        })

    # skill extraction and gap
    resume_full = "\n".join(resume_texts)
    job_full = "\n".join(job_texts)
    resume_skills = set(extract_skills(resume_full))
    job_skills = set(extract_skills(job_full))
    missing_skills = sorted(list(job_skills - resume_skills))

    return {
        "resume_id": resume_id,
        "job_id": job_id,
        "score_percent": round(score, 2),
        "supports": supports,
        "resume_skills": sorted(list(resume_skills)),
        "job_skills": sorted(list(job_skills)),
        "missing_skills": missing_skills,
    }
