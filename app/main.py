import os

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.store import TranscriptStore

APP_VERSION = os.getenv("APP_VERSION", "dev")

app = FastAPI(title="Transcript Search Service", version=APP_VERSION)
store = TranscriptStore()


class TranscriptIn(BaseModel):
    video_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)


@app.get("/health")
def health():
    """Used by Kubernetes liveness and readiness probes."""
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"version": APP_VERSION, "transcripts": store.count()}


@app.post("/transcripts", status_code=201)
def add_transcript(item: TranscriptIn):
    store.add(item.video_id, item.text)
    return {"video_id": item.video_id, "stored": True}


@app.get("/transcripts/{video_id}")
def get_transcript(video_id: str):
    text = store.get(video_id)
    if text is None:
        raise HTTPException(status_code=404, detail="video_id not found")
    return {"video_id": video_id, "text": text}


@app.get("/search")
def search(q: str = Query(..., min_length=1), limit: int = Query(5, ge=1, le=20)):
    return {"query": q, "results": store.search(q, limit)}
