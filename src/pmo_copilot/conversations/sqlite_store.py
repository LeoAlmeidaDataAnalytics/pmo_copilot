"""Persistência SQLite local das conversas salvas do chat (`data/conversations.db`)."""
from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path

from pmo_copilot import config
from pmo_copilot.conversations.models import Conversation, agora_iso, titulo_da_pergunta

_DDL = """
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    message_id TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    feedback TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, seq);
CREATE INDEX IF NOT EXISTS idx_conversations_updated ON conversations(updated_at DESC);
"""


class SQLiteConversationStore:
    """Armazena e recupera conversas do chat em banco SQLite dedicado."""

    def __init__(self, db_path: Path | str = config.CONVERSATIONS_DB_PATH):
        self.db_path = Path(db_path)

    def _connect(self) -> contextlib.closing:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.execute("PRAGMA foreign_keys = ON")
        return contextlib.closing(conn)

    def init_schema(self) -> None:
        with self._connect() as conn, conn:
            conn.executescript(_DDL)

    def save_conversation(
        self,
        conv_id: str,
        messages: list[dict],
        title: str | None = None,
    ) -> Conversation:
        """Cria ou atualiza uma conversa e sincroniza suas mensagens."""
        if not conv_id or not conv_id.strip():
            raise ValueError("conv_id é obrigatório.")

        agora = agora_iso()
        if title is None:
            primeira_user = next((m.get("content", "") for m in messages if m.get("role") == "user"), "")
            titulo_final = titulo_da_pergunta(primeira_user)
        else:
            titulo_final = titulo_da_pergunta(title)

        with self._connect() as conn, conn:
            existente = conn.execute(
                "SELECT title, created_at FROM conversations WHERE id = ?",
                (conv_id,),
            ).fetchone()

            if existente:
                created_at = existente[1]
                # Preserva título já salvo caso não tenha sido passado explicitamente
                if title is None and existente[0]:
                    titulo_final = existente[0]
                conn.execute(
                    "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
                    (titulo_final, agora, conv_id),
                )
            else:
                created_at = agora
                conn.execute(
                    "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (conv_id, titulo_final, created_at, agora),
                )

            conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
            conn.executemany(
                "INSERT INTO messages (conversation_id, message_id, role, content, feedback, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (
                        conv_id,
                        str(m.get("id") or ""),
                        str(m.get("role") or "user"),
                        str(m.get("content") or ""),
                        str(m.get("feedback") or ""),
                        str(m.get("created_at") or agora),
                    )
                    for m in messages
                ],
            )

        return Conversation(
            id=conv_id,
            title=titulo_final,
            created_at=created_at,
            updated_at=agora,
            messages=list(messages),
        )

    def list_conversations(self, limit: int = 50) -> list[Conversation]:
        """Lista conversas salvas ordenadas da mais recente para a mais antiga."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations "
                "ORDER BY updated_at DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
        return [
            Conversation(id=r[0], title=r[1], created_at=r[2], updated_at=r[3])
            for r in rows
        ]

    def get_conversation(self, conv_id: str) -> Conversation | None:
        """Carrega uma conversa completa com todas as suas mensagens."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?",
                (conv_id,),
            ).fetchone()
            if not row:
                return None
            msg_rows = conn.execute(
                "SELECT message_id, role, content, feedback, created_at FROM messages "
                "WHERE conversation_id = ? ORDER BY seq ASC",
                (conv_id,),
            ).fetchall()

        mensagens: list[dict] = []
        for msg_id, role, content, fb, created_at in msg_rows:
            item: dict = {"role": role, "content": content, "created_at": created_at}
            if msg_id:
                item["id"] = msg_id
            if fb:
                item["feedback"] = fb
            mensagens.append(item)

        return Conversation(
            id=row[0],
            title=row[1],
            created_at=row[2],
            updated_at=row[3],
            messages=mensagens,
        )

    def update_message_feedback(self, conv_id: str, message_id: str, rating: str) -> None:
        """Atualiza o selo de feedback de uma mensagem já salva."""
        with self._connect() as conn, conn:
            conn.execute(
                "UPDATE messages SET feedback = ? WHERE conversation_id = ? AND message_id = ?",
                (rating, conv_id, message_id),
            )

    def delete_conversation(self, conv_id: str) -> None:
        """Exclui uma conversa e todas as suas mensagens."""
        with self._connect() as conn, conn:
            conn.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
