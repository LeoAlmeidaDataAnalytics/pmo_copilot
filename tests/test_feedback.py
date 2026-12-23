"""Testes da persistência de feedback (👍/👎 + comentário) e do conector de bancos."""
from __future__ import annotations

import pytest

from pmo_copilot import config
from pmo_copilot.feedback import (
    MAX_COMMENT_LEN,
    Feedback,
    FeedbackStore,
    Rating,
    available_backends,
    get_feedback_store,
    register_backend,
)
from pmo_copilot.feedback.sqlite_store import SQLiteFeedbackStore


def _fb(rating="positive", comment="", mid="m1") -> Feedback:
    return Feedback(rating=rating, message_id=mid, session_id="s1", comment=comment,
                    question="Quais projetos críticos?", answer="Resposta X", model="gemini-test")


def test_modelo_valida_e_normaliza():
    f = _fb(comment="  ótimo  ")
    assert f.rating is Rating.POSITIVE and f.comment == "ótimo"
    assert len(_fb(comment="a" * 5000).comment) == MAX_COMMENT_LEN
    assert _fb(comment=None).comment == ""
    with pytest.raises(ValueError):
        _fb(rating="neutro")
    with pytest.raises(ValueError):
        _fb(mid="  ")


def test_sqlite_store_crud_e_stats(tmp_path):
    store = get_feedback_store(f"sqlite:///{tmp_path}/fb.db")
    assert isinstance(store, SQLiteFeedbackStore)
    a = store.add(_fb("positive", "bom", "m1"))
    store.add(_fb("negative", "ruim; DROP TABLE feedback;--", "m2"))
    store.add(_fb("negative", "", "m3"))
    assert a.id is not None
    assert store.stats() == {"total": 3, "positive": 1, "negative": 2}
    todos = store.list()
    assert [f.message_id for f in todos] == ["m3", "m2", "m1"]  # mais recentes primeiro
    negativos = store.list(rating=Rating.NEGATIVE)
    assert len(negativos) == 2 and negativos[1].comment.startswith("ruim; DROP")  # sem SQL injection
    assert len(store.list(limit=1)) == 1
    store.init_schema()  # idempotente
    assert store.stats()["total"] == 3


def test_sqlite_caminho_relativo_resolve_na_raiz_do_projeto():
    store = get_feedback_store("sqlite:///data/x_teste.db", init=False)
    assert store.db_path == config.ROOT_DIR / "data" / "x_teste.db"


def test_factory_erros():
    with pytest.raises(ValueError, match="desconhecido"):
        get_feedback_store("mongodb://localhost/x")
    with pytest.raises(ValueError, match="inválida"):
        get_feedback_store("sem-scheme")
    with pytest.raises(ValueError):
        get_feedback_store("sqlite:///:memory:")


def test_url_padrao_vem_do_ambiente(monkeypatch, tmp_path):
    monkeypatch.setenv("FEEDBACK_DB_URL", f"sqlite:///{tmp_path}/env.db")
    assert config.get_feedback_db_url().endswith("env.db")
    store = get_feedback_store()
    store.add(_fb())
    assert (tmp_path / "env.db").exists()
    monkeypatch.setenv("FEEDBACK_DB_URL", "  ")
    assert config.get_feedback_db_url() == config.DEFAULT_FEEDBACK_DB_URL


def test_register_backend_customizado(tmp_path):
    class MemStore(FeedbackStore):
        def __init__(self, url):
            self.rows = []

        def init_schema(self):
            pass

        def add(self, feedback):
            feedback.id = len(self.rows) + 1
            self.rows.append(feedback)
            return feedback

        def list(self, rating=None, limit=100):
            return self.rows[:limit]

        def stats(self):
            return {"total": len(self.rows), "positive": 0, "negative": 0}

    register_backend("memtest", MemStore)
    assert "memtest" in available_backends()
    store = get_feedback_store("memtest://qualquer")
    assert store.add(_fb()).id == 1


def test_backend_sqlalchemy_generico(tmp_path):
    pytest.importorskip("sqlalchemy")
    from pmo_copilot.feedback.sqlalchemy_store import SQLAlchemyFeedbackStore

    store = SQLAlchemyFeedbackStore(f"sqlite:///{tmp_path}/sa.db")
    store.init_schema()
    store.add(_fb("positive", "ok", "a"))
    store.add(_fb("negative", "ruim", "b"))
    assert store.stats() == {"total": 2, "positive": 1, "negative": 1}
    assert [f.message_id for f in store.list()] == ["b", "a"]
    assert [f.message_id for f in store.list(rating="positive")] == ["a"]
    store.close()


def test_app_mostra_botoes_de_feedback_e_abre_dialogo(monkeypatch, tmp_path):
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("FEEDBACK_DB_URL", f"sqlite:///{tmp_path}/app_fb.db")
    st.cache_resource.clear()

    at = AppTest.from_file(config.ROOT_DIR / "app.py", default_timeout=20)
    at.session_state["chat_messages"] = [
        {"role": "user", "content": "Pergunta"},
        {"role": "assistant", "content": "Resposta do agente", "id": "msg-abc"},
        {"role": "assistant", "content": "⚠️ erro", },  # sem id: não avaliável
    ]
    at.run()
    assert len(at.exception) == 0, at.exception
    keys = {b.key for b in at.button}
    assert {"fb_up_msg-abc", "fb_down_msg-abc"} <= keys
    assert sum(1 for k in keys if k and k.startswith("fb_up_")) == 1

    next(b for b in at.button if b.key == "fb_up_msg-abc").click().run()
    assert len(at.exception) == 0, at.exception
    assert any(t.key == "fb_comment_msg-abc" for t in at.text_input)
    assert any(b.key == "fb_send_msg-abc" for b in at.button)

    next(t for t in at.text_input if t.key == "fb_comment_msg-abc").input("Muito claro!").run()
    next(b for b in at.button if b.key == "fb_send_msg-abc").click().run()
    assert len(at.exception) == 0, at.exception

    store = get_feedback_store(f"sqlite:///{tmp_path}/app_fb.db")
    itens = store.list()
    assert len(itens) == 1
    assert itens[0].rating is Rating.POSITIVE
    assert itens[0].comment == "Muito claro!"
