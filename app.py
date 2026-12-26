"""PMO Copilot (MineraSul S.A.) — Entrypoint Streamlit multipage.

Página 1 (padrão): Assistente conversacional limpo (estilo Gemini App) com conversas salvas na barra lateral.
Página 2 (menu lateral): Painel Executivo PowerBI, Raio-X, Auditoria Stage-Gate 5×5 e Relatório CrewAI.
"""
from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="PMO Copilot | MineraSul S.A.",
    page_icon="⛏️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Refinamento geral de containers e cards com borda nativa (Gemini Web Dark) */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #1E1F20 !important;
        border: 1px solid #2E3033 !important;
        border-radius: 14px !important;
        box-shadow: 0 8px 24px -4px rgba(0, 0, 0, 0.45) !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(138, 180, 248, 0.45) !important;
    }

    /* Métricas nativas com visual C-Level */
    div[data-testid="stMetric"] {
        background: #1E1F20 !important;
        border: 1px solid #2E3033 !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35) !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em !important;
        color: #E3E3E3 !important;
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 500 !important;
        color: #9AA0A6 !important;
        text-transform: uppercase !important;
        font-size: 0.72rem !important;
        letter-spacing: 0.05em !important;
    }

    /* Barra minimalista de contexto no topo (Painel & Relatórios) */
    .top-context-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        padding: 6px 4px 14px 4px;
        border-bottom: 1px solid #2E3033;
        margin-bottom: 10px;
    }
    .top-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        font-weight: 600;
        color: #E3E3E3;
    }
    .exec-pill-bar {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .exec-pill {
        background: #1E1F20;
        border: 1px solid #2E3033;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 11.5px;
        font-weight: 500;
        color: #E3E3E3;
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }

    /* Gemini App Hero & Greeting (cor sólida padrão Gemini Web) */
    .gemini-web-wrap {
        text-align: center;
        padding: 28px 12px 18px 12px;
        max-width: 780px;
        margin: 0 auto;
    }
    .gemini-greeting {
        font-size: 36px;
        font-weight: 500;
        letter-spacing: -0.02em;
        line-height: 1.25;
        margin-bottom: 6px;
        color: #E3E3E3;
        display: inline-block;
    }
    .gemini-sparkle {
        color: #8AB4F8;
        margin-right: 6px;
    }
    .gemini-sub {
        font-size: 18px;
        font-weight: 400;
        color: #9AA0A6;
        letter-spacing: -0.01em;
        margin-top: 2px;
    }

    /* Estilização da barra de digitar estilo Gemini App (Pill Input) */
    div[data-testid="stChatInput"] {
        max-width: 820px !important;
        margin: 6px auto 14px auto !important;
    }
    div[data-testid="stChatInput"] > div {
        background-color: #1E1F20 !important;
        border: 1px solid #3C4043 !important;
        border-radius: 9999px !important;
        padding: 6px 14px !important;
        box-shadow: 0 10px 30px -6px rgba(0, 0, 0, 0.55) !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stChatInput"] > div:focus-within {
        border-color: #8AB4F8 !important;
        box-shadow: 0 10px 32px -4px rgba(138, 180, 248, 0.22) !important;
    }

    /* Cards maiores e confortáveis para perguntas pré-definidas */
    .st-key-gemini_prompt_chips button {
        min-height: 68px !important;
        padding: 12px 14px !important;
        border-radius: 14px !important;
        background-color: #1E1F20 !important;
        border: 1px solid #2E3033 !important;
        color: #E3E3E3 !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        line-height: 1.35 !important;
        white-space: normal !important;
        transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.15s ease !important;
    }
    .st-key-gemini_prompt_chips button:hover {
        background-color: #282A2C !important;
        border-color: #5F6368 !important;
        transform: translateY(-1px) !important;
    }

    /* Engrenagem de configurações fixada bem no canto inferior direito da sidebar */
    section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
        display: flex !important;
        flex-direction: column !important;
        height: 100vh !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 auto !important;
        padding-bottom: 12px !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] > div > div[data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 auto !important;
        min-height: 100% !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stLayoutWrapper"]:has(.st-key-sidebar_settings_footer),
    section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(.st-key-sidebar_settings_footer),
    .st-key-sidebar_settings_footer {
        margin-top: auto !important;
        margin-left: auto !important;
        align-self: flex-end !important;
        width: fit-content !important;
    }

    /* Barra de Cross-Filter Estilo PowerBI */
    .powerbi-bar {
        background: linear-gradient(90deg, rgba(138, 180, 248, 0.14) 0%, #1E1F20 100%);
        border: 1px solid rgba(138, 180, 248, 0.45);
        border-radius: 12px;
        padding: 10px 16px;
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .powerbi-chip {
        background: rgba(138, 180, 248, 0.18);
        border: 1px solid #8AB4F8;
        color: #E3E3E3;
        border-radius: 999px;
        padding: 3px 11px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Cards Customizados de Auditoria */
    .metric-card {
        background-color: #1E1F20 !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        border: 1px solid #2E3033 !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.35) !important;
        margin-bottom: 10px !important;
        transition: all 0.2s ease-in-out !important;
        color: #E3E3E3 !important;
    }
    .metric-card:hover {
        border-color: #8AB4F8 !important;
        box-shadow: 0 6px 12px -2px rgba(138, 180, 248, 0.2) !important;
    }

    /* Badges de Semáforo tipo Pill */
    .badge-red {
        background-color: rgba(239, 68, 68, 0.18) !important;
        color: #FCA5A5 !important;
        border: 1px solid rgba(239, 68, 68, 0.45) !important;
        padding: 3px 10px !important;
        border-radius: 9999px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
    }
    .badge-yellow {
        background-color: rgba(245, 158, 11, 0.18) !important;
        color: #FCD34D !important;
        border: 1px solid rgba(245, 158, 11, 0.45) !important;
        padding: 3px 10px !important;
        border-radius: 9999px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
    }
    .badge-green {
        background-color: rgba(16, 185, 129, 0.18) !important;
        color: #6EE7B7 !important;
        border: 1px solid rgba(16, 185, 129, 0.45) !important;
        padding: 3px 10px !important;
        border-radius: 9999px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
    }
    .badge-blue {
        background-color: rgba(59, 130, 246, 0.18) !important;
        color: #93C5FD !important;
        border: 1px solid rgba(59, 130, 246, 0.45) !important;
        padding: 3px 10px !important;
        border-radius: 9999px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        letter-spacing: 0.03em !important;
        text-transform: uppercase !important;
    }

    /* Caixa discreta de feedback inline com transição suave ao lado dos emojis */
    @keyframes fbSlideIn {
        from {
            opacity: 0;
            transform: translateX(-10px) scale(0.97);
        }
        to {
            opacity: 1;
            transform: translateX(0) scale(1);
        }
    }
    [class*="st-key-fb_inline_"] {
        max-width: 390px !important;
        background: rgba(30, 31, 32, 0.92) !important;
        border: 1px solid #3C4043 !important;
        border-radius: 10px !important;
        padding: 2px 6px !important;
        box-shadow: 0 2px 10px -3px rgba(0, 0, 0, 0.45) !important;
        animation: fbSlideIn 0.22s cubic-bezier(0.22, 1, 0.36, 1) forwards !important;
        transform-origin: left center !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    [class*="st-key-fb_inline_"]:focus-within {
        border-color: rgba(138, 180, 248, 0.65) !important;
        box-shadow: 0 2px 14px -3px rgba(138, 180, 248, 0.22) !important;
    }
    [class*="st-key-fb_inline_"] input {
        font-size: 12.5px !important;
        padding-top: 4px !important;
        padding-bottom: 4px !important;
    }

    /* Estilização moderna para Abas (Tabs) */
    button[data-baseweb="tab"] {
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 10px 18px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

page = st.navigation(
    [
        st.Page("app_pages/chat.py", title="Assistente", icon=":material/auto_awesome:", default=True),
        st.Page("app_pages/dashboard.py", title="Painel & Relatórios", icon=":material/bar_chart:"),
    ],
    position="sidebar",
)
page.run()
