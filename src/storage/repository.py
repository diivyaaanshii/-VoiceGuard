import json
import sqlite3
from pathlib import Path
from threading import RLock

class AuditRepository:
    def __init__(self, db_path="data/voiceguard.db"):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=20)
        conn.row_factory = sqlite3.Row
        return conn

    def get(self, call_id):
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT payload FROM audits WHERE call_id=?", (call_id,)).fetchone()
            return json.loads(row["payload"]) if row else None

    def save_if_absent(self, audit):
        payload = json.dumps(audit, sort_keys=True)
        with self._lock, self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO audits(call_id, agent_id, outcome, payload) VALUES (?, ?, ?, ?)",
                (audit["call_id"], audit["agent_id"], audit["outcome"], payload)
            )
            inserted = cursor.rowcount == 1
            row = conn.execute("SELECT payload FROM audits WHERE call_id=?", (audit["call_id"],)).fetchone()
            return json.loads(row["payload"]), inserted

    def list_all(self, limit=500):
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT payload FROM audits ORDER BY created_at DESC LIMIT ?", (int(limit),)
            ).fetchall()
            return [json.loads(row["payload"]) for row in rows]
