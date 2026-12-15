"""Ferramentas determinísticas para os agentes CrewAI consultarem o portfólio.

Garante que os agentes consumam números exatos pré-calculados em Python,
evitando qualquer cálculo manual ou alucinação aritmética pelo LLM.
"""
from __future__ import annotations

import json

import pandas as pd
from crewai.tools import tool

from pmo_copilot import domain
from pmo_copilot.analytics import compliance, metrics
from pmo_copilot.data import repository


def _num(v, casas: int = 2):
    """Arredonda um número; devolve None se for NaN (JSON válido)."""
    return None if v is None or pd.isna(v) else round(float(v), casas)


def _pct(v, casas: int = 1) -> str:
    """Formata um percentual; devolve 'n/d' se ausente/NaN."""
    return "n/d" if v is None or pd.isna(v) else f"{float(v):.{casas}%}"


def _contains(serie: pd.Series, texto: str) -> pd.Series:
    """Busca textual literal (sem regex) e case-insensitive em uma Series."""
    return serie.fillna("").astype(str).str.lower().str.contains(texto.strip().lower(), regex=False, na=False)


def _records_json(df: pd.DataFrame) -> list[dict]:
    """Converte DataFrame em registros JSON-compatíveis (substituindo NaN/NA por None)."""
    return [
        {k: (None if (not isinstance(v, (list, dict, tuple)) and pd.isna(v)) else v) for k, v in row.items()}
        for row in df.to_dict(orient="records")
    ]


def _dumps(dados) -> str:
    """Serializa resposta das tools garantindo JSON estrito (sem NaN/Infinity)."""
    return json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False)


def _carregar_dados():
    port = repository.carregar_portfolio()
    m = metrics.metricas_projetos(port)
    achados = compliance.auditar(port, m)
    m_saude = compliance.semaforo(m, achados)
    return port, m_saude, achados


@tool("Obter KPIs Gerais do Portfólio")
def obter_kpis_portfolio() -> str:
    """Retorna os indicadores consolidados de todo o portfólio de projetos (CAPEX em USD, EVM e Saúde)."""
    port, m, achados = _carregar_dados()
    resumo = metrics.resumo_portfolio(m).iloc[0]

    cont_saude = m["saude"].value_counts().to_dict()

    dados = {
        "empresa": port.empresa,
        "data_corte": str(port.data_corte),
        "total_projetos": int(resumo["projetos"]),
        "distribuicao_saude": {
            "vermelho_critico": int(cont_saude.get("🔴 Vermelho", 0)),
            "amarelo_alerta": int(cont_saude.get("🟡 Amarelo", 0)),
            "verde_regular": int(cont_saude.get("🟢 Verde", 0)),
        },
        "financeiro_usd": {
            "orcamento_total_com_contingencia": f"US$ {resumo['orcamento_total']:,.2f}",
            "realizado_ac": f"US$ {resumo['ac']:,.2f}",
            "comprometido_total": f"US$ {resumo['comprometido']:,.2f}",
            "saldo_a_comprometer": f"US$ {resumo['saldo_a_comprometer']:,.2f}",
            "eac_projetado_total": f"US$ {resumo['eac_total']:,.2f}",
            "variacao_prevista_vs_orcamento": f"US$ {resumo['variacao_vs_orcamento_total']:,.2f}",
        },
        "desempenho_global_evm": {
            "cpi_portfolio": _num(resumo["cpi"], 3),
            "spi_portfolio": _num(resumo["spi"], 3),
        },
        "total_achados_auditoria": {
            "criticos": int((achados["severidade"] == "Crítico").sum()),
            "altos": int((achados["severidade"] == "Alto").sum()),
            "medios": int((achados["severidade"] == "Médio").sum()),
        },
    }
    return _dumps(dados)


@tool("Listar Projetos Críticos do Portfólio")
def listar_projetos_criticos(limite: int = 15) -> str:
    """Retorna os N projetos mais críticos (maior pontuação de risco e piores desvios de CPI/SPI)."""
    _, m, achados = _carregar_dados()

    vermelhos = m[m["saude"] == "🔴 Vermelho"].sort_values(
        by=["pontuacao_risco", "orcamento_total"], ascending=[False, False]
    ).head(limite)

    resultado = []
    for _, p in vermelhos.iterrows():
        p_achados = _records_json(
            achados[achados["codigo"] == p["codigo"]][["severidade", "regra", "detalhe"]]
        )
        resultado.append({
            "codigo": p["codigo"],
            "nome": p["nome"],
            "unidade": p["unidade"],
            "tipo": p["tipo"],
            "fase": p["fase"],
            "pm": p["pm"],
            "orcamento_total_usd": f"US$ {p['orcamento_total']:,.2f}",
            "realizado_usd": f"US$ {p['ac']:,.2f}",
            "eac_total_usd": f"US$ {p['eac_total']:,.2f}",
            "variacao_vs_orcamento_total_usd": f"US$ {p['variacao_vs_orcamento_total']:,.2f}",
            "cpi": _num(p["cpi"]),
            "spi": _num(p["spi"]),
            "contingencia_restante_pct": _pct(p["contingencia_restante_pct"]),
            "pontuacao_risco": int(p["pontuacao_risco"]),
            "achados_auditoria": p_achados,
        })

    return _dumps(resultado)


@tool("Obter Resumo por Unidade de Negócio")
def obter_resumo_por_unidade() -> str:
    """Retorna consolidação financeira e quantidade de projetos críticos por complexo/unidade mineradora."""
    _, m, _ = _carregar_dados()
    por_u = metrics.resumo_portfolio(m, por="unidade")

    saude_u = m.groupby(["unidade", "saude"]).size().unstack(fill_value=0)

    resultado = []
    for _, row in por_u.iterrows():
        u_nome = row["unidade"]
        v = int(saude_u.loc[u_nome, "🔴 Vermelho"]) if "🔴 Vermelho" in saude_u.columns and u_nome in saude_u.index else 0
        a = int(saude_u.loc[u_nome, "🟡 Amarelo"]) if "🟡 Amarelo" in saude_u.columns and u_nome in saude_u.index else 0
        g = int(saude_u.loc[u_nome, "🟢 Verde"]) if "🟢 Verde" in saude_u.columns and u_nome in saude_u.index else 0

        resultado.append({
            "unidade": u_nome,
            "projetos": int(row["projetos"]),
            "orcamento_total_usd": f"US$ {row['orcamento_total']:,.2f}",
            "realizado_usd": f"US$ {row['ac']:,.2f}",
            "cpi": _num(row["cpi"]),
            "spi": _num(row["spi"]),
            "saude": {"criticos_vermelho": v, "atencao_amarelo": a, "regular_verde": g},
        })

    return _dumps(resultado)


@tool("Consultar Ficha Detalhada de um Projeto")
def consultar_projeto(codigo: str) -> str:
    """Retorna o raio-X completo de um projeto específico pelo seu código (ex: 'SAZ-2024-001')."""
    port, m, achados = _carregar_dados()
    codigo_norm = codigo.strip().upper()
    p_row = m[m["codigo"].str.upper() == codigo_norm]
    if p_row.empty:
        return _dumps({"erro": f"Projeto com código '{codigo}' não encontrado."})

    p = p_row.iloc[0]
    codigo_exato = p["codigo"]
    pid = int(p["id"])

    # Riscos abertos
    riscos = _records_json(
        port.riscos[(port.riscos["projeto_id"] == pid) & (port.riscos["status"] == "Aberto")][
            ["titulo", "nivel", "responsavel", "plano_resposta"]
        ]
    )

    # Marcos
    marcos = _records_json(
        port.marcos[port.marcos["projeto_id"] == pid][
            ["nome", "data_planejada", "data_real", "critico"]
        ]
    )

    # Documentos
    docs = _records_json(
        port.documentos_gate[port.documentos_gate["projeto_id"] == pid][
            ["documento", "status"]
        ]
    )

    # Achados
    p_achados = _records_json(
        achados[achados["codigo"] == codigo_exato][["severidade", "regra", "titulo", "detalhe"]]
    )

    ficha = {
        "codigo": codigo_exato,
        "nome": p["nome"],
        "unidade": p["unidade"],
        "tipo": p["tipo"],
        "fase": p["fase"],
        "pm": p["pm"],
        "saude": p["saude"],
        "orcamento": {
            "orcamento_base": f"US$ {p['orcamento_base']:,.2f}",
            "contingencia_original": f"US$ {p['contingencia']:,.2f}",
            "contingencia_restante": f"US$ {p['contingencia_restante']:,.2f} ({_pct(p['contingencia_restante_pct'])})",
            "realizado_ac": f"US$ {p['ac']:,.2f}",
            "comprometido": f"US$ {p['comprometido']:,.2f}",
            "eac_estimado": f"US$ {p['eac_total']:,.2f}",
        },
        "evm": {
            "cpi": _num(p["cpi"]),
            "spi": _num(p["spi"]),
            "avanco_fisico": _pct(p["avanco_fisico"]),
            "avanco_planejado": _pct(p["avanco_planejado"]),
        },
        "achados_auditoria": p_achados,
        "marcos": marcos,
        "riscos_criticos_altos": [r for r in riscos if r["nivel"] in ("Crítico", "Alto")],
        "documentos_gate": docs,
    }
    return _dumps(ficha)


@tool("Filtrar e Buscar Projetos")
def filtrar_projetos(
    termo: str = "",
    unidade: str = "",
    tipo: str = "",
    fase: str = "",
    saude: str = "",
    cpi_max: float = 0.0,
    spi_max: float = 0.0,
    pm: str = "",
    ordenar_por: str = "",
    limite: int = 15,
) -> str:
    """Busca, filtra e ordena projetos por critérios combinados (unidade, tipo, fase, saúde, CPI, SPI, PM, termo ou ordenar_por: 'estouro', 'cpi', 'spi', 'capex')."""
    _, m, _ = _carregar_dados()
    df = m.copy()

    if termo.strip():
        df = df[_contains(df["nome"], termo) | _contains(df["codigo"], termo)]
    if unidade.strip():
        df = df[_contains(df["unidade"], unidade)]
    if tipo.strip():
        df = df[_contains(df["tipo"], tipo)]
    if fase.strip():
        df = df[_contains(df["fase"], fase)]
    if saude.strip():
        df = df[_contains(df["saude"], saude)]
    if cpi_max > 0:
        df = df[df["cpi"] <= cpi_max]
    if spi_max > 0:
        df = df[df["spi"] <= spi_max]
    if pm.strip():
        df = df[_contains(df["pm"], pm)]

    ord_key = (ordenar_por or "").strip().lower()
    if ord_key == "estouro":
        df = df.sort_values(by=["variacao_vs_orcamento_total", "orcamento_total"], ascending=[True, False])
    elif ord_key == "cpi":
        df = df.sort_values(by=["cpi", "pontuacao_risco"], ascending=[True, False], na_position="last")
    elif ord_key == "spi":
        df = df.sort_values(by=["spi", "pontuacao_risco"], ascending=[True, False], na_position="last")
    elif ord_key == "capex":
        df = df.sort_values(by=["orcamento_total", "pontuacao_risco"], ascending=[False, False])
    else:
        df = df.sort_values(by=["pontuacao_risco", "orcamento_total"], ascending=[False, False])

    total_encontrados = len(df)
    df = df.head(limite)

    resultado = []
    for _, p in df.iterrows():
        resultado.append({
            "codigo": p["codigo"],
            "nome": p["nome"],
            "unidade": p["unidade"],
            "tipo": p["tipo"],
            "fase": p["fase"],
            "pm": p["pm"],
            "saude": p["saude"],
            "orcamento_total_usd": f"US$ {p['orcamento_total']:,.0f}",
            "eac_total_usd": f"US$ {p['eac_total']:,.0f}",
            "variacao_vs_orcamento_total_usd": f"US$ {p['variacao_vs_orcamento_total']:,.0f}",
            "cpi": _num(p["cpi"]),
            "spi": _num(p["spi"]),
            "avanco_fisico": _pct(p["avanco_fisico"]),
            "achados": p["achados"],
        })

    resposta = {
        "total_encontrados": total_encontrados,
        "limite_retornado": limite,
        "projetos": resultado,
    }
    return _dumps(resposta)


@tool("Listar Riscos Críticos do Portfólio")
def listar_riscos_criticos(
    unidade: str = "",
    apenas_sem_dono: bool = False,
    apenas_sem_plano: bool = False,
    limite: int = 20,
) -> str:
    """Retorna os riscos de nível Crítico ou Alto abertos, com opções de filtrar por unidade, sem responsável ou sem plano."""
    port, m, _ = _carregar_dados()
    rk = port.riscos[(port.riscos["status"] == "Aberto") & port.riscos["nivel"].isin(["Crítico", "Alto"])].copy()
    rk = rk.merge(m[["id", "codigo", "nome", "unidade", "pm"]].rename(columns={"nome": "projeto_nome"}), left_on="projeto_id", right_on="id")

    if unidade.strip():
        rk = rk[_contains(rk["unidade"], unidade)]
    if apenas_sem_dono:
        rk = rk[rk["responsavel"].isna()]
    if apenas_sem_plano:
        rk = rk[rk["plano_resposta"].isna()]

    total = len(rk)
    rk = rk.head(limite)

    resultado = []
    for _, r in rk.iterrows():
        resultado.append({
            "codigo_projeto": r["codigo"],
            "projeto": r["projeto_nome"],
            "unidade": r["unidade"],
            "pm": r["pm"],
            "categoria": r["categoria"],
            "titulo": r["titulo"],
            "nivel": r["nivel"],
            "responsavel": r["responsavel"] if pd.notna(r["responsavel"]) else "SEM RESPONSÁVEL (ALERTA)",
            "plano_resposta": r["plano_resposta"] if pd.notna(r["plano_resposta"]) else "SEM PLANO (ALERTA)",
        })

    return _dumps({"total_encontrados": total, "riscos": resultado})


@tool("Consultar Desempenho de um Gerente de Projetos (PM)")
def consultar_pm(nome_pm: str) -> str:
    """Retorna o histórico, número de projetos, sobrecarga e indicadores dos projetos liderados por um PM específico."""
    if not nome_pm or not nome_pm.strip():
        return _dumps({"erro": "Informe o nome (ou parte do nome) do Gerente de Projeto (PM)."})

    _, m, _ = _carregar_dados()
    pms_encontrados = m[_contains(m["pm"], nome_pm)]
    if pms_encontrados.empty:
        return _dumps({"erro": f"Nenhum Gerente de Projeto (PM) encontrado com o nome '{nome_pm}'."})

    nome_exato = pms_encontrados.iloc[0]["pm"]
    outros = [n for n in pms_encontrados["pm"].drop_duplicates().tolist() if n != nome_exato]
    proj_pm = m[m["pm"] == nome_exato]

    cont_saude = {k: int(v) for k, v in proj_pm["saude"].value_counts().items()}

    projetos_lista = []
    for _, p in proj_pm.iterrows():
        projetos_lista.append({
            "codigo": p["codigo"],
            "nome": p["nome"],
            "unidade": p["unidade"],
            "fase": p["fase"],
            "saude": p["saude"],
            "cpi": _num(p["cpi"]),
            "spi": _num(p["spi"]),
            "orcamento_total_usd": f"US$ {p['orcamento_total']:,.0f}",
        })

    projetos_ativos = int(proj_pm["ativo"].sum())
    resposta = {
        "pm": nome_exato,
        "total_projetos": len(proj_pm),
        "projetos_ativos": projetos_ativos,
        "sobrecarregado": projetos_ativos > domain.LIMITE_PROJETOS_POR_PM,
        "saude_projetos": cont_saude,
        "projetos": projetos_lista,
    }
    if outros:
        resposta["outros_pms_encontrados"] = outros
    return _dumps(resposta)


@tool("Listar PMs Sobrecarregados")
def listar_pms_sobrecarregados() -> str:
    """Lista todos os Gerentes de Projeto (PMs) com carteira acima do limite de projetos ativos."""
    _, m, _ = _carregar_dados()
    ativos = m[m["ativo"]]
    carga = ativos.groupby("pm").agg(
        projetos_ativos=("id", "count"),
        capex_ativos=("orcamento_total", "sum"),
        unidade=("unidade", "first"),
    )
    sobre = carga[carga["projetos_ativos"] > domain.LIMITE_PROJETOS_POR_PM].sort_values(
        by=["projetos_ativos", "capex_ativos"], ascending=[False, False]
    )

    pms_lista = []
    for pm_nome, row in sobre.iterrows():
        proj_pm = m[m["pm"] == pm_nome]
        proj_ativos_df = ativos[ativos["pm"] == pm_nome]
        saude_cont = {k: int(v) for k, v in proj_ativos_df["saude"].value_counts().items()}
        pms_lista.append({
            "pm": pm_nome,
            "unidade": row["unidade"],
            "projetos_ativos": int(row["projetos_ativos"]),
            "total_projetos": int(len(proj_pm)),
            "capex_ativos_usd": f"US$ {row['capex_ativos']:,.0f}",
            "saude_projetos": saude_cont,
        })

    return _dumps({
        "limite_projetos_ativos": domain.LIMITE_PROJETOS_POR_PM,
        "total_pms_sobrecarregados": len(pms_lista),
        "pms": pms_lista,
    })

