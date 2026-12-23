"""Interface abstrata do armazenamento de feedback. O app depende apenas deste contrato."""
from __future__ import annotations

from abc import ABC, abstractmethod

from pmo_copilot.feedback.models import Feedback, Rating


class FeedbackStore(ABC):
    """Contrato que todo backend (SQLite, Postgres, MySQL...) deve implementar."""

    @abstractmethod
    def init_schema(self) -> None:
        """Cria a estrutura (tabela/índices) caso ainda não exista. Deve ser idempotente."""

    @abstractmethod
    def add(self, feedback: Feedback) -> Feedback:
        """Persiste o feedback e devolve-o com `id` preenchido."""

    @abstractmethod
    def list(self, rating: Rating | None = None, limit: int = 100) -> list[Feedback]:
        """Lista feedbacks (mais recentes primeiro), opcionalmente filtrando por rating."""

    @abstractmethod
    def stats(self) -> dict[str, int]:
        """Retorna contagens: {'total', 'positive', 'negative'}."""

    def close(self) -> None:  # pragma: no cover - opcional
        """Libera recursos (conexões/pools), se houver."""
