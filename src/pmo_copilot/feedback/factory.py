"""Fábrica de backends de feedback, escolhida por URL (`FEEDBACK_DB_URL`).

Exemplos:
    sqlite:///data/feedback.db                 (relativo à raiz do projeto — padrão)
    sqlite:////var/lib/pmo/feedback.db         (caminho absoluto)
    postgresql+psycopg2://user:pass@host/db    (via SQLAlchemy)
    mysql+pymysql://user:pass@host/db          (via SQLAlchemy)

Para plugar um banco novo sem mexer no app:
    register_backend("meubanco", lambda url: MeuStore(url))
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from pmo_copilot import config
from pmo_copilot.feedback.base import FeedbackStore
from pmo_copilot.feedback.sqlite_store import SQLiteFeedbackStore

BackendBuilder = Callable[[str], FeedbackStore]
_BACKENDS: dict[str, BackendBuilder] = {}


def register_backend(scheme: str, builder: BackendBuilder) -> None:
    """Registra (ou substitui) o construtor de backend para um scheme de URL."""
    _BACKENDS[scheme.strip().lower()] = builder


def available_backends() -> list[str]:
    return sorted(_BACKENDS)


def _scheme(url: str) -> str:
    if "://" not in url:
        raise ValueError(f"URL de feedback inválida: {url!r} (esperado 'scheme://...').")
    return url.split("://", 1)[0].split("+", 1)[0].strip().lower()


def _build_sqlite(url: str) -> FeedbackStore:
    caminho = url.split("://", 1)[1]
    if caminho.startswith("/"):
        caminho = caminho[1:]  # 'sqlite:///rel' -> 'rel' ; 'sqlite:////abs' -> '/abs'
    if not caminho or caminho == ":memory:":
        raise ValueError("SQLite de feedback exige um arquivo (':memory:' não é suportado).")
    p = Path(caminho)
    return SQLiteFeedbackStore(p if p.is_absolute() else config.ROOT_DIR / p)


def _build_sqlalchemy(url: str) -> FeedbackStore:
    from pmo_copilot.feedback.sqlalchemy_store import SQLAlchemyFeedbackStore

    return SQLAlchemyFeedbackStore(url)


register_backend("sqlite", _build_sqlite)
for _scheme_name in ("postgresql", "postgres", "mysql", "mariadb", "mssql", "oracle"):
    register_backend(_scheme_name, _build_sqlalchemy)


def get_feedback_store(url: str | None = None, init: bool = True) -> FeedbackStore:
    """Cria o store a partir da URL (padrão: `config.get_feedback_db_url()`) e garante o schema."""
    url = (url or config.get_feedback_db_url()).strip()
    esquema = _scheme(url)
    builder = _BACKENDS.get(esquema)
    if builder is None:
        raise ValueError(
            f"Backend de feedback desconhecido: {esquema!r}. Disponíveis: {', '.join(available_backends())}."
        )
    store = builder(url)
    if init:
        store.init_schema()
    return store
