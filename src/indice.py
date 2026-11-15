"""Índice relativo de pressão potencial: cálculo auditável e persistência separada.

`calcular_indice` é puro: não lê Oracle, não escreve arquivos, não altera os
DataFrames de entrada. `executar` é o adaptador operacional e, por padrão,
**GRAVA** o índice no Oracle. Para testes, usar DataFrames explícitos com
`persistir=False`.

O nome histórico `indice_vazio` é mantido por compatibilidade com Oracle/API,
mas não constitui evidência de demanda reprimida ou vazio assistencial clínico.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from numbers import Integral, Real

import numpy as np
import pandas as pd

from src.ingestao.sia_qualidade import validar_competencia
from src.tratamento.painel import ATRIBUTOS_MUNICIPAIS, preparar_painel

HORIZONTE_INDICE = 3
CAMPOS_INDICE = (
    "codigo_ibge", "municipio", "demanda_3m", "demanda_por_10k",
    "fisios_por_10k", "pct_idosos", "indice_vazio", "prioridade", "simulado",
)


class IndiceInvalidoError(ValueError):
    """Erro local sem vazamento de dados de acesso ao banco."""


def _z(s: pd.Series) -> pd.Series:
    """Z-score populacional; série constante resulta em zero, sem NaN."""
    serie = pd.Series(s, dtype=float)
    if serie.empty or not np.isfinite(serie.to_numpy()).all():
        raise IndiceInvalidoError("Indicador não numérico ou não finito.")
    desvio = serie.std(ddof=0)
    if desvio == 0 or not np.isfinite(desvio):
        return pd.Series(np.zeros(len(serie)), index=serie.index)
    return (serie - serie.mean()) / desvio


def _codigo(valor) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (Integral, str)):
        raise IndiceInvalidoError("Código IBGE inválido.")
    texto = str(valor)
    if len(texto) != 7 or not texto.isdigit() or texto[0] == "0":
        raise IndiceInvalidoError("Código IBGE inválido.")
    codigo = int(texto)
    if not 4100000 <= codigo <= 4199999:
        raise IndiceInvalidoError("Código IBGE fora do Paraná (UF 41).")
    return codigo


def _numero(valor, campo: str, *, inteiro: bool = False, minimo: int | None = None) -> Decimal:
    if isinstance(valor, bool) or not isinstance(valor, (Integral, Real, Decimal)):
        raise IndiceInvalidoError(f"{campo}: número ausente ou inválido.")
    try:
        numero = Decimal(str(valor))
    except InvalidOperation as exc:
        raise IndiceInvalidoError(f"{campo}: número inválido.") from exc
    if not numero.is_finite() or (minimo is not None and numero < minimo) or (
        inteiro and numero != numero.to_integral_value()
    ):
        raise IndiceInvalidoError(f"{campo}: valor fora do domínio.")
    return numero


def _tabela(df: pd.DataFrame, nome: str, colunas: set[str]) -> pd.DataFrame:
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise IndiceInvalidoError(f"{nome}: tabela ausente ou vazia.")
    if df.columns.duplicated().any() or not colunas.issubset(df.columns):
        raise IndiceInvalidoError(f"{nome}: colunas ausentes ou duplicadas.")
    return df


def _sem_simulacao(valor, nome: str) -> None:
    if not isinstance(valor, (bool, Integral)) or valor != 0:
        raise IndiceInvalidoError(f"{nome}: registro simulado ou flag inválida.")


def calcular_indice(
    predicoes: pd.DataFrame,
    municipios: pd.DataFrame,
    painel: pd.DataFrame,
    *,
    codigos_esperados=None,
    competencias_esperadas=None,
    minimo_municipios: int | None = None,
) -> pd.DataFrame:
    """Calcula um índice comparativo somente quando as fontes são consistentes.

    Exige uma previsão para cada um dos 3 meses imediatamente após o último
    mês observado, em todos os municípios validados. Não fabrica zeros e não
    confunde volume de produção SIA prevista com necessidade clínica não atendida.
    Se não for fornecido catálogo oficial, a contagem mínima não o substitui.
    """
    historico = preparar_painel(
        painel, codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios,
    )
    catalogo = historico.drop_duplicates("codigo_ibge").set_index("codigo_ibge")
    codigos = set(int(c) for c in catalogo.index)
    meses = sorted(historico["ano_mes"].unique().tolist())
    ult_mes = pd.Period(meses[-1], freq="M")
    futuros = tuple(str(m) for m in pd.period_range(
        ult_mes + 1, periods=HORIZONTE_INDICE, freq="M",
    ))

    _tabela(municipios, "cadastro", {
        "codigo_ibge", "municipio", "simulado", *ATRIBUTOS_MUNICIPAIS,
    })
    cadastro = {}
    for linha in municipios.to_dict("records"):
        codigo = _codigo(linha["codigo_ibge"])
        if codigo in cadastro:
            raise IndiceInvalidoError("Cadastro municipal duplicado.")
        if codigo not in codigos:
            raise IndiceInvalidoError("Cadastro com município fora do painel validado.")
        _sem_simulacao(linha["simulado"], "cadastro")
        ref = catalogo.loc[codigo]
        if linha["municipio"] != ref["municipio"]:
            raise IndiceInvalidoError("Nome municipal divergente entre cadastro e SIA.")
        for campo in ATRIBUTOS_MUNICIPAIS:
            n = _numero(linha[campo], campo)
            if n != _numero(ref[campo], campo):
                raise IndiceInvalidoError(f"{campo}: cadastro divergente do painel.")
        populacao = _numero(linha["populacao"], "populacao", inteiro=True, minimo=1)
        _numero(linha["fisioterapeutas"], "fisioterapeutas", inteiro=True)
        _numero(linha["pct_idosos"], "pct_idosos")
        cadastro[codigo] = (linha["municipio"], populacao, linha)
    if set(cadastro) != codigos:
        raise IndiceInvalidoError("Cadastro municipal incompleto para o painel.")

    _tabela(predicoes, "previsões", {
        "codigo_ibge", "municipio", "ano_mes", "previsto", "simulado",
    })
    valores = {}
    for linha in predicoes.to_dict("records"):
        codigo = _codigo(linha["codigo_ibge"])
        if codigo not in cadastro:
            raise IndiceInvalidoError("Previsão com município ausente do cadastro.")
        if linha["municipio"] != cadastro[codigo][0]:
            raise IndiceInvalidoError("Previsão com nome municipal divergente.")
        _sem_simulacao(linha["simulado"], "previsão")
        try:
            mes = validar_competencia(linha["ano_mes"])
        except (ValueError, TypeError) as exc:
            raise IndiceInvalidoError("Competência prevista inválida.") from exc
        if mes not in futuros:
            raise IndiceInvalidoError("Previsão fora do horizonte futuro de 3 meses.")
        chave = (codigo, mes)
        if chave in valores:
            raise IndiceInvalidoError("Previsão municipal/competência duplicada.")
        valores[chave] = _numero(linha["previsto"], "previsto", minimo=0)
        if "previsto_baseline" in linha and not pd.isna(linha["previsto_baseline"]):
            _numero(linha["previsto_baseline"], "previsto_baseline", minimo=0)
    esperadas = {(codigo, mes) for codigo in codigos for mes in futuros}
    if set(valores) != esperadas:
        raise IndiceInvalidoError("Previsões incompletas para os 3 meses futuros.")

    linhas = []
    for codigo in sorted(codigos):
        nome, populacao, cadastro_mun = cadastro[codigo]
        demanda = sum((valores[(codigo, mes)] for mes in futuros), Decimal(0))
        taxa_demanda = demanda * Decimal(10000) / populacao
        linhas.append({
            "codigo_ibge": codigo,
            "municipio": nome,
            "demanda_3m": float(demanda),
            "demanda_por_10k": float(taxa_demanda),
            "fisios_por_10k": float(_numero(cadastro_mun["fisios_por_10k"], "fisios_por_10k")),
            "pct_idosos": float(_numero(cadastro_mun["pct_idosos"], "pct_idosos")),
            "simulado": False,
        })
    saida = pd.DataFrame(linhas)
    if not np.isfinite(saida[["demanda_3m", "demanda_por_10k", "fisios_por_10k", "pct_idosos"]].to_numpy()).all():
        raise IndiceInvalidoError("Indicadores não finitos após cálculo.")
    bruto = (
        _z(saida["demanda_por_10k"])
        - _z(saida["fisios_por_10k"])
        + 0.5 * _z(saida["pct_idosos"])
    )
    minimo, maximo = float(bruto.min()), float(bruto.max())
    if maximo == minimo:
        saida["indice_vazio"] = 50.0
    else:
        saida["indice_vazio"] = ((bruto - minimo) / (maximo - minimo) * 100).round(1)
    saida["prioridade"] = pd.cut(
        saida["indice_vazio"], bins=[-0.1, 33, 66, 100.1],
        labels=["baixa", "media", "alta"],
    ).astype(str)
    saida = saida.loc[:, list(CAMPOS_INDICE)].sort_values(
        ["indice_vazio", "codigo_ibge"], ascending=[False, True],
    ).reset_index(drop=True)
    saida.attrs["auditoria_indice"] = {
        "metodologia": "indice-relativo-v1",
        "municipios": len(codigos),
        "ultimo_mes_observado": meses[-1],
        "meses_previstos": futuros,
        "horizonte": HORIZONTE_INDICE,
        "procedencia_oficial": "nao_verificada",
        "conceito": "pressao_potencial_relativa_nao_vazio_assistencial_clinico",
        "escala": "minmax_relativa_a_rodada",
        "pesos": {"demanda": 1.0, "oferta": -1.0, "idosos": 0.5},
    }
    return saida


def calcular_indice_operacional(
    predicoes: pd.DataFrame, municipios: pd.DataFrame, *, meses_previstos,
) -> pd.DataFrame:
    """Índice EXPERIMENTAL só para municípios com previsão válida nos 3 meses.

    Alinhado à EDA: municípios sem janela completa não recebem previsão nem
    índice (nada de zero imputado). Mesma fórmula de ``calcular_indice``:
    z(previstos/10 mil hab.) − z(fisioterapeutas CNES/10 mil hab.) + 0,5·z(% idosos),
    reescalado min–max para 0–100 *dentro desta rodada*. É uma ordenação relativa
    para exploração, não classificação clínica nem medida validada de necessidade.
    """
    futuros = tuple(str(m) for m in meses_previstos)
    if len(futuros) != HORIZONTE_INDICE:
        raise IndiceInvalidoError("Informe exatamente 3 meses previstos.")
    _tabela(predicoes, "previsões", {"codigo_ibge", "municipio", "ano_mes", "previsto", "simulado"})
    _tabela(municipios, "cadastro", {"codigo_ibge", "municipio", "simulado", *ATRIBUTOS_MUNICIPAIS})
    cadastro = {}
    for linha in municipios.to_dict("records"):
        try:
            codigo = _codigo(linha["codigo_ibge"])
        except IndiceInvalidoError:
            continue  # catálogo nacional: fora do PR não participa
        cadastro[codigo] = linha
    valores: dict[tuple[int, str], Decimal] = {}
    for linha in predicoes.to_dict("records"):
        codigo = _codigo(linha["codigo_ibge"])
        if codigo not in cadastro:
            raise IndiceInvalidoError("Previsão com município ausente do cadastro.")
        _sem_simulacao(linha["simulado"], "previsão")
        mes = validar_competencia(linha["ano_mes"])
        if mes not in futuros or (codigo, mes) in valores:
            raise IndiceInvalidoError("Previsão fora do horizonte ou duplicada.")
        valores[(codigo, mes)] = _numero(linha["previsto"], "previsto", minimo=0)
    codigos = sorted({c for c, _ in valores})
    if any((c, m) not in valores for c in codigos for m in futuros):
        raise IndiceInvalidoError("Município com previsão incompleta para os 3 meses.")
    linhas = []
    for codigo in codigos:
        cad = cadastro[codigo]
        _sem_simulacao(cad["simulado"], "cadastro")
        populacao = _numero(cad["populacao"], "populacao", inteiro=True, minimo=1)
        demanda = sum((valores[(codigo, m)] for m in futuros), Decimal(0))
        linhas.append({
            "codigo_ibge": codigo, "municipio": cad["municipio"],
            "demanda_3m": float(demanda),
            "demanda_por_10k": float(demanda * Decimal(10000) / populacao),
            "fisios_por_10k": float(_numero(cad["fisios_por_10k"], "fisios_por_10k")),
            "pct_idosos": float(_numero(cad["pct_idosos"], "pct_idosos")),
            "simulado": False,
        })
    saida = pd.DataFrame(linhas)
    bruto = _z(saida["demanda_por_10k"]) - _z(saida["fisios_por_10k"]) + 0.5 * _z(saida["pct_idosos"])
    minimo, maximo = float(bruto.min()), float(bruto.max())
    saida["indice_vazio"] = 50.0 if maximo == minimo else ((bruto - minimo) / (maximo - minimo) * 100).round(1)
    saida["prioridade"] = pd.cut(saida["indice_vazio"], bins=[-0.1, 33, 66, 100.1],
                                 labels=["baixa", "media", "alta"]).astype(str)
    saida = saida.loc[:, list(CAMPOS_INDICE)].sort_values(
        ["indice_vazio", "codigo_ibge"], ascending=[False, True]).reset_index(drop=True)
    saida.attrs["auditoria_indice"] = {
        "metodologia": "indice-relativo-v1 (experimental)",
        "municipios": len(codigos), "meses_previstos": list(futuros),
        "conceito": "ordenacao_relativa_exploratoria_nao_clinica_nao_validada",
        "escala": "minmax_relativa_a_rodada",
        "pesos": {"previstos_por_10k": 1.0, "fisioterapeutas_cnes_por_10k": -1.0, "pct_idosos": 0.5},
        "municipios_sem_indice": "sem previsão válida (série incompleta) — não imputado",
    }
    return saida


def executar(
    predicoes: pd.DataFrame | None = None,
    municipios: pd.DataFrame | None = None,
    painel: pd.DataFrame | None = None,
    *,
    persistir: bool = True,
    codigos_esperados=None,
    competencias_esperadas=None,
    minimo_municipios: int | None = None,
) -> pd.DataFrame:
    """Adaptador operacional: sem argumentos acessa e escreve Oracle.

    Teste seguro: os 3 DataFrames injetados + `persistir=False`.
    Não permite persistir dados injetados, mesmo que o usuário omita o flag.
    """
    fontes = (predicoes, municipios, painel)
    if any(df is not None for df in fontes):
        if not all(df is not None for df in fontes):
            raise ValueError("Informe os três DataFrames para teste local.")
        if persistir:
            raise ValueError("Não é permitido persistir DataFrames injetados.")
    elif not persistir:
        raise ValueError("Modo local exige as três fontes injetadas; Oracle não será lido.")
    else:
        from src.db.persistencia import ler_municipios, ler_painel, ler_predicoes
        predicoes = ler_predicoes(preservar_flags=True)
        municipios = ler_municipios(preservar_flags=True)
        painel = ler_painel()

    if codigos_esperados is None and minimo_municipios is None:
        from src.ingestao.recorte import CODIGOS_SUDOESTE, n_municipios_esperado, recorte_atual
        minimo_municipios = n_municipios_esperado()
        if recorte_atual() == "sudoeste":
            codigos_esperados = CODIGOS_SUDOESTE
    saida = calcular_indice(
        predicoes, municipios, painel,
        codigos_esperados=codigos_esperados,
        competencias_esperadas=competencias_esperadas,
        minimo_municipios=minimo_municipios,
    )
    if persistir:
        from src.db.persistencia import gravar_indice, registrar_log
        n = gravar_indice(saida)
        registrar_log("indice", "ok", n, "indice relativo validado e gravado no Oracle")
    return saida


if __name__ == "__main__":
    # Executar diretamente NÃO é modo de teste e faz operações no Oracle.
    print(executar().head())
