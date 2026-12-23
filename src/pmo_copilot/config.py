"""Configurações centrais: caminhos, variáveis de ambiente e LLM."""
from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

# Raiz do repositório (…/src/pmo_copilot/config.py -> sobe 3 níveis)
ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT_DIR / ".env"
DATA_DIR = ROOT_DIR / "data"
REPORTS_DIR = ROOT_DIR / "reports"
DB_PATH = DATA_DIR / "portfolio.db"
GABARITO_PATH = DATA_DIR / "gabarito.csv"
CONVERSATIONS_DB_PATH = DATA_DIR / "conversations.db"

load_dotenv(ENV_PATH)

# Data de corte dos dados (fechamento do último mês)
DATA_CORTE = date(2026, 9, 30)

DEFAULT_MODEL = "gemini-3.8-flash"
AVAILABLE_MODELS = ("gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash-lite")
DEFAULT_FEEDBACK_DB_URL = "sqlite:///data/feedback.db"


def get_gemini_api_key() -> str | None:
    chave = os.getenv("GEMINI_API_KEY", "").strip()
    return chave or None


def get_feedback_db_url() -> str:
    """URL do banco de feedback (SQLite por padrão; troque por Postgres/MySQL via .env)."""
    return os.getenv("FEEDBACK_DB_URL", DEFAULT_FEEDBACK_DB_URL).strip() or DEFAULT_FEEDBACK_DB_URL


def normalize_model_name(modelo: str | None) -> str:
    """Normaliza o nome do modelo Gemini, removendo eventual prefixo `gemini/`."""
    val = (modelo or "").strip()
    if val.startswith("gemini/"):
        val = val.removeprefix("gemini/").strip()
    return val or DEFAULT_MODEL


def get_model_name() -> str:
    return normalize_model_name(os.getenv("GEMINI_MODEL", DEFAULT_MODEL))


def get_candidate_models(primary: str | None = None) -> list[str]:
    """Retorna o modelo principal seguido pelos fallbacks sem duplicidade."""
    primeiro = normalize_model_name(primary) if primary else get_model_name()
    candidatos = [primeiro]
    for alt in AVAILABLE_MODELS:
        if alt not in candidatos:
            candidatos.append(alt)
    return candidatos


def is_transient_llm_error(exc: Exception) -> bool:
    """Identifica erros temporários de disponibilidade/cota (503/429) para acionar fallback."""
    msg = str(exc).lower()
    return any(
        termo in msg
        for termo in ("503", "unavailable", "429", "resource_exhausted", "high demand", "overloaded")
    )


def build_llm(api_key: str | None = None, temperature: float = 0.3, model_name: str | None = None):
    """Cria o LLM Gemini do CrewAI. Import tardio para não pesar o dashboard."""
    from crewai import LLM

    chave = (api_key or "").strip() or get_gemini_api_key()
    if not chave:
        raise ValueError(
            "GEMINI_API_KEY não encontrada. Defina no arquivo .env ou informe na interface."
        )
    modelo = normalize_model_name(model_name) if model_name else get_model_name()
    return LLM(model=f"gemini/{modelo}", api_key=chave, temperature=temperature)
