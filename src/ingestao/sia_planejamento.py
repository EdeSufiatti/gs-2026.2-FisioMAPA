"""Planejamento local SIA: ausência, calendário e seleção explícita de arquivos.

Não acessa rede, configurações de ambiente ou banco de dados.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

import pandas as pd

from src.ingestao.sia_qualidade import (
    auditar_competencias,
    competencia_do_nome_sia,
    validar_competencia,
    validar_quantidade,
)


class SobreposicaoSIAError(ValueError):
    """Múltiplos arquivos não comprovam que suas produções podem ser somadas."""

    def __init__(self, alternativas: dict[str, tuple[str, ...]]) -> None:
        self.alternativas = alternativas
        super().__init__(
            f"Arquivos SIA com possível sobreposição: {alternativas}. "
            "É necessária escolha explícita e justificada de uma origem por competência; "
            "não há chave de microregistro validada para deduplicar arquivos."
        )


class IntegridadeTemporalSIAError(ValueError):
    def __init__(self, auditoria: dict) -> None:
        self.auditoria = auditoria
        super().__init__(f"Janela de competências SIA insuficiente ou com lacunas: {auditoria}")


@dataclass(frozen=True)
class PlanoArquivosSIA:
    arquivos: dict[str, str]
    alternativas: dict[str, tuple[str, ...]]
    auditoria_temporal: dict


def planejar_arquivos_sia(
    nomes: list[str],
    n_meses: int,
    *,
    arquivos_escolhidos: dict[str, str] | None = None,
    justificativa: str | None = None,
    competencias_processar: list[str] | None = None,
    justificativa_escopo: str | None = None,
    limite_arquivos: int | None = None,
) -> PlanoArquivosSIA:
    """Planeja as N competências disponíveis mais recentes sem executar I/O.

    A validação temporal identifica lacunas internas, não certifica completude
    oficial ou atualidade da listagem. Sufixos a/b não definem uma precedência.
    Um escopo explícito substitui a seleção das mais recentes, com até N meses;
    meses não contíguos solicitados não são declarados aptos ao treinamento.
    """
    if isinstance(n_meses, bool) or not isinstance(n_meses, int) or n_meses <= 0:
        raise ValueError("n_meses deve ser um inteiro positivo.")
    if limite_arquivos is not None and (
        isinstance(limite_arquivos, bool) or not isinstance(limite_arquivos, int)
        or limite_arquivos <= 0
    ):
        raise ValueError("limite_arquivos deve ser um inteiro positivo.")
    por_mes: dict[str, list[str]] = {}
    for nome in sorted(set(nomes)):
        competencia = competencia_do_nome_sia(nome)
        if not nome.upper().startswith("PAPR"):
            raise ValueError(f"Arquivo fora do recorte estadual PR: {nome!r}")
        por_mes.setdefault(competencia, []).append(nome)
    if competencias_processar is None:
        selecionadas = sorted(por_mes)[-n_meses:]
        auditoria = auditar_competencias(selecionadas)
        auditoria = {**auditoria, "solicitadas": n_meses, "disponiveis": len(selecionadas),
                     "escopo": "recentes"}
        if len(selecionadas) < n_meses or auditoria["lacunas"]:
            raise IntegridadeTemporalSIAError(auditoria)
    else:
        solicitadas = [validar_competencia(mes) for mes in competencias_processar]
        if not solicitadas or len(solicitadas) != len(set(solicitadas)):
            raise ValueError("Escopo explícito deve conter competências distintas e não vazias.")
        if len(solicitadas) > n_meses:
            raise ValueError("Escopo explícito excede o limite de competências n_meses.")
        if not isinstance(justificativa_escopo, str) or not justificativa_escopo.strip():
            raise ValueError("Escopo explícito exige justificativa.")
        disponiveis = sorted(set(solicitadas) & set(por_mes))
        auditoria = {**auditar_competencias(disponiveis, esperadas=solicitadas),
                     "solicitadas": len(solicitadas), "disponiveis": len(disponiveis),
                     "escopo": "explicito", "justificativa_escopo": justificativa_escopo.strip(),
                     "lacunas_calendario": auditar_competencias(disponiveis)["lacunas"]}
        if auditoria["lacunas"]:
            raise IntegridadeTemporalSIAError(auditoria)
        selecionadas = disponiveis
    if limite_arquivos is not None and len(selecionadas) > limite_arquivos:
        raise ValueError("Quantidade de arquivos planejados excede limite_arquivos; nenhum download autorizado.")
    auditoria.update({"arquivos_planejados": len(selecionadas), "limite_arquivos": limite_arquivos,
                      "atualidade_oficial": "nao_verificada", "apto_treinamento": "nao_avaliado"})
    fora_escopo = sorted(set(por_mes) - set(selecionadas))
    auditoria["competencias_fora_escopo"] = tuple(fora_escopo)
    auditoria["ambiguidades_fora_escopo"] = {
        mes: tuple(por_mes[mes]) for mes in fora_escopo if len(por_mes[mes]) > 1
    }

    escolhas = dict(arquivos_escolhidos or {})
    if set(escolhas) - set(selecionadas):
        raise ValueError("Escolha explícita contém competência fora da janela selecionada.")
    if escolhas and (not isinstance(justificativa, str) or not justificativa.strip()):
        raise ValueError("Escolha explícita de arquivos exige justificativa.")
    alternativas = {mes: tuple(por_mes[mes]) for mes in selecionadas}
    ambiguos = {mes: candidatos for mes, candidatos in alternativas.items()
                if len(candidatos) > 1 and mes not in escolhas}
    if ambiguos:
        raise SobreposicaoSIAError(ambiguos)
    arquivos = {}
    for mes, candidatos in alternativas.items():
        escolhido = escolhas.get(mes, candidatos[0])
        if escolhido not in candidatos:
            raise ValueError(f"Arquivo escolhido não pertence aos candidatos de {mes}.")
        arquivos[mes] = escolhido
    if escolhas:
        auditoria["justificativa_selecao"] = justificativa.strip()
    return PlanoArquivosSIA(arquivos, alternativas, auditoria)


def completar_grade_sia(
    agreg: pd.DataFrame, codigos7: list[int], ano_mes: str,
) -> pd.DataFrame:
    """Expõe ausências como NA; apenas quantidades observadas podem ser zero.

    Colunas de qualidade são auxiliares. O schema atual não permite persistir
    uma quantidade ausente; a persistência deve omitir explicitamente essas linhas.
    """
    ano_mes = validar_competencia(ano_mes)
    codigos = []
    for codigo in codigos7:
        if isinstance(codigo, bool) or not re.fullmatch(r"[1-9][0-9]{6}", str(codigo)):
            raise ValueError("Código IBGE deve conter sete dígitos.")
        codigos.append(int(codigo))
    if len(codigos) != len(set(codigos)):
        raise ValueError("Códigos IBGE duplicados na grade solicitada.")
    base = pd.DataFrame({"codigo_ibge": pd.Series(codigos, dtype="int64")})
    base["ano_mes"] = ano_mes
    if agreg.empty:
        out = base.copy()
        out["atendimentos"] = pd.Series(pd.NA, index=out.index, dtype="Int64")
        out["qualidade"] = "ausente"
        out["fonte"] = ""
        out["simulado"] = False
        for coluna in agreg.columns:
            if coluna not in out:
                out[coluna] = pd.NA
    else:
        obrigatorias = {"codigo_ibge", "ano_mes", "atendimentos", "fonte"}
        if not obrigatorias.issubset(agreg.columns):
            raise ValueError(f"Agregado SIA sem colunas: {sorted(obrigatorias - set(agreg.columns))}")
        observado = agreg.copy()
        if any(validar_competencia(mes) != ano_mes for mes in observado["ano_mes"]):
            raise ValueError("Agregado SIA contém competência divergente da grade.")
        if observado.duplicated(["codigo_ibge", "ano_mes"]).any():
            raise ValueError("Chave municipal/mensal duplicada; não somar agregados automaticamente.")
        for codigo in observado["codigo_ibge"]:
            if isinstance(codigo, bool) or not re.fullmatch(r"[1-9][0-9]{6}", str(codigo)):
                raise ValueError("Código IBGE observado inválido.")
        if "qualidade" in observado and not observado["qualidade"].eq("observado").all():
            raise ValueError("Agregado contém registros que não são observados válidos.")
        observado["atendimentos"] = pd.Series(
            [validar_quantidade(valor) for valor in observado["atendimentos"]],
            index=observado.index, dtype="Int64",
        )
        for fonte in observado["fonte"]:
            if not isinstance(fonte, str) or not fonte.strip() or len(fonte.encode("utf-8")) > 240:
                raise ValueError("Fonte SIA deve ser informada e caber em VARCHAR2(240), sem truncamento.")
        observado["codigo_ibge"] = observado["codigo_ibge"].astype(int)
        observado = observado[observado["codigo_ibge"].isin(codigos)]
        out = base.merge(observado, on=["codigo_ibge", "ano_mes"], how="left",
                         validate="one_to_one", indicator=True)
        out["qualidade"] = out.pop("_merge").eq("both").map({True: "observado", False: "ausente"})
        if "simulado" not in out:
            out["simulado"] = False
        else:
            out.loc[out["qualidade"].eq("ausente"), "simulado"] = False
    ausentes = out["qualidade"].eq("ausente")
    arquivo = agreg.attrs.get("arquivo", "nao_informado")
    out.loc[ausentes, "fonte"] = (
        f"SIA|arquivo={arquivo}|competencia={ano_mes}|qualidade=ausente|sem_registro_observado"
    )
    out["atendimentos"] = out["atendimentos"].astype("Int64")
    out.attrs = dict(agreg.attrs)
    out.attrs["qualidade_grade"] = {
        "observados": int((~ausentes).sum()), "ausentes": int(ausentes.sum()),
        "completude_oficial": "nao_verificada",
    }
    return out
