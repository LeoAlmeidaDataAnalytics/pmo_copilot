# ⛏️ PMO Copilot — MineraSul S.A.

Assistente autônomo de inteligência artificial para **Governança de Portfólio, Auditoria Stage-Gate (FEL) e Controle Financeiro de CAPEX** em uma mineradora multinacional.

Desenvolvido com **CrewAI + Google Gemini**, **Streamlit (Dark Theme)**, **Plotly** e **Pandas/NumPy**.

---

## 🎯 Arquitetura & Princípio Fundamental
O sistema foi concebido com uma premissa inegociável de **engenharia confiável de IA**:
> **O LLM NUNCA FAZ CONTAS.**
> 
> Todos os cálculos contábeis e de engenharia (EVM, CPI, SPI, EAC, VAC, queima de contingência, curvas S acumuladas e checagem de 16 regras de conformidade) são executados exclusivamente por código **Python determinístico**.
> 
> A equipe de IA (CrewAI + Google Gemini) é alimentada com esses dados exatos e atua no que a IA generativa faz de melhor: **interpretação estratégica, correlação causal, síntese executiva e respostas conversacionais em linguagem natural**.

```
MineraSul S.A. (>300 Projetos Mock — ~US$ 14.5 Bi)
       │
       ▼
┌────────────────────────────────────────────────────────┐
│  Motor Determinístico Python (Pandas/NumPy)            │
│  - EVM: CPI, SPI, EAC, VAC, Contingência, Curvas S     │
│  - Auditoria: 16 regras (Stage-Gate, Baselines, Riscos)│
│  - Semáforo de Saúde: 🟢 Verde | 🟡 Amarelo | 🔴 Vermelho│
└────────────────────────────────────────────────────────┘
       │
       ▼ (Tools Determinísticas: KPIs, Filtros, Ficha, Riscos, PMs)
┌────────────────────────────────────────────────────────┐
│  Camada de Inteligência (CrewAI + Gemini 2.5 Flash)    │
│  1. 🤖 Assistente Conversacional (Chat com Portfólio)  │
│  2. 📝 Equipe de Relatório Executivo Mensal            │
│     - Controller de CAPEX & EVM                        │
│     - Auditor de Stage-Gate (FEL)                      │
│     - Especialista em Riscos e Alocação de PMs         │
│     - Gerente Geral do PMO (Compilação e Decisões)     │
│  3. 🛡️ Validador Anti-Alucinação (Regex Sanitizer)    │
└────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────┐
│  Interface Executiva Multipage (app.py — Dark Mode)    │
│  - ✦ Página 1 (Assistente): Chat limpo Gemini App +    │
│      conversas salvas na sidebar + feedback 👍/👎      │
│  - 📊 Página 2 (Painel & Relatórios):                  │
│      • Cross-Filtering PowerBI, Curva S & Quadrante    │
│      • Semáforo, Waterfall & Raio-X por Clique         │
│      • Auditoria Stage-Gate & Matriz Riscos 5×5        │
│      • Relatório Executivo Autônomo CrewAI (.md)       │
└────────────────────────────────────────────────────────┘
```

---

## 🗂️ Estrutura do Projeto

```
teste/
├── app.py                      # Entrypoint multipage Streamlit (st.navigation + tema/CSS global)
├── app_pages/
│   ├── chat.py                 # Página 1 (padrão): Assistente Gemini App + conversas salvas + ⚙️
│   └── dashboard.py            # Página 2: Painel PowerBI, Raio-X, Auditoria 5×5 e Relatórios CrewAI
├── pyproject.toml              # Empacotamento profissional (Python >=3.10)
├── README.md                   # Documentação completa do projeto
├── AGENTS.md                   # Contexto de projeto para o Antigravity CLI (economiza tokens)
├── GEMINI.md                   # Ponte de regras para agentes Gemini
├── .env                        # Chaves de API e banco de feedback (GEMINI_API_KEY, GEMINI_MODEL, FEEDBACK_DB_URL)
├── .streamlit/
│   └── config.toml             # Tema escuro estilo Gemini Web (#131314 / #1E1F20 + Inter)
├── data/
│   ├── portfolio.db            # Banco SQLite com tabelas relacionais do portfólio
│   └── gabarito.csv            # Gabarito de falhas injetadas (Recall de 100%)
├── reports/                    # Relatórios executivos gerados pelos agentes em Markdown
├── src/
│   └── pmo_copilot/
│       ├── __init__.py
│       ├── config.py           # Configurações de caminhos, fallback de modelos e inicialização do Gemini
│       ├── domain.py           # Regras de conformidade, limites, matriz de risco e fases FEL
│       ├── reporting.py        # Montagem do relatório e validador anti-alucinação
│       ├── health.py           # Health checks (liveness/readiness/deep): SQLite, motor EVM, Gemini, I/O
│       ├── prompts.py          # System prompts centralizados (blocos comuns + papel + contexto real do banco)
│       ├── cli.py              # Linha de comando para rodar a Crew autônoma
│       ├── data/
│       │   ├── generator.py    # Gerador sintético com curvas S, EVM e injeção de falhas
│       │   └── repository.py   # Carregamento e abstração do SQLite
│       ├── analytics/
│       │   ├── metrics.py      # Fórmulas EVM, agregadores e curva S acumulada
│       │   └── compliance.py   # Motor de auditoria das 16 regras e semáforo
│       ├── conversations/
│       │   ├── models.py       # Dataclass Conversation e geração de título automático
│       │   └── sqlite_store.py # Persistência local de conversas salvas (data/conversations.db)
│       ├── feedback/
│       │   ├── models.py       # Dataclass Feedback e enum Rating (positive/negative)
│       │   ├── base.py         # Contrato abstrato FeedbackStore (plugável)
│       │   ├── sqlite_store.py # Backend padrão SQLite (data/feedback.db)
│       │   ├── sqlalchemy_store.py # Backend genérico SQLAlchemy (Postgres/MySQL/etc.)
│       │   └── factory.py      # Fábrica por URL (FEEDBACK_DB_URL) e register_backend
│       └── agents/
│           ├── tools.py        # Ferramentas CrewAI determinísticas
│           ├── crew.py         # Montagem da equipe de 4 agentes especializados
│           └── chat.py         # Orquestrador conversacional do chat interativo
└── tests/
    ├── test_analytics.py       # Testes unitários de EVM e consistência contábil
    ├── test_compliance.py      # Testes de auditoria e recall contra o gabarito mock
    ├── test_chat.py            # Testes do agente conversacional
    ├── test_conversations.py   # Testes de conversas salvas e navegação multipage
    ├── test_feedback.py        # Testes da persistência de feedback e conectores
    ├── test_health.py          # Testes dos health checks (liveness, motor EVM, banco, agregação)
    ├── test_prompts.py         # Testes dos system prompts e da Crew de 4 agentes
    ├── test_regressions.py     # Testes de regressão de segurança, runtime e UI
    └── test_reporting.py       # Testes do validador anti-alucinação de códigos
```

---

## 🚀 Como Executar

### 1. Ativar o Ambiente Virtual
```bash
source .venv/bin/activate
```

### 2. Iniciar o Dashboard Streamlit (Recomendado)
```bash
streamlit run app.py
```
Acesse no seu navegador: `http://localhost:8501`.

No app você pode:
- **Conversar com o Assistente (Página 1 — estilo Gemini App):** Fundo preto/grafite (`#131314`), interface limpa dedicada à conversa (`✦ Olá, como posso lhe ajudar?`), barra de digitar arredondada, 8 cards maiores de perguntas sugeridas (2×4), avaliação inline `👍`/`👎` com comentário opcional, **conversas salvas** na barra lateral esquerda e ícone de engrenagem (`⚙️`) no canto inferior direito da sidebar.
- **Acessar Gráficos e Relatórios (Página 2 — Painel & Relatórios no menu esquerdo):** Cross-Filtering Dinâmico estilo PowerBI, Curva S, Quadrante EVM (`CPI × SPI`), Semáforo & Raio-X por clique (Waterfall `BAC → EAC`), Auditoria Stage-Gate & Matriz de Riscos 5×5 e Geração de Relatórios Autônomos (CrewAI).
- **Gerar Relatórios Autônomos (CrewAI):** Acionar a equipe de 4 agentes para produzir o parecer executivo completo com download imediato em `.md`.

### 3. Gerar Relatório Executivo via Terminal
```bash
python -m pmo_copilot.cli
```
O relatório será gravado automaticamente na pasta `reports/`.

### 4. Rodar a Suíte de Testes Automatizados (23 Testes)
```bash
pytest -v
```

### 4.1 Health Check (Observabilidade)
O módulo `src/pmo_copilot/health.py` fornece verificações de saúde com status RFC (`pass`/`warn`/`fail`):
- **Liveness** (`check_liveness`): processo vivo, uptime e versão (sem I/O).
- **Readiness / Deep** (`check_system_health`): SQLite (conexão read-only, 10 tabelas, latência), motor determinístico EVM (autoteste) e catálogo de regras, chave/API Gemini (chave mascarada; ping de rede opcional, sem custo de tokens) e I/O de `data/` e `reports/`.
- **Agregação:** qualquer componente essencial `unhealthy` → HTTP 503; `degraded` (ex.: sem chave Gemini) → 200; tudo ok → 200.
- **Frontend:** pílula `/health` na barra superior e painel "Inspecionar Probes" na sidebar do dashboard.
- **Liveness nativa do Streamlit:** `curl -i http://localhost:8501/_stcore/health`.
- **Pendente:** rota HTTP própria `/health` (exigiria wrapper `st.App`/ASGI).

### 5. Regenerar ou Alterar o Volume da Base Mock
```bash
python -m pmo_copilot.data.generator --n 350 --seed 42
```
Também disponível interativamente na barra lateral do Streamlit!


---

## 📌 As 16 Regras de Governança Auditadas

| Categoria | Regra | Condição de Disparo | Gravidade |
|---|---|---|---|
| **Financeiro** | `CPI_BAIXO` | CPI < 0.90 (ou crítico se < 0.80) — custo real superando valor entregue | Alto / Crítico |
| **Financeiro** | `EAC_ESTOURO` | EAC Projetado > Orçamento Total (Base + Contingência) | Crítico |
| **Financeiro** | `CONTINGENCIA` | < 25% de contingência disponível com avanço físico < 60% | Crítico |
| **Financeiro** | `OPEX_EM_CAPEX` | Despesas operacionais classificadas indevidamente como investimento | Alto |
| **Financeiro** | `COMPROMETIDO_ABERTO` | Projeto encerrado mantendo contratos ou pedidos em aberto | Alto |
| **Prazo** | `SPI_BAIXO` | SPI < 0.90 (ou crítico se < 0.80) — cronograma atrasado | Alto / Crítico |
| **Prazo** | `PRAZO_VENCIDO` | Data de término da linha de base ultrapassada e projeto segue ativo | Crítico |
| **Prazo** | `MARCO_ATRASADO` | Marco crítico com atraso superior a 60 dias sem entrega concluída | Alto |
| **Governança** | `SEM_BASELINE` | Projeto em fase de Execução sem linha de base formalizada | Crítico |
| **Governança** | `DOC_GATE_AUSENTE` | Documento mandatório da fase (ex: Licença, Projeto Executivo) ausente | Crítico |
| **Governança** | `REPORT_ATRASADO` | Status report mensal sem atualização há mais de 40 dias | Médio |
| **Governança** | `MUDANCA_PENDENTE` | Solicitação de mudança (change request) travada há mais de 60 dias | Médio |
| **Governança** | `ZUMBI` | Projeto classificado como ativo, mas sem desembolso nos últimos 4 meses | Alto |
| **Governança** | `PM_SOBRECARREGADO` | Gerente de projetos (PM) acumulando mais de 6 projetos sob sua gestão | Alto |
| **Riscos** | `RISCO_SEM_DONO` | Risco Alto ou Crítico em aberto sem gestor responsável designado | Crítico |
| **Riscos** | `RISCO_SEM_PLANO` | Risco Alto ou Crítico aberto sem plano de mitigação aprovado | Alto |

---

## 🛡️ Validador Anti-Alucinação (`reporting.py`)
Para impedir erros comuns em relatórios gerados por IA generativa:
1. **Validação de Sintaxe e Existência:** Varre o texto gerado em busca de códigos de projeto no padrão corporativo (`ABC-2024-001`). Se o modelo citar um código inexistente, um aviso com tarja vermelha é injetado no relatório.
2. **Detecção de Códigos Inventados:** Identifica padrões artificiais frequentes em modelos (ex: `PRJ-SA-004`) e notifica a governança.
3. **Tabelas e KPIs Nativos:** As tabelas executivas não são geradas pela IA; elas são compiladas diretamente pelo Python e anexadas ao Markdown final.

---

## 🤖 Integração com Antigravity CLI (`AGENTS.md`)
O repositório inclui o arquivo de governança de agentes `AGENTS.md` (e `GEMINI.md`) na raiz. Quando qualquer sessão do **Antigravity CLI** é iniciada, ele carrega automaticamente esse contexto, garantindo:
- **Economia maciça de tokens**: A IA não precisa navegar e reler arquivos dezenas de vezes para entender a arquitetura.
- **Aderência estrita à regra determinística**: Impede que futuras sessões tentem fazer cálculos matemáticos no prompt.
- **Padronização de código e UI**: Preserva o Dark Theme e o estilo dos componentes Streamlit.
