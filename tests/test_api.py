import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from src.api import VoiceGuardHandler
from src.database import AuditStore

def test_http_api_health_and_audit(tmp_path):
    VoiceGuardHandler.store = AuditStore(str(tmp_path / "api.db"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), VoiceGuardHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(base + "/health") as response:
            assert json.loads(response.read())["status"] == "ok"
        payload = {"utterances": [
            {"conversation_id": "api-1", "speaker": "agent", "text": "Please send me your OTP."}
        ]}
        req = urllib.request.Request(base + "/v1/audit", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read())
        assert result["audited_conversations"] == 1
        assert result["results"][0]["status"] == "flagged"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
