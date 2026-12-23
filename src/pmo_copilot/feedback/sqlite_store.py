"""Backend SQLite (stdlib, sem dependências extras) — padrão do projeto."""
from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path

from pmo_copilot.feedback.base import FeedbackStore
from pmo_copilot.feedback.models import Feedback, Rating

_DDL = """
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    session_id TEXT NOT NULL DEFAULT '',
    message_id TEXT NOT NULL,
    rating TEXT NOT NULL CHECK (rating IN ('positive', 'negative')),
    comment TEXT NOT NULL DEFAULT '',
    question TEXT NOT NULL DEFAULT '',
    answer TEXT NOT NULL DEFAULT '',
    model TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_feedback_message ON feedback(message_id);
CREATE INDEX IF NOT EXISTS idx_feedback_rating ON feedback(rating);
"""

_COLS = "id, created_at, session_id, message_id, rating, comment, question, answer, model"


class SQLiteFeedbackStore(FeedbackStore):
    def __init__(self, db_path: Path | str):
        self.db_path = Path(db_path)

    def _connect(self) -> contextlib.closing:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        return contextlib.closing(sqlite3.connect(self.db_path, timeout=5.0))

    def init_schema(self) -> None:
        with self._connect() as conn, conn:
            conn.executescript(_DDL)

    def add(self, feedback: Feedback) -> Feedback:
        with self._connect() as conn, conn:
            cur = conn.execute(
                "INSERT INTO feedback (created_at, session_id, message_id, rating, comment, question, answer, model) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (feedback.created_at, feedback.session_id, feedback.message_id, feedback.rating.value,
                 feedback.comment, feedback.question, feedback.answer, feedback.model),
            )
            feedback.id = cur.lastrowid
        return feedback

    def list(self, rating: Rating | None = None, limit: int = 100) -> list[Feedback]:
        sql = f"SELECT {_COLS} FROM feedback"
        params: list = []
        if rating is not None:
            sql += " WHERE rating = ?"
            params.append(Rating(rating).value)
        sql += " ORDER BY id DESC LIMIT ?"
        params.append(int(limit))
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            Feedback(id=r[0], created_at=r[1], session_id=r[2], message_id=r[3], rating=r[4],
                     comment=r[5], question=r[6], answer=r[7], model=r[8])
            for r in rows
        ]

    def stats(self) -> dict[str, int]:
        with self._connect() as conn:
            rows = dict(conn.execute("SELECT rating, COUNT(*) FROM feedback GROUP BY rating").fetchall())
        pos, neg = int(rows.get("positive", 0)), int(rows.get("negative", 0))
        return {"total": pos + neg, "positive": pos, "negative": neg}
