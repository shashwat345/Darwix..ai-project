"""
Q1 - Knowledge-base client used by the voice agent.

Tries the Q2 retrieval microservice over HTTP first (this is the "real"
production path: agent process and KB process are independently
deployable/scalable). Falls back to importing q2_knowledge_base's retrieve()
in-process if the HTTP service isn't running (e.g. when driving the agent
directly from run_test_calls.py without starting serve.py) -- this keeps the
required test-call transcripts reproducible without needing two processes,
while the HTTP path is what the web calling interface actually uses end to end.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

KB_URL = os.environ.get("KB_SERVICE_URL", "http://localhost:8801/retrieve")
_Q2_DIR = Path(__file__).resolve().parent.parent / "q2_knowledge_base"


class KnowledgeBaseClient:
    def __init__(self):
        self._local_index = None

    def _local_retrieve(self, query, top_k, min_score):
        if self._local_index is None:
            sys.path.insert(0, str(_Q2_DIR / "pipeline"))
            from retrieve import load_index
            self._local_index = load_index()
        sys.path.insert(0, str(_Q2_DIR / "pipeline"))
        from retrieve import retrieve
        return retrieve(query, top_k=top_k, min_score=min_score, index=self._local_index)

    def retrieve(self, query: str, top_k: int = 3, min_score: float = 0.05):
        payload = json.dumps({"query": query, "top_k": top_k, "min_score": min_score}).encode()
        req = urllib.request.Request(KB_URL, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                data = json.loads(resp.read())
                return data["results"]
        except Exception:
            return self._local_retrieve(query, top_k, min_score)
