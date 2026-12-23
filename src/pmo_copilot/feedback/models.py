"""Modelo de dados do feedback (👍/👎) dado pelo usuário a uma resposta do agente."""
from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum

MAX_COMMENT_LEN = 2000


class Rating(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"


def _agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Feedback:
    """Avaliação de uma resposta do agente. Valida e normaliza os campos na criação."""

    rating: Rating
    message_id: str
    session_id: str = ""
    comment: str = ""
    question: str = ""
    answer: str = ""
    model: str = ""
    created_at: str = field(default_factory=_agora_iso)
    id: int | None = None

    def __post_init__(self) -> None:
        self.rating = Rating(self.rating)  # ValueError se inválido
        if not str(self.message_id).strip():
            raise ValueError("message_id é obrigatório.")
        self.comment = (self.comment or "").strip()[:MAX_COMMENT_LEN]

    def to_dict(self) -> dict:
        d = asdict(self)
        d["rating"] = self.rating.value
        return d


def novo_id() -> str:
    """Gera um identificador único para mensagens/sessões do chat."""
    return uuid.uuid4().hex
