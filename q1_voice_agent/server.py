"""
Q1 - Backend for the web calling interface (web/index.html).
Stdlib HTTP server (no external deps). Holds one VoiceAgent instance per
session_id in memory. The web page speaks to this over POST /turn and
POST /start using the browser's own mic (SpeechRecognition) and speaker
(speechSynthesis) -- this server never touches audio, only text turns,
which is exactly the contract a real telephony platform (Twilio/Vapi/Retell)
would also expect from an "agent brain" webhook.

Run: python3 server.py [port]   (default 8802)
Then open web/index.html in Chrome (mic permission required).
"""
import json
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import VoiceAgent

SESSIONS = {}


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

    def _json(self, payload, code=200):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path == "/":
            html_path = Path(__file__).resolve().parent / "web" / "index.html"
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(html_path.read_bytes())
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")

        if self.path == "/start":
            session_id = str(uuid.uuid4())
            agent = VoiceAgent(call_id=session_id)
            SESSIONS[session_id] = agent
            line = agent.opening_line()
            self._json({"session_id": session_id, "agent_text": line, "ended": False})
            return

        if self.path == "/turn":
            session_id = body.get("session_id")
            user_text = body.get("text", "")
            agent = SESSIONS.get(session_id)
            if agent is None:
                self._json({"error": "unknown session_id"}, 400)
                return
            reply = agent.handle_turn(user_text)
            self._json({"agent_text": reply, "ended": agent.state == "ENDED",
                        "state": agent.state, "summary": agent.summary()})
            return

        self._json({"error": "not found"}, 404)

    def log_message(self, fmt, *args):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8802
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Voice agent web backend on http://localhost:{port}  (open this URL in Chrome)")
    server.serve_forever()


if __name__ == "__main__":
    main()
