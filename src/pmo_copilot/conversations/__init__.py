"""Persistência local de conversas salvas do chat (`data/conversations.db`)."""
from pmo_copilot.conversations.models import Conversation, titulo_da_pergunta
from pmo_copilot.conversations.sqlite_store import SQLiteConversationStore

__all__ = ["Conversation", "SQLiteConversationStore", "titulo_da_pergunta"]
