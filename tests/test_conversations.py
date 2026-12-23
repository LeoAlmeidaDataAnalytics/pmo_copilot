"""Testes de persistência das conversas salvas e navegação multipage do Streamlit."""
from __future__ import annotations

from pmo_copilot import config
from pmo_copilot.conversations import SQLiteConversationStore, titulo_da_pergunta


def test_titulo_da_pergunta():
    assert titulo_da_pergunta("  ") == "Nova conversa"
    assert titulo_da_pergunta("Quais projetos críticos?") == "Quais projetos críticos?"
    longo = "A" * 80
    res = titulo_da_pergunta(longo, max_len=20)
    assert len(res) <= 20 and res.endswith("…")


def test_sqlite_conversation_store_crud(tmp_path):
    store = SQLiteConversationStore(tmp_path / "convs.db")
    store.init_schema()

    msgs1 = [
        {"role": "user", "content": "Quais projetos de Tapajós estão atrasados?"},
        {"role": "assistant", "content": "Resposta 1", "id": "m1"},
    ]
    c1 = store.save_conversation("conv-1", msgs1)
    assert c1.title.startswith("Quais projetos de Tapajós")

    msgs2 = [
        {"role": "user", "content": "Liste riscos sem dono"},
        {"role": "assistant", "content": "Resposta 2", "id": "m2"},
    ]
    store.save_conversation("conv-2", msgs2)

    lista = store.list_conversations()
    assert [c.id for c in lista] == ["conv-2", "conv-1"]

    store.update_message_feedback("conv-1", "m1", "positive")
    carregada = store.get_conversation("conv-1")
    assert carregada is not None
    assert len(carregada.messages) == 2
    assert carregada.messages[1]["id"] == "m1"
    assert carregada.messages[1]["feedback"] == "positive"

    store.delete_conversation("conv-1")
    assert store.get_conversation("conv-1") is None
    assert [c.id for c in store.list_conversations()] == ["conv-2"]


def test_app_multipage_chat_salva_e_carrega_conversa(monkeypatch, tmp_path):
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    db_conv = tmp_path / "conversations.db"
    monkeypatch.setattr(config, "CONVERSATIONS_DB_PATH", db_conv)
    st.cache_resource.clear()

    store = SQLiteConversationStore(db_conv)
    store.init_schema()
    store.save_conversation(
        "conv-salva-1",
        [
            {"role": "user", "content": "Qual o CPI global?"},
            {"role": "assistant", "content": "O CPI global é 1.00.", "id": "msg-cpi"},
        ],
    )

    at = AppTest.from_file(config.ROOT_DIR / "app.py", default_timeout=20).run()
    assert len(at.exception) == 0, at.exception

    # Sidebar mostra Nova conversa e a conversa salva
    sidebar_keys = {b.key for b in at.sidebar.button}
    assert "btn_nova_conversa" in sidebar_keys
    assert "conv_open_conv-salva-1" in sidebar_keys

    # Clicar na conversa salva carrega as mensagens na tela
    next(b for b in at.sidebar.button if b.key == "conv_open_conv-salva-1").click().run()
    assert len(at.exception) == 0, at.exception
    assert len(at.session_state["chat_messages"]) == 2
    assert at.session_state["chat_messages"][1]["id"] == "msg-cpi"
