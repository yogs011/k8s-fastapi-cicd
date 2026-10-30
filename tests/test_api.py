from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_add_and_get_transcript():
    r = client.post("/transcripts", json={"video_id": "v1", "text": "kubernetes pods and services"})
    assert r.status_code == 201
    r = client.get("/transcripts/v1")
    assert r.status_code == 200
    assert "kubernetes" in r.json()["text"]


def test_get_missing_transcript_returns_404():
    assert client.get("/transcripts/does-not-exist").status_code == 404


def test_search_ranks_by_score():
    client.post("/transcripts", json={"video_id": "a", "text": "docker docker docker basics"})
    client.post("/transcripts", json={"video_id": "b", "text": "docker intro"})
    r = client.get("/search", params={"q": "docker"})
    assert r.status_code == 200
    results = r.json()["results"]
    assert results[0]["video_id"] == "a"
    assert results[0]["score"] > results[1]["score"]


def test_search_requires_query():
    assert client.get("/search").status_code == 422


def test_validation_error_on_empty_text():
    r = client.post("/transcripts", json={"video_id": "x", "text": ""})
    assert r.status_code == 422
