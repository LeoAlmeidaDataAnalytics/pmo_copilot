"""Página principal — Assistente PMO Copilot (interface limpa estilo Gemini App)."""
from __future__ import annotations

import os

import streamlit as st

from pmo_copilot import config, health
from pmo_copilot.conversations import SQLiteConversationStore
from pmo_copilot.feedback import MAX_COMMENT_LEN, Feedback, Rating, get_feedback_store, novo_id

# ==============================================================================
# STORES EM CACHE (FEEDBACK E CONVERSAS SALVAS)
# ==============================================================================
@st.cache_resource(show_spinner=False)
def obter_feedback_store():
    """Store de feedback (SQLite por padrão; troque via FEEDBACK_DB_URL). Retorna None se indisponível."""
    try:
        return get_feedback_store()
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def obter_conversation_store() -> SQLiteConversationStore | None:
    """Store SQLite local das conversas salvas (`data/conversations.db`)."""
    try:
        store = SQLiteConversationStore(config.CONVERSATIONS_DB_PATH)
        store.init_schema()
        return store
    except Exception:
        return None


# ==============================================================================
# ESTADO DA CONVERSA ATUAL
# ==============================================================================
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []
if "chat_session_id" not in st.session_state:
    st.session_state["chat_session_id"] = novo_id()


def _iniciar_nova_conversa() -> None:
    st.session_state["chat_messages"] = []
    st.session_state["chat_session_id"] = novo_id()
    for k in [k for k in st.session_state if k.startswith("fb_pending_")]:
        st.session_state.pop(k, None)


def _persistir_conversa_atual() -> None:
    msgs = st.session_state.get("chat_messages", [])
    if not msgs:
        return
    conv_store = obter_conversation_store()
    if conv_store is None:
        return
    try:
        conv_store.save_conversation(st.session_state["chat_session_id"], msgs)
    except Exception:
        pass


def _salvar_feedback(msg_id: str, rating: str, comentario: str) -> None:
    """Persiste o feedback no backend configurado e sincroniza na conversa salva."""
    msgs = st.session_state["chat_messages"]
    idx = next((i for i, m in enumerate(msgs) if m.get("id") == msg_id), None)
    if idx is None:
        st.session_state.pop(f"fb_pending_{msg_id}", None)
        st.rerun()
    pergunta = next((m["content"] for m in reversed(msgs[:idx]) if m["role"] == "user"), "")
    store = obter_feedback_store()
    try:
        if store is None:
            raise RuntimeError("banco de feedback indisponível")
        store.add(
            Feedback(
                rating=rating,
                message_id=msg_id,
                session_id=st.session_state["chat_session_id"],
                comment=comentario,
                question=pergunta,
                answer=msgs[idx]["content"],
                model=config.get_model_name(),
            )
        )
        msgs[idx]["feedback"] = rating
        conv_store = obter_conversation_store()
        if conv_store is not None:
            conv_store.update_message_feedback(st.session_state["chat_session_id"], msg_id, rating)
        st.session_state.pop(f"fb_pending_{msg_id}", None)
        st.toast("Obrigado pelo feedback!", icon="✅")
    except Exception as exc:
        st.toast(f"Não foi possível salvar o feedback: {exc}", icon="⚠️")
    st.rerun()


def renderizar_mensagem(msg: dict, com_feedback: bool = True) -> None:
    """Renderiza uma mensagem do chat; respostas do agente ganham 👍/👎 com caixa discreta ao lado."""
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if not (com_feedback and msg["role"] == "assistant" and msg.get("id")):
            return
        msg_id = msg["id"]
        if msg.get("feedback"):
            emoji = "👍" if msg["feedback"] == Rating.POSITIVE.value else "👎"
            st.caption(f"✓ Obrigado pelo feedback ({emoji})")
            return

        pending_key = f"fb_pending_{msg_id}"
        pendente = st.session_state.get(pending_key)
        c_up, c_down, c_box, _ = st.columns([0.65, 0.65, 4.7, 4.0], gap="small", vertical_alignment="center")

        if c_up.button(
            "👍",
            key=f"fb_up_{msg_id}",
            help="Resposta útil",
            type="primary" if pendente == Rating.POSITIVE.value else "tertiary",
        ):
            st.session_state[pending_key] = None if pendente == Rating.POSITIVE.value else Rating.POSITIVE.value
            st.rerun()

        if c_down.button(
            "👎",
            key=f"fb_down_{msg_id}",
            help="Resposta ruim",
            type="primary" if pendente == Rating.NEGATIVE.value else "tertiary",
        ):
            st.session_state[pending_key] = None if pendente == Rating.NEGATIVE.value else Rating.NEGATIVE.value
            st.rerun()

        if pendente:
            with c_box:
                with st.container(key=f"fb_inline_{msg_id}"):
                    f_in, f_send, f_cancel = st.columns([5.8, 2.0, 0.8], gap="small", vertical_alignment="center")
                    comentario = f_in.text_input(
                        "Comentário (opcional)",
                        max_chars=MAX_COMMENT_LEN,
                        placeholder="Comentário (opcional)",
                        label_visibility="collapsed",
                        key=f"fb_comment_{msg_id}",
                    )
                    if f_send.button("Enviar", type="primary", width="stretch", key=f"fb_send_{msg_id}"):
                        _salvar_feedback(msg_id, pendente, comentario)
                    if f_cancel.button("✕", width="stretch", key=f"fb_cancel_{msg_id}", help="Cancelar", type="tertiary"):
                        st.session_state.pop(pending_key, None)
                        st.rerun()


# ==============================================================================
# BARRA LATERAL ESQUERDA (ESTILO GEMINI APP: NOVA CONVERSA + CONVERSAS SALVAS)
# ==============================================================================
with st.sidebar:
    if st.button(":material/edit_square: Nova conversa", width="stretch", type="secondary", key="btn_nova_conversa"):
        _iniciar_nova_conversa()
        st.rerun()

    st.caption("Conversas salvas")
    conv_store = obter_conversation_store()
    conversas = conv_store.list_conversations(limit=40) if conv_store is not None else []
    sessao_ativa = st.session_state["chat_session_id"]

    if not conversas:
        st.caption("_Suas conversas aparecerão aqui._")
    else:
        for conv in conversas:
            ativa = conv.id == sessao_ativa and bool(st.session_state["chat_messages"])
            col_c, col_del = st.columns([5.2, 1.0], gap="small", vertical_alignment="center")
            if col_c.button(
                conv.title,
                key=f"conv_open_{conv.id}",
                type="secondary" if ativa else "tertiary",
                width="stretch",
                help=conv.title,
            ):
                carregada = conv_store.get_conversation(conv.id)
                if carregada is not None:
                    st.session_state["chat_session_id"] = carregada.id
                    st.session_state["chat_messages"] = carregada.messages
                    for k in [k for k in st.session_state if k.startswith("fb_pending_")]:
                        st.session_state.pop(k, None)
                    st.rerun()
            if col_del.button(
                ":material/delete:",
                key=f"conv_del_{conv.id}",
                type="tertiary",
                help="Excluir conversa",
            ):
                conv_store.delete_conversation(conv.id)
                if conv.id == sessao_ativa:
                    _iniciar_nova_conversa()
                st.rerun()

    with st.container(key="sidebar_settings_footer"):
        with st.popover("", icon=":material/settings:", type="tertiary", help="Configurações"):
            chave_ok = bool(config.get_gemini_api_key())
            if chave_ok:
                st.caption(":green[●] **GEMINI_API_KEY** configurada")
            else:
                st.warning("Chave Gemini não configurada no `.env`")
                api_key_in = st.text_input(
                    "Inserir Chave Gemini",
                    type="password",
                    help="Insira a chave da API do Gemini para habilitar o assistente.",
                    key="chat_api_key_input",
                )
                if api_key_in and api_key_in.strip():
                    os.environ["GEMINI_API_KEY"] = api_key_in.strip()
                    st.session_state.pop("last_deep_health", None)
                    st.rerun()

            opcoes_modelo = list(config.AVAILABLE_MODELS)
            modelo_atual = config.get_model_name()
            if modelo_atual not in opcoes_modelo:
                opcoes_modelo.insert(0, modelo_atual)
            modelo_sel = st.selectbox(
                "Modelo Gemini",
                options=opcoes_modelo,
                index=opcoes_modelo.index(modelo_atual),
                help="Fallback automático em caso de erro 503/429.",
                key="chat_model_select",
            )
            if modelo_sel != modelo_atual:
                os.environ["GEMINI_MODEL"] = modelo_sel
                st.session_state.pop("last_deep_health", None)
                st.rerun()

            st.divider()
            verify_net = st.session_state.pop("chat_health_verify_net", False)
            rel_saude = health.check_system_health(verify_gemini_network=verify_net)
            if verify_net:
                st.session_state["last_deep_health"] = rel_saude
            saude_ativa = st.session_state.get("last_deep_health", rel_saude)
            dot = "🟢" if saude_ativa.status == "healthy" else ("🟡" if saude_ativa.status == "degraded" else "🔴")
            st.caption(f"{dot} `/health`: **{saude_ativa.rfc_status.upper()}** ({saude_ativa.total_latency_ms:.0f} ms)")
            if st.button(":material/network_ping: Testar rede Gemini", width="stretch", key="btn_chat_ping"):
                st.session_state["chat_health_verify_net"] = True
                st.rerun()


# ==============================================================================
# ÁREA PRINCIPAL — SOMENTE CONVERSA ESTILO GEMINI APP
# ==============================================================================
SUGESTOES_CHAT = [
    ("🚩 Tapajós com SPI < 0.9", "Quais projetos do Complexo Tapajós estão com SPI abaixo de 0.9?"),
    ("⚠️ Riscos críticos sem dono", "Liste os riscos de nível Crítico ou Alto que ainda estão sem responsável definido."),
    ("👤 PMs sobrecarregados", "Existem gerentes de projetos (PMs) sobrecarregados com mais de 6 projetos ativos? Destaque a situação deles."),
    ("💸 Maiores estouros de EAC", "Quais são os 5 projetos com maior estouro previsto de orçamento total (EAC acima do orçamento total)?"),
    ("📊 Resumo geral do portfólio", "Faça um resumo executivo dos KPIs gerais do portfólio (CAPEX, CPI, SPI e semáforo)."),
    ("🧟 Projetos zumbis em execução", "Quais projetos em execução estão sem lançamentos (projetos zumbis) e qual o impacto deles?"),
    ("📋 Projetos sem baseline aprovada", "Quais projetos em implantação estão sem baseline aprovada?"),
    ("🏭 Desempenho por complexo", "Compare o desempenho (CAPEX, CPI, SPI e projetos críticos) entre os complexos da MineraSul."),
]

mensagens = st.session_state["chat_messages"]
prompt_digitado = None

if not mensagens:
    st.space("medium")
    _, col_gemini, _ = st.columns([0.10, 0.80, 0.10])
    with col_gemini:
        st.markdown(
            """
            <div class="gemini-web-wrap">
                <div class="gemini-greeting"><span class="gemini-sparkle">✦</span>Olá, como posso lhe ajudar?</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        prompt_digitado = st.chat_input("Peça ao Gemini PMO Copilot...")

        with st.container(key="gemini_prompt_chips"):
            for linha_idx in range(0, len(SUGESTOES_CHAT), 4):
                cols_chips = st.columns(4, gap="small")
                for offset, (rotulo, texto_prompt) in enumerate(SUGESTOES_CHAT[linha_idx : linha_idx + 4]):
                    chip_num = linha_idx + offset + 1
                    with cols_chips[offset]:
                        if st.button(rotulo, width="stretch", key=f"chip_{chip_num}", wrap=True):
                            st.session_state["pending_prompt"] = texto_prompt
else:
    _, col_gemini, _ = st.columns([0.12, 0.76, 0.12])
    with col_gemini:
        for msg in mensagens:
            renderizar_mensagem(msg)
    prompt_digitado = st.chat_input("Peça ao Gemini PMO Copilot...")

prompt_ativo = prompt_digitado
if "pending_prompt" in st.session_state:
    prompt_ativo = st.session_state.pop("pending_prompt")

if prompt_ativo:
    st.session_state["chat_messages"].append({"role": "user", "content": prompt_ativo})
    chave_chat = config.get_gemini_api_key()
    if not chave_chat:
        st.session_state["chat_messages"].append(
            {
                "role": "assistant",
                "content": "❌ **GEMINI_API_KEY não configurada.** Abra **Configurações** na barra lateral esquerda para inserir sua chave.",
            }
        )
        _persistir_conversa_atual()
        st.rerun()
    else:
        _, col_resp, _ = st.columns([0.12, 0.76, 0.12])
        with col_resp:
            with st.chat_message("user"):
                st.markdown(prompt_ativo)
            with st.chat_message("assistant"):
                with st.spinner("Analisando dados determinísticos do portfólio..."):
                    resposta_ok = True
                    try:
                        from pmo_copilot.agents.chat import responder_pergunta

                        resposta = responder_pergunta(
                            pergunta=prompt_ativo,
                            historico=st.session_state["chat_messages"][:-1],
                            api_key=chave_chat,
                        )
                    except Exception as e:
                        resposta_ok = False
                        resposta = f"⚠️ Ocorreu um erro ao processar sua consulta: `{e}`"
        nova_msg = {"role": "assistant", "content": resposta}
        if resposta_ok:
            nova_msg["id"] = novo_id()
        st.session_state["chat_messages"].append(nova_msg)
        _persistir_conversa_atual()
        st.rerun()
