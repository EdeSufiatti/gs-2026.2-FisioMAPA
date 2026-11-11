"""Recorte territorial da ingestão.

RECORTE=sudoeste     → mesorregião Sudoeste Paranaense (IBGE 4107), 37 municípios
RECORTE=parana       → estado inteiro (UF 41), 399 municípios (uma tacada)
RECORTE=regioes      → Paraná inteiro, mesorregião por mesorregião (overnight)
RECORTE=brasil       → todos os municípios do Brasil

O arquivo DATASUS PAPR continua sendo estadual (não existe recorte FTP);
filtramos os códigos IBGE depois da agregação e gravamos só o recorte no Oracle.
"""
from __future__ import annotations

import os
from functools import lru_cache

import pandas as pd

# Mesorregião Sudoeste Paranaense (IBGE 4107) — 37 códigos oficiais.
# Não confundir com Sudeste Paranaense (IBGE 4109, 21 mun.) nem com a AMSOP (42 mun.).
CODIGOS_SUDOESTE: frozenset[int] = frozenset({
    4101002,  # Ampére
    4102604,  # Barracão
    4102752,  # Bela Vista da Caroba
    4103024,  # Boa Esperança do Iguaçu
    4103156,  # Bom Jesus do Sul
    4103222,  # Bom Sucesso do Sul
    4104501,  # Capanema
    4105409,  # Chopinzinho
    4106506,  # Coronel Vivida
    4106571,  # Cruzeiro do Iguaçu
    4107207,  # Dois Vizinhos
    4107405,  # Enéas Marques
    4107850,  # Flor da Serra do Sul
    4108403,  # Francisco Beltrão
    4111209,  # Itapejara d'Oeste
    4114351,  # Manfrinópolis
    4115309,  # Mariópolis
    4115408,  # Marmeleiro
    4116950,  # Nova Esperança do Sudoeste
    4117255,  # Nova Prata do Iguaçu
    4118501,  # Pato Branco
    4119004,  # Pérola d'Oeste
    4119251,  # Pinhal de São Bento
    4119806,  # Planalto
    4120358,  # Pranchita
    4121406,  # Realeza
    4121604,  # Renascença
    4122800,  # Salgado Filho
    4123006,  # Salto do Lontra
    4123808,  # Santa Izabel do Oeste
    4124400,  # Santo Antônio do Sudoeste
    4124806,  # São João
    4125209,  # São Jorge d'Oeste
    4126272,  # Saudade do Iguaçu
    4126652,  # Sulina
    4128609,  # Verê
    4128708,  # Vitorino
})

MESO_SUDOESTE_ID = 4107
TOTAL_MUNICIPIOS_PR = 399


def recorte_atual() -> str:
    valor = os.getenv("RECORTE", "sudoeste").strip().lower()
    if valor in {"brasil", "br", "nacional", "pais", "país"}:
        return "brasil"
    if valor in {"regioes", "regiões", "meso", "mesorregioes", "mesorregiões", "overnight"}:
        return "regioes"
    if valor in {"parana", "pr", "estado", "uf41", "399"}:
        return "parana"
    return "sudoeste"


def aplicar_recorte(cadastro: pd.DataFrame) -> pd.DataFrame:
    modo = recorte_atual()
    if modo in {"parana", "brasil", "regioes"}:
        return cadastro.copy()
    return cadastro[cadastro["codigo_ibge"].isin(CODIGOS_SUDOESTE)].copy().reset_index(drop=True)


def n_municipios_esperado() -> int:
    modo = recorte_atual()
    if modo == "brasil":
        return 5571
    if modo in {"parana", "regioes"}:
        return TOTAL_MUNICIPIOS_PR
    return len(CODIGOS_SUDOESTE)


def descricao_recorte() -> str:
    modo = recorte_atual()
    if modo == "brasil":
        return "Brasil inteiro (todos os municípios)"
    if modo == "regioes":
        return (
            f"Paraná por mesorregiões (UF 41 / {TOTAL_MUNICIPIOS_PR} municípios, "
            "região a região)"
        )
    if modo == "parana":
        return f"Paraná inteiro (UF 41 / {TOTAL_MUNICIPIOS_PR} municípios)"
    return f"Sudoeste Paranaense (IBGE 4107 / {len(CODIGOS_SUDOESTE)} municípios)"


def _ibge_json(url: str):
    """GET JSON do IBGE (aceita gzip)."""
    import gzip
    import json
    import urllib.request

    ua = "ReabMap-FIAP/1.0 (projeto academico)"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": ua,
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        corpo = resp.read()
    if corpo[:2] == b"\x1f\x8b":
        corpo = gzip.decompress(corpo)
    return json.loads(corpo)


@lru_cache(maxsize=1)
def mesorregioes_pr() -> list[dict]:
    """Lista mesorregiões do PR via IBGE (id, nome, códigos IBGE dos municípios).

    Ordem: demais regiões primeiro; Sudoeste (4107) por último — já costuma
    estar no Oracle e só completa o que faltar.
    """
    mesos = _ibge_json(
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/mesorregioes"
    )

    saida: list[dict] = []
    for meso in mesos:
        mid = int(meso["id"])
        munics = _ibge_json(
            f"https://servicodados.ibge.gov.br/api/v1/localidades/mesorregioes/{mid}/municipios"
        )
        codigos = sorted(int(m["id"]) for m in munics)
        saida.append({
            "id": mid,
            "nome": str(meso["nome"]),
            "codigos": codigos,
            "n": len(codigos),
        })

    total = sum(r["n"] for r in saida)
    if total != TOTAL_MUNICIPIOS_PR:
        raise RuntimeError(
            f"Mesorregiões IBGE somam {total} municípios; esperado {TOTAL_MUNICIPIOS_PR}."
        )

    # Restantes primeiro; Sudoeste por último (já carregado na PoC).
    restantes = [r for r in saida if r["id"] != MESO_SUDOESTE_ID]
    sudoeste = [r for r in saida if r["id"] == MESO_SUDOESTE_ID]
    restantes.sort(key=lambda r: r["nome"])
    return restantes + sudoeste


def cobertos_ate(regiao_idx: int) -> int:
    """Municípios das regiões 0..regiao_idx (inclusive) na ordem de mesorregioes_pr()."""
    regs = mesorregioes_pr()
    return sum(r["n"] for r in regs[: max(0, regiao_idx) + 1])
