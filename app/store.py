"""In-memory transcript store with keyword search."""
import re
from typing import Dict, List


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


class TranscriptStore:
    def __init__(self) -> None:
        self._data: Dict[str, str] = {}

    def add(self, video_id: str, text: str) -> None:
        self._data[video_id] = text

    def get(self, video_id: str):
        return self._data.get(video_id)

    def count(self) -> int:
        return len(self._data)

    def search(self, query: str, limit: int = 5) -> List[dict]:
        terms = tokenize(query)
        if not terms:
            return []
        results = []
        for video_id, text in self._data.items():
            tokens = tokenize(text)
            score = sum(tokens.count(t) for t in terms)
            if score > 0:
                results.append(
                    {"video_id": video_id, "score": score, "snippet": text[:120]}
                )
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:limit]
