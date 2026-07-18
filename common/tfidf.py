"""
Minimal, dependency-free TF-IDF + cosine similarity engine.

Production note: this stands in for a real embedding/vector-DB stack
(e.g. OpenAI/Cohere embeddings + FAISS/Pinecone/pgvector). TF-IDF is used
here because it requires no external API keys or model downloads, runs
instantly, and is fully explainable for an assessment/demo -- but it is
purely lexical (no semantic similarity for paraphrases/synonyms). The
retrieval interface (`TfidfIndex.query`) is the seam where a real
embedding index would be swapped in without changing callers.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str):
    return TOKEN_RE.findall(text.lower())


class TfidfIndex:
    def __init__(self):
        self.vocab = {}          # token -> index
        self.idf = None          # np.array
        self.doc_vectors = None  # np.array [n_docs, vocab_size]
        self.chunks = []         # list of chunk dicts (metadata + text), aligned with doc_vectors rows

    def build(self, chunks):
        """chunks: list of dicts with at least a 'text' key."""
        self.chunks = chunks
        tokenized = [tokenize(c["text"]) for c in chunks]

        df = Counter()
        for toks in tokenized:
            for t in set(toks):
                df[t] += 1

        vocab = {t: i for i, t in enumerate(sorted(df.keys()))}
        self.vocab = vocab
        n_docs = len(chunks)
        n_vocab = len(vocab)

        idf = np.zeros(n_vocab)
        for t, i in vocab.items():
            idf[i] = math.log((1 + n_docs) / (1 + df[t])) + 1.0
        self.idf = idf

        doc_vectors = np.zeros((n_docs, n_vocab), dtype=np.float32)
        for row, toks in enumerate(tokenized):
            tf = Counter(toks)
            length = max(len(toks), 1)
            for t, cnt in tf.items():
                if t in vocab:
                    doc_vectors[row, vocab[t]] = (cnt / length) * idf[vocab[t]]
            norm = np.linalg.norm(doc_vectors[row])
            if norm > 0:
                doc_vectors[row] /= norm
        self.doc_vectors = doc_vectors
        return self

    def _vectorize_query(self, query: str):
        toks = tokenize(query)
        vec = np.zeros(len(self.vocab), dtype=np.float32)
        tf = Counter(toks)
        length = max(len(toks), 1)
        for t, cnt in tf.items():
            if t in self.vocab:
                vec[self.vocab[t]] = (cnt / length) * self.idf[self.vocab[t]]
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec

    def query(self, query: str, top_k: int = 3, min_score: float = 0.05):
        qvec = self._vectorize_query(query)
        if self.doc_vectors is None or len(self.chunks) == 0:
            return []
        scores = self.doc_vectors @ qvec
        ranked_idx = np.argsort(-scores)[:top_k]
        results = []
        for idx in ranked_idx:
            score = float(scores[idx])
            if score < min_score:
                continue
            chunk = dict(self.chunks[idx])
            chunk["score"] = round(score, 4)
            results.append(chunk)
        return results

    def save(self, path):
        path = Path(path)
        payload = {
            "vocab": self.vocab,
            "idf": self.idf.tolist(),
            "doc_vectors": self.doc_vectors.tolist(),
            "chunks": self.chunks,
        }
        path.write_text(json.dumps(payload))

    @classmethod
    def load(cls, path):
        payload = json.loads(Path(path).read_text())
        obj = cls()
        obj.vocab = payload["vocab"]
        obj.idf = np.array(payload["idf"])
        obj.doc_vectors = np.array(payload["doc_vectors"], dtype=np.float32)
        obj.chunks = payload["chunks"]
        return obj
