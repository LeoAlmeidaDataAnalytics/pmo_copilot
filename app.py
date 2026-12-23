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

    /* Refinamento geral de containers e cards com borda nativa */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.78) 0%, rgba(15, 23, 42, 0.92) 100%) !important;
        border: 1px solid rgba(51, 65, 85, 0.85) !important;
        border-radius: 14px !important;
        box-shadow: 0 8px 24px -4px rgba(0, 0, 0, 0.35), inset 0 1px 0 0 rgba(255, 255, 255, 0.05) !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(96, 165, 250, 0.45) !important;
    }

    /* Métricas nativas com visual C-Level */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.92) 0%, rgba(15, 23, 42, 0.96) 100%) !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em !important;
        color: #F8FAFC !important;
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 500 !important;
        color: #94A3B8 !important;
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
        border-bottom: 1px solid rgba(51, 65, 85, 0.45);
        margin-bottom: 10px;
    }
    .top-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        font-weight: 600;
        color: #CBD5E1;
    }
    .exec-pill-bar {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .exec-pill {
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(51, 65, 85, 0.8);
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 11.5px;
        font-weight: 500;
        color: #CBD5E1;
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }

    /* Gemini App Hero & Greeting */
    .gemini-web-wrap {
        text-align: center;
        padding: 28px 12px 18px 12px;
        max-width: 780px;
        margin: 0 auto;
    }
    .gemini-greeting {
        font-size: 36px;
        font-weight: 700;
        letter-spacing: -0.03em;
        line-height: 1.2;
        margin-bottom: 6px;
        background: linear-gradient(90deg, #60A5FA 0%, #A855F7 48%, #EC4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        display: inline-block;
    }
    .gemini-sub {
        font-size: 18px;
        font-weight: 400;
        color: #94A3B8;
        letter-spacing: -0.01em;
        margin-top: 2px;
    }

    /* Estilização da barra de digitar estilo Gemini App (Pill Input) */
    div[data-testid="stChatInput"] {
        max-width: 820px !important;
        margin: 6px auto 12px auto !important;
    }
    div[data-testid="stChatInput"] > div {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
        border-radius: 9999px !important;
        padding: 6px 14px !important;
        box-shadow: 0 10px 30px -6px rgba(0, 0, 0, 0.45) !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stChatInput"] > div:focus-within {
        border-color: #60A5FA !important;
        box-shadow: 0 10px 32px -4px rgba(59, 130, 246, 0.28) !important;
    }

    /* Barra de Cross-Filter Estilo PowerBI */
    .powerbi-bar {
        background: linear-gradient(90deg, rgba(59, 130, 246, 0.18) 0%, rgba(30, 41, 59, 0.85) 100%);
        border: 1px solid rgba(96, 165, 250, 0.5);
        border-radius: 12px;
        padding: 10px 16px;
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .powerbi-chip {
        background: rgba(59, 130, 246, 0.25);
        border: 1px solid #60A5FA;
        color: #F8FAFC;
        border-radius: 999px;
        padding: 3px 11px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Cards Customizados de Auditoria */
    .metric-card {
        background-color: #1E293B !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        border: 1px solid #334155 !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3) !important;
        margin-bottom: 10px !important;
        transition: all 0.2s ease-in-out !important;
        color: #F1F5F9 !important;
    }
    .metric-card:hover {
        border-color: #60A5FA !important;
        box-shadow: 0 6px 12px -2px rgba(96, 165, 250, 0.2) !important;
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
        background: rgba(30, 41, 59, 0.72) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 10px !important;
        padding: 2px 6px !important;
        box-shadow: 0 2px 10px -3px rgba(0, 0, 0, 0.35) !important;
        animation: fbSlideIn 0.22s cubic-bezier(0.22, 1, 0.36, 1) forwards !important;
        transform-origin: left center !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    [class*="st-key-fb_inline_"]:focus-within {
        border-color: rgba(96, 165, 250, 0.55) !important;
        box-shadow: 0 2px 14px -3px rgba(59, 130, 246, 0.25) !important;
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
