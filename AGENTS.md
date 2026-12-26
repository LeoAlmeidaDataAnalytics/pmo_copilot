# AGENTS.md — PMO Copilot (MineraSul S.A.)
> Documento de contexto e diretrizes de engenharia para o Antigravity CLI e agentes de desenvolvimento.
> Carregado automaticamente pelo Antigravity ao inicializar neste repositório para economia de tokens e alinhamento instantâneo.

---

## 🚫 Governança de Git (Obrigatório)
> **NUNCA execute operações de escrita ou sincronização no Git sem autorização explícita do usuário.**
- **Proibido sem ordem ou confirmação prévia:** criar branch (`git branch`, `git checkout -b`), fazer `commit`, `push`, `pull`, `fetch`, `merge`, `rebase`, `stash` ou trocar de branch (`git checkout`/`switch`).
- **Permitido sem pedir permissão:** apenas leitura de estado local (`git status`, `git diff`, `git log`).
- Ao concluir uma tarefa, informe o que foi alterado e **aguarde o usuário autorizar** qualquer operação de Git.

---

## 🏢 Domínio e Contexto do Projeto
- **Empresa:** MineraSul S.A. (Mineradora multinacional fictícia com complexos em Tapajós, Serra Azul, Carajás Norte, Unidade Andina e Minas Centrais).
- **Portfólio:** 350 projetos de capital (CAPEX) totalizando ~US$ 14,5 Bilhões em moeda estrangeira (**sempre USD**).
- **Frameworks de Governança:** 
  - EVM (*Earned Value Management* / Valor Agregado: PV, EV, AC, CPI, SPI, EAC, VAC).
  - Metodologia *Front-End Loading* (FEL 1 - Identificação, FEL 2 - Seleção, FEL 3 - Definição, Implantação e Operação/Encerramento).
  - Matriz de Riscos Corporativa (Crítico, Alto, Médio, Baixo).

---

## ⚖️ Princípio Arquitetural Fundamental (Regra de Ouro)
> **O LLM NUNCA FAZ CONTAS.**
1. **Cálculos Determinísticos em Python:** Todos os cálculos de EVM, métricas agregadas de portfólio, verificação das 16 regras de conformidade e semáforos de saúde (🔴/🟡/🟢) são obrigatoriamente executados em Python puro com Pandas/NumPy (`metrics.py`, `compliance.py`).
2. **Papel dos Modelos de IA (CrewAI + Gemini):** O LLM é acionado unicamente para redigir análises estratégicas executivas em prosa e responder a dúvidas conversacionais em linguagem natural com base nos dados exatos fornecidos via tools determinísticas (`tools.py`, `chat.py`).
3. **Validação Anti-Alucinação (`reporting.py`):** Todo texto gerado pela IA passa por validação com expressões regulares (`REGEX_CODIGO`, `REGEX_CODIGO_SUSPEITO`) para garantir que nenhum código de projeto seja inventado.

---

## 🗂️ Estrutura do Código e Módulos
- **`app.py` + `app_pages/`:** Aplicação multipage em Streamlit (`st.navigation` na sidebar esquerda):
  - **`app.py`:** Entrypoint com `st.set_page_config`, tema/CSS global Deep Slate e navegação entre páginas.
  - **`app_pages/chat.py` (Página 1 — padrão, estilo Gemini App):** Interface limpa dedicada à conversa (`✦ Olá, como posso lhe ajudar?`), input arredondado, chips de sugestão (somem após iniciar), avaliação inline compacta `👍`/`👎` com transição suave, **conversas salvas** na sidebar esquerda (com exclusão) e configurações discretas no ícone de engrenagem (`:material/settings:`).
  - **`app_pages/dashboard.py` (Página 2 — Painel & Relatórios):** Filtros globais e `/health` na sidebar (somente nessa página), Barra de Status Cross-Filter (PowerBI) e 4 abas analíticas:
    1. *Painel Executivo Interativo (PowerBI):* 6 KPIs com sparklines e deltas, Alocação por Complexo clicável (`Barras` ou `Treemap`), Distribuição clicável (`Semáforo`, `Funil FEL`, `Por Tipo`), Curva S multi-modo (`Acumulado`, `Desembolso Mensal`, `Variações CV & SV`) e Matriz de Quadrantes EVM (`CPI × SPI`) com suporte a clique, Box e Lasso select.
    2. *Semáforo & Raio-X de Projetos:* Tabela interativa com seleção de linha (`on_select="rerun"`), ordenação rápida, Curva S individual, gráfico Waterfall (`BAC → EAC`), cartões de achados, riscos abertos, checklist FEL e marcos (milestones).
    3. *Auditoria Stage-Gate & Matriz 5×5:* Violações por categoria/severidade clicáveis, Matriz de Riscos Corporativa 5×5 (Heatmap `Probabilidade × Impacto`), ranking clicável das 16 regras oficiais, validação de recall vs gabarito mock (100% de recall em 115 falhas injetadas) e matriz completa de não-conformidades.
    4. *Relatório Executivo Autônomo (CrewAI):* Geração autônoma com equipe de 4 agentes e download de relatórios salvos em `reports/`.
- **`src/pmo_copilot/`:**
  - `config.py`: Gestão de caminhos (`DATA_DIR`, `REPORTS_DIR`, `DB_PATH`, `CONVERSATIONS_DB_PATH`), fallback de modelos Gemini (`AVAILABLE_MODELS`) e carregamento de chaves (`GEMINI_API_KEY`).
  - `domain.py`: Constantes, fases FEL, enumerações de risco e catálogo oficial das 16 regras de auditoria.
  - `data/generator.py`: Gerador sintético de 350 projetos, curvas temporais S, riscos e documentos com injeção de falhas conhecidas.
  - `data/repository.py`: Acesso ao banco de dados relacional SQLite (`data/portfolio.db`).
  - `analytics/metrics.py`: Fórmulas exatas de EVM e cálculo de curvas S acumuladas.
  - `analytics/compliance.py`: Motor determinístico de auditoria e atribuição de semáforo.
  - `reporting.py`: Montagem de relatórios com números do sistema e validador anti-alucinação de códigos.
  - `health.py`: Health checks determinísticos (liveness, readiness, deep) com status RFC pass/warn/fail: SQLite, motor EVM, API Gemini (chave mascarada) e I/O. Exibido no dashboard (pílula `/health` + popover na sidebar).
  - `agents/tools.py`: Ferramentas estruturadas (`@tool`) para CrewAI consumirem o motor determinístico.
  - `prompts.py`: Fonte única dos system prompts (blocos: identidade, Regra de Ouro, escopo/recusa, segurança anti-injeção, estilo didático) compostos por papel; contexto real (empresa, corte, nº de projetos) lido do banco.
  - `agents/crew.py`: Definição dos 4 agentes CrewAI (Controller CAPEX, Auditor Stage-Gate, Especialista em Riscos, Gerente Geral PMO).
  - `agents/chat.py`: Orquestrador conversacional do chat com injeção de contexto estruturado e fallback automático de modelos (503/429).
  - `conversations/`: Persistência local SQLite das conversas salvas do chat (`data/conversations.db`).
  - `feedback/`: Persistência de avaliações (👍/👎 + comentário opcional) das respostas do chat com contrato abstrato (`FeedbackStore`), backend padrão SQLite (`data/feedback.db`), backend genérico SQLAlchemy (`SQLAlchemyFeedbackStore`) e fábrica configurável via `FEEDBACK_DB_URL`.
  - `cli.py`: Ponto de entrada CLI para geração de relatórios sem interface web.
- **`tests/`:** Suíte completa de testes unitários cobrindo analytics, compliance, chat, conversations, feedback, health, prompts, regressões e reporting.
- **`.streamlit/config.toml`:** Configuração padrão do Tema Escuro (*Dark Mode* estilo Gemini Web: `#131314` / `#1E1F20`) com fonte Inter nativa.

---

## 🎨 Diretrizes de UI / Streamlit
1. **Tema Noturno Obrigatório (Gemini Web Dark):** Cores de fundo `#131314` (background) e `#1E1F20` (secondary/sidebar), texto `#E3E3E3`, destaque `#8AB4F8`, bordas `#2E3033`.
2. **Página Inicial Limpa Estilo Gemini App (`app_pages/chat.py`):** Somente a conversa na área principal (`✦ Olá, como posso lhe ajudar?` em cor sólida `#E3E3E3`), 8 cards maiores de perguntas pré-definidas (grade 2×4), conversas salvas na barra lateral esquerda, ícone discreto de engrenagem fixado no canto inferior direito da sidebar e acesso aos gráficos/relatórios via menu lateral (`Painel & Relatórios`).
3. **Gráficos Plotly & Cross-Filtering (PowerBI):** Todos os gráficos devem conter `template="plotly_dark"`, fundos transparentes `paper_bgcolor="rgba(0,0,0,0)"`, `plot_bgcolor="rgba(0,0,0,0)"`, fontes `Inter` e suporte a seleção interativa (`on_select="rerun"`) para filtrar os demais visuais dinamicamente.
4. **Depreciações:** NUNCA utilizar `use_container_width=True`. Utilizar `width="stretch"` ou a nova API nativa do Streamlit.
5. **Segurança de API Key:** A chave `GEMINI_API_KEY` nunca deve ser exibida em texto aberto no front-end. Utilizar campo de senha `type="password"` ou carregar de `.env`.

---

## 🧪 Comandos Úteis de Desenvolvimento
- **Executar testes:** `.venv/bin/pytest -v`
- **Verificar compilação:** `.venv/bin/python -m compileall src/ app.py tests/`
- **Testar Streamlit sem abrir navegador (Headless):**
  `.venv/bin/python -c "from streamlit.testing.v1 import AppTest; at = AppTest.from_file('app.py').run(); assert len(at.exception) == 0; print('OK')"`
- **Executar app:** `.venv/bin/streamlit run app.py`

