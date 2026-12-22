import json
import os
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path


class DocumentStore:
    def __init__(self, directory):
        directory = Path(directory)
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = directory / "documents.sqlite3"
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS sources (
                    cache_key TEXT PRIMARY KEY,
                    document_id TEXT UNIQUE,
                    task_id TEXT UNIQUE,
                    title TEXT NOT NULL,
                    url TEXT,
                    original BLOB,
                    document TEXT,
                    stored_at INTEGER NOT NULL
                )
            """)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.row_factory = sqlite3.Row
            yield db

    def find(self, *, cache_key=None, task_id=None, document_id=None):
        with self.connect() as db:
            row = db.execute("""
                SELECT cache_key, document_id, task_id, title, url, original IS NOT NULL AS has_original,
                       document, stored_at
                FROM sources WHERE cache_key = ? OR task_id = ? OR document_id = ?
            """, (cache_key, task_id, document_id)).fetchone()
        return dict(row) if row else None

    def start(self, cache_key, task_id, title, url, original):
        with self.connect() as db:
            db.execute("""
                INSERT INTO sources(cache_key, task_id, title, url, original, stored_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (cache_key, task_id, title, url, original, int(time.time())))

    def finish(self, cache_key, doc):
        with self.connect() as db:
            db.execute("""
                INSERT INTO sources(cache_key, document_id, title, url, document, stored_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    document_id = excluded.document_id, document = excluded.document, stored_at = excluded.stored_at
            """, (cache_key, doc["id"], doc["title"], doc["url"], json.dumps(doc, ensure_ascii=False), int(time.time())))

    def discard_failed_task(self, task_id):
        with self.connect() as db:
            db.execute("DELETE FROM sources WHERE task_id = ? AND document IS NULL", (task_id,))

    def list_documents(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute("""
                SELECT document_id AS id, title, stored_at, url, original IS NOT NULL AS has_original
                FROM sources WHERE document_id IS NOT NULL ORDER BY stored_at DESC, rowid DESC
            """)]

    def original(self, document_id):
        with self.connect() as db:
            return db.execute("SELECT title, original FROM sources WHERE document_id = ? AND original IS NOT NULL",
                              (document_id,)).fetchone()
