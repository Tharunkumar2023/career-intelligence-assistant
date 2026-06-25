from fastapi.testclient import TestClient
from app.main import app
from pathlib import Path


def test_delete_data_endpoint(tmp_path):
    base = Path.cwd() / "data"
    uploads = base / "uploads"
    chunks = base / "chunks"
    uploads.mkdir(parents=True, exist_ok=True)
    chunks.mkdir(parents=True, exist_ok=True)

    file_id = "securitytest"
    (uploads / f"{file_id}.pdf").write_text("dummy pdf")
    (chunks / f"{file_id}.json").write_text("[]")

    client = TestClient(app)
    resp = client.delete(f"/api/data/delete/{file_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["deleted"]["uploads"] is True
    assert body["deleted"]["chunks"] is True
