"""Small standard-library HTTP ingestion API for continuous transcript auditing.

Demo only: no authentication/TLS/rate limiting. Put behind a secured gateway before use
with real customer data. Requests are processed synchronously in this MVP.
"""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse
from .models import Utterance
from .audit import audit_conversations
from .database import AuditStore

MAX_BODY_BYTES = 1_000_000

class VoiceGuardHandler(BaseHTTPRequestHandler):
    store: AuditStore

    def _send(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self._send(200, {"status": "ok", "service": "voiceguard"})
        if path == "/v1/audits":
            return self._send(200, {"audits": self.store.all()})
        return self._send(404, {"error": "not_found"})

    def do_POST(self):
        if urlparse(self.path).path != "/v1/audit":
            return self._send(404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_BYTES:
                return self._send(413, {"error": "body_size_invalid", "max_bytes": MAX_BODY_BYTES})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            rows = payload.get("utterances") if isinstance(payload, dict) else None
            if not isinstance(rows, list) or not rows:
                return self._send(400, {"error": "utterances_must_be_nonempty_array"})
            turns = []
            for i, row in enumerate(rows, start=1):
                if not isinstance(row, dict):
                    return self._send(400, {"error": f"utterance_{i}_must_be_object"})
                if not all(k in row for k in ("conversation_id", "speaker", "text")):
                    return self._send(400, {"error": f"utterance_{i}_missing_required_fields"})
                cid, speaker, text = (str(row[k]).strip() for k in ("conversation_id", "speaker", "text"))
                if not cid or not speaker or not text:
                    return self._send(400, {"error": f"utterance_{i}_has_empty_required_field"})
                turns.append(Utterance(cid, speaker.lower(), text, str(row.get("timestamp", ""))))
            results = audit_conversations(turns)
            inserted = sum(self.store.save(result) for result in results)
            return self._send(200, {
                "audited_conversations": len(results),
                "new_records_saved": inserted,
                "results": [r.to_dict() for r in results],
            })
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return self._send(400, {"error": "invalid_json_or_payload"})
        except Exception:
            return self._send(500, {"error": "internal_error"})

    def log_message(self, format, *args):
        # Avoid logging transcript text or sensitive request content.
        return

def serve(host: str = "127.0.0.1", port: int = 8080, db_path: str = "voiceguard_api.db"):
    VoiceGuardHandler.store = AuditStore(db_path)
    server = ThreadingHTTPServer((host, port), VoiceGuardHandler)
    print(f"VoiceGuard API listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--db", default="voiceguard_api.db")
    args = parser.parse_args()
    serve(args.host, args.port, args.db)
