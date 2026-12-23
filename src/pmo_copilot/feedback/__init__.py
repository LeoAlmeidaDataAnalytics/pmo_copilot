"""Persistência do feedback (👍/👎 + comentário) sobre as respostas do agente."""
from pmo_copilot.feedback.base import FeedbackStore
from pmo_copilot.feedback.factory import available_backends, get_feedback_store, register_backend
from pmo_copilot.feedback.models import MAX_COMMENT_LEN, Feedback, Rating, novo_id

__all__ = [
    "Feedback", "FeedbackStore", "Rating", "MAX_COMMENT_LEN", "novo_id",
    "get_feedback_store", "register_backend", "available_backends",
]
