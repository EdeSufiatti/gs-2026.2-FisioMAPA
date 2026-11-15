"""Validação e planejamento SIA puros, sem acesso ao Oracle ou alteração de dados.

Uma linha representa uma quantidade observada de um município/competência.
Caminho LEGADO (microdados PAPR): grava só observações. Desde o alinhamento
com a EDA (2026-11-15) a série oficial vem de `src.ingestao.carga_eda`, que
grava ausências como ATENDIMENTOS NULL + STATUS_DADO; um histórico com NULL
bloqueia este planejamento (ValueError), em vez de ser sobrescrito.
Revisões são apresentadas para análise; este módulo não as executa.
"""
from __future__ import annotations

from numbers import Integral
import re

import pandas as pd

from src.ingestao.sia_qualidade import validar_competencia, validar_quantidade


COLUNAS_SIA = ["codigo_ibge", "ano_mes", "atendimentos", "fonte", "simulado"]
COLUNAS_PLANO = [
    "codigo_ibge", "ano_mes", "acao", "atendimentos_anterior",
    "atendimentos_proposto", "fonte_anterior", "fonte_proposta",
    "simulado_anterior", "simulado_proposto",
    "producao_alterada", "origem_alterada", "simulado_alterado",
]
ACOES_PENDENTES = {
    "revisado", "metadados_alterados", "classificacao_alterada",
    "historico_sem_coleta",
}


class RevisaoSIAPendenteError(RuntimeError):
    """Divergências encontradas: nenhuma linha do lote deve ser gravada."""

    def __init__(self, plano: pd.DataFrame):
        self.plano = plano.copy(deep=True)
        categorias = {
            acao: int((plano["acao"] == acao).sum())
            for acao in sorted(ACOES_PENDENTES)
            if (plano["acao"] == acao).any()
        }
        super().__init__(
            f"Pendências SIA por categoria: {categorias}; lote inteiro bloqueado. "
            "O plano distingue produção, origem, classificação e histórico sem coleta. "
            "Analise-o antes de autorizar qualquer atualização."
        )


def _codigo_ibge(valor) -> int:
    if isinstance(valor, bool):
        raise ValueError("Código IBGE deve conter 7 dígitos.")
    if isinstance(valor, Integral):
        texto = str(int(valor))
    elif isinstance(valor, str):
        texto = valor
    else:
        raise ValueError("Código IBGE deve ser inteiro ou texto com 7 dígitos.")
    if re.fullmatch(r"[1-9][0-9]{6}", texto) is None:
        raise ValueError("Código IBGE deve conter 7 dígitos.")
    return int(texto)


def _simulado(valor) -> bool:
    if isinstance(valor, (bool, Integral)) and valor in (0, 1):
        return bool(valor)
    raise ValueError("Flag simulado deve ser explícita: booleano ou inteiro 0/1.")


def _fonte(valor, *, permitir_ausente: bool = False) -> str | None:
    if permitir_ausente:
        if valor is None or (pd.api.types.is_scalar(valor) and pd.isna(valor)):
            return None
        if isinstance(valor, str):
            # O snapshot histórico é evidência: não limpar, truncar ou rejeitar
            # metadados antigos pelo limite aplicado a uma nova publicação.
            return valor
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("Fonte SIA deve ser texto não vazio com origem rastreável.")
    if len(valor.encode("utf-8")) > 240:
        raise ValueError("Fonte SIA excede VARCHAR2(240); não será truncada.")
    return valor


def _estrutura(df: pd.DataFrame) -> None:
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Dados SIA devem ser um DataFrame.")
    if not df.empty:
        faltantes = set(COLUNAS_SIA) - set(df.columns)
        if faltantes:
            raise ValueError(f"Colunas SIA obrigatórias ausentes: {sorted(faltantes)}")
        for competencia in df["ano_mes"]:
            validar_competencia(competencia)


def _snapshot_competencia(df: pd.DataFrame, ano_mes: str) -> list[dict]:
    """Valida o recorte preservando ausências como evidência para o plano."""
    validar_competencia(ano_mes)
    _estrutura(df)
    if df.empty:
        return []
    subset = df.loc[df["ano_mes"] == ano_mes]
    registros = []
    vistos = set()
    for rec in subset.to_dict("records"):
        codigo = _codigo_ibge(rec["codigo_ibge"])
        chave = (codigo, ano_mes)
        if chave in vistos:
            raise ValueError(f"Par município/competência duplicado: {codigo}/{ano_mes}.")
        vistos.add(chave)
        fonte = _fonte(rec["fonte"])
        simulado = _simulado(rec["simulado"])
        qualidade = rec.get("qualidade", "observado")
        if not isinstance(qualidade, str) or qualidade not in {"observado", "ausente"}:
            raise ValueError("Qualidade SIA inválida ou desconhecida; lote bloqueado.")
        if qualidade == "ausente":
            valor = rec["atendimentos"]
            if not pd.api.types.is_scalar(valor) or not pd.isna(valor):
                raise ValueError("Registro SIA ausente não pode conter quantidade.")
            quantidade = None
        else:
            quantidade = validar_quantidade(rec["atendimentos"])
        registros.append({
            "codigo_ibge": codigo, "ano_mes": ano_mes,
            "atendimentos": quantidade, "fonte": fonte, "simulado": simulado,
            "qualidade": qualidade,
        })
    return registros


def preparar_sia_competencia(df: pd.DataFrame, ano_mes: str) -> pd.DataFrame:
    """Retorna apenas observações persistíveis, sem somar nem converter ausências.

    Mantém as cinco colunas públicas. O planejamento deve receber o snapshot
    original, para também comparar ausências explícitas com o histórico.
    """
    registros = _snapshot_competencia(df, ano_mes)
    return pd.DataFrame(
        [rec for rec in registros if rec["qualidade"] == "observado"],
        columns=COLUNAS_SIA,
    )


def _existentes_competencia(
    df: pd.DataFrame, ano_mes: str, escopo: set[int],
) -> dict[int, dict]:
    _estrutura(df)
    existentes = {}
    if df.empty:
        return existentes
    for rec in df.loc[df["ano_mes"] == ano_mes].to_dict("records"):
        codigo = _codigo_ibge(rec["codigo_ibge"])
        if codigo not in escopo:
            continue
        if codigo in existentes:
            raise ValueError("Histórico SIA contém pares município/competência duplicados.")
        existentes[codigo] = {
            "atendimentos": validar_quantidade(rec["atendimentos"]),
            # O schema histórico permite fonte NULL; preservá-la evidencia a revisão.
            "fonte": _fonte(rec["fonte"], permitir_ausente=True),
            "simulado": _simulado(rec["simulado"]),
        }
    return existentes


def planejar_revisao_sia(
    candidatos: pd.DataFrame, existentes: pd.DataFrame, ano_mes: str,
    *, codigos_escopo=None,
) -> pd.DataFrame:
    """Compara snapshots e devolve valores anteriores/propostos, sem SQL ou mutação.

    Sem escopo explícito, compara apenas os municípios declarados no snapshot,
    inclusive suas ausências. Um snapshot vazio não presume cobertura estadual.
    Com ``codigos_escopo``, também relata históricos sem candidato nesse recorte.
    Nenhuma ação autoriza atualizar ou excluir. Mudanças de produção têm
    precedência na ação; flags preservam divergências simultâneas de metadados.
    """
    snapshot = _snapshot_competencia(candidatos, ano_mes)
    candidatos_por_codigo = {rec["codigo_ibge"]: rec for rec in snapshot}
    if codigos_escopo is None:
        escopo = set(candidatos_por_codigo)
    else:
        escopo = {_codigo_ibge(codigo) for codigo in codigos_escopo}
        if set(candidatos_por_codigo) - escopo:
            raise ValueError("Candidatos SIA fora do escopo municipal declarado.")
    anteriores = _existentes_competencia(existentes, ano_mes, escopo)
    linhas = []
    for codigo in sorted(set(candidatos_por_codigo) | set(anteriores)):
        rec = candidatos_por_codigo.get(codigo)
        anterior = anteriores.get(codigo)
        observado = rec is not None and rec["qualidade"] == "observado"
        producao_alterada = origem_alterada = simulado_alterado = False
        if not observado:
            acao = "historico_sem_coleta" if anterior is not None else "ausente"
            proposto = {
                "atendimentos": None,
                "fonte": rec["fonte"] if rec is not None else None,
                "simulado": rec["simulado"] if rec is not None else None,
            }
        else:
            proposto = rec
            if anterior is None:
                acao = "novo"
            else:
                producao_alterada = anterior["atendimentos"] != rec["atendimentos"]
                origem_alterada = anterior["fonte"] != rec["fonte"]
                simulado_alterado = anterior["simulado"] != rec["simulado"]
                if producao_alterada:
                    acao = "revisado"
                elif simulado_alterado:
                    acao = "classificacao_alterada"
                elif origem_alterada:
                    acao = "metadados_alterados"
                else:
                    acao = "inalterado"
        if anterior is None:
            anterior = {"atendimentos": None, "fonte": None, "simulado": None}
        linhas.append({
            "codigo_ibge": codigo, "ano_mes": ano_mes, "acao": acao,
            "atendimentos_anterior": anterior["atendimentos"],
            "atendimentos_proposto": proposto["atendimentos"],
            "fonte_anterior": anterior["fonte"], "fonte_proposta": proposto["fonte"],
            "simulado_anterior": anterior["simulado"], "simulado_proposto": proposto["simulado"],
            "producao_alterada": bool(producao_alterada),
            "origem_alterada": bool(origem_alterada),
            "simulado_alterado": bool(simulado_alterado),
        })
    return pd.DataFrame(linhas, columns=COLUNAS_PLANO, dtype=object)
