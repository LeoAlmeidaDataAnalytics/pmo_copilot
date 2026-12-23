"""Modelos de dados para conversas salvas do chat."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def titulo_da_pergunta(texto: str, max_len: int = 44) -> str:
    """Gera um título curto e legível para a conversa a partir da primeira pergunta."""
    limpo = " ".join((texto or "").split()).strip()
    if not limpo:
        return "Nova conversa"
    if len(limpo) <= max_len:
        return limpo
    return limpo[: max_len - 1].rstrip() + "…"


@dataclass
class Conversation:
    """Conversa salva com seu histórico de mensagens."""

    id: str
    title: str
    created_at: str = field(default_factory=agora_iso)
    updated_at: str = field(default_factory=agora_iso)
    messages: list[dict] = field(default_factory=list)
