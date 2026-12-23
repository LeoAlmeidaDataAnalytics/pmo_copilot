"""Backend genérico via SQLAlchemy Core: PostgreSQL, MySQL/MariaDB, SQL Server, Oracle, etc.

Requer `pip install "pmo-copilot[db]"` (SQLAlchemy) e o driver do banco desejado
(ex.: `psycopg2-binary` para PostgreSQL, `pymysql` para MySQL). O import é tardio,
então o restante do projeto não depende de SQLAlchemy.
"""
from __future__ import annotations

from pmo_copilot.feedback.base import FeedbackStore
from pmo_copilot.feedback.models import Feedback, Rating


class SQLAlchemyFeedbackStore(FeedbackStore):
    def __init__(self, url: str):
        try:
            import sqlalchemy as sa
        except ImportError as exc:  # pragma: no cover - depende do ambiente
            raise ImportError(
                "SQLAlchemy não instalado. Instale com: pip install 'pmo-copilot[db]' "
                "(e o driver do seu banco, ex.: psycopg2-binary)."
            ) from exc

        self._sa = sa
        self.engine = sa.create_engine(url, pool_pre_ping=True, future=True)
        self.metadata = sa.MetaData()
        self.table = sa.Table(
            "feedback", self.metadata,
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("created_at", sa.String(40), nullable=False),
            sa.Column("session_id", sa.String(64), nullable=False, default=""),
            sa.Column("message_id", sa.String(64), nullable=False, index=True),
            sa.Column("rating", sa.String(16), nullable=False, index=True),
            sa.Column("comment", sa.Text, nullable=False, default=""),
            sa.Column("question", sa.Text, nullable=False, default=""),
            sa.Column("answer", sa.Text, nullable=False, default=""),
            sa.Column("model", sa.String(120), nullable=False, default=""),
        )

    def init_schema(self) -> None:
        self.metadata.create_all(self.engine)

    def add(self, feedback: Feedback) -> Feedback:
        values = feedback.to_dict()
        values.pop("id")
        with self.engine.begin() as conn:
            res = conn.execute(self.table.insert().values(**values))
            feedback.id = int(res.inserted_primary_key[0])
        return feedback

    def list(self, rating: Rating | None = None, limit: int = 100) -> list[Feedback]:
        q = self._sa.select(self.table).order_by(self.table.c.id.desc()).limit(int(limit))
        if rating is not None:
            q = q.where(self.table.c.rating == Rating(rating).value)
        with self.engine.connect() as conn:
            rows = conn.execute(q).mappings().all()
        return [Feedback(**dict(r)) for r in rows]

    def stats(self) -> dict[str, int]:
        sa = self._sa
        q = sa.select(self.table.c.rating, sa.func.count()).group_by(self.table.c.rating)
        with self.engine.connect() as conn:
            rows = dict(conn.execute(q).all())
        pos, neg = int(rows.get("positive", 0)), int(rows.get("negative", 0))
        return {"total": pos + neg, "positive": pos, "negative": neg}

    def close(self) -> None:
        self.engine.dispose()
