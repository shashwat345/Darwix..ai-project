"""
Q2 - Minimal retrieval microservice (stdlib only, no external deps/keys).
Exposes: POST /retrieve  {"query": str, "top_k": int}  -> JSON list of chunks.
Used by the Q1 voice agent as its knowledge-base connection.

Run: python3 serve.py [port]   (default port 8801)
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "pipeline"))
from retrieve import load_index, retrieve

INDEX = load_index()


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/health"):
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "chunks_loaded": len(INDEX.chunks)}).encode())
        else:
            self.send_response(404)
            self._cors()
            self.end_headers()

    def do_POST(self):
        if self.path != "/retrieve":
            self.send_response(404)
            self._cors()
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        query = body.get("query", "")
        top_k = int(body.get("top_k", 3))
        min_score = float(body.get("min_score", 0.05))
        results = retrieve(query, top_k=top_k, min_score=min_score, index=INDEX)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"query": query, "results": results}).encode())

    def log_message(self, fmt, *args):
        pass  # keep stdout clean; comment out to debug


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8801
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"KB retrieval service on http://localhost:{port}  (POST /retrieve, GET /health)")
    print(f"Loaded {len(INDEX.chunks)} chunks from kb/index.json")
    server.serve_forever()


if __name__ == "__main__":
    main()
