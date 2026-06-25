import numpy as np


def test_compute_match_monkeypatch(monkeypatch):
    # prepare fake chunk files
    import json
    from pathlib import Path

    base = Path.cwd() / "data" / "chunks"
    base.mkdir(parents=True, exist_ok=True)
    resume_id = "rtest"
    job_id = "jtest"
    resume_chunks = [{"chunk_id": 0, "start": 0, "end": 10, "text": "python developer"}]
    job_chunks = [{"chunk_id": 0, "start": 0, "end": 10, "text": "python"}, {"chunk_id":1, "start":10, "end":20, "text":"docker"}]
    (base / f"{resume_id}.json").write_text(json.dumps(resume_chunks))
    (base / f"{job_id}.json").write_text(json.dumps(job_chunks))

    # monkeypatch embed_texts to return deterministic vectors
    import importlib
    embeddings_mod = importlib.import_module("..services.embeddings", package="backend.tests")
    def fake_embed(texts):
        # 'python developer' and 'python' very similar; 'docker' different
        vecs = []
        for t in texts:
            if "python" in t:
                vecs.append(np.array([1.0, 0.0]))
            else:
                vecs.append(np.array([0.0, 1.0]))
        return np.vstack(vecs)

    monkeypatch.setattr(embeddings_mod, "embed_texts", fake_embed)

    scoring = importlib.import_module("..services.scoring", package="backend.tests")
    result = scoring.compute_match(resume_id, job_id)
    assert result["score_percent"] > 0
    assert "python" in result["job_skills"]
