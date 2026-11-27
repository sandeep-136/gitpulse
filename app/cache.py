"""SQLite-backed TTL cache for GitHub API responses."""
import json
import sqlite3
import time
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / "cache.db"


class TTLCache:
    def __init__(self, db_path=DEFAULT_DB, ttl_seconds=1800):
        self.db_path = str(db_path)
        self.ttl_seconds = ttl_seconds
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, payload TEXT NOT NULL, fetched_at REAL NOT NULL)"
        )
        return conn

    def _init_db(self):
        with self._connect():
            pass

    def get(self, key):
        with self._connect() as conn:
            row = conn.execute("SELECT payload, fetched_at FROM cache WHERE key = ?", (key,)).fetchone()
        if not row:
            return None
        payload, fetched_at = row
        if time.time() - fetched_at > self.ttl_seconds:
            return None
        return json.loads(payload)

    def set(self, key, value):
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (key, payload, fetched_at) VALUES (?, ?, ?)",
                (key, json.dumps(value), time.time()),
            )

    def clear(self):
        with self._connect() as conn:
            conn.execute("DELETE FROM cache")
