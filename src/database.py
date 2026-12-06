from __future__ import annotations
import json, sqlite3
from pathlib import Path
from .models import AuditResult

SCHEMA = """
CREATE TABLE IF NOT EXISTS audits (
  conversation_id TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  utterance_count INTEGER NOT NULL,
  policy_version TEXT NOT NULL,
  findings_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

class AuditStore:
    def __init__(self, db_path: str = "voiceguard.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True) if str(Path(db_path).parent) not in ("", ".") else None
        with self._connect() as con:
            con.executescript(SCHEMA)

    def _connect(self):
        con = sqlite3.connect(self.db_path, timeout=10)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA foreign_keys=ON")
        return con

    def save(self, result: AuditResult) -> bool:
        """Idempotent insert: returns False if this conversation was already audited."""
        payload = json.dumps([f.__dict__ for f in result.findings], ensure_ascii=False)
        with self._connect() as con:
            cur = con.execute(
                "INSERT OR IGNORE INTO audits(conversation_id,status,utterance_count,policy_version,findings_json) VALUES(?,?,?,?,?)",
                (result.conversation_id, result.status, result.utterance_count, result.policy_version, payload))
            return cur.rowcount == 1

    def all(self) -> list[dict]:
        with self._connect() as con:
            rows = con.execute("SELECT conversation_id,status,utterance_count,policy_version,findings_json,created_at FROM audits ORDER BY created_at DESC").fetchall()
        return [{"conversation_id": r[0], "status": r[1], "utterance_count": r[2],
                 "policy_version": r[3], "findings": json.loads(r[4]), "created_at": r[5]} for r in rows]
