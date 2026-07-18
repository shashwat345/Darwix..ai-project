"""
Q2 - Retrieval + ranking + citation, used directly by run_retrieval_tests.py
and by the Q1 voice agent (via q2_knowledge_base/serve.py).
"""
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR.parent.parent / "common"))
from tfidf import TfidfIndex

KB_DIR = THIS_DIR.parent / "kb"


def load_index():
    return TfidfIndex.load(KB_DIR / "index.json")


def retrieve(query: str, top_k: int = 3, min_score: float = 0.05, index=None):
    """
    Returns a list of results, each with:
      chunk_id, record_id, title, text, category, source, version, pii, score
    `source` doubles as the citation (filename + section).
    """
    index = index or load_index()
    return index.query(query, top_k=top_k, min_score=min_score)


if __name__ == "__main__":
    import json
    idx = load_index()
    q = sys.argv[1] if len(sys.argv) > 1 else "what is the waiting period for pre-existing diseases"
    results = retrieve(q, index=idx)
    print(json.dumps(results, indent=2))
