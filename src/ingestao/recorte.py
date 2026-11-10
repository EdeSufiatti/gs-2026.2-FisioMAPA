"""Recorte territorial da ingestão.

RECORTE=sudoeste  → mesorregião Sudoeste Paranaense (IBGE 4107), 37 municípios
RECORTE=parana    → estado inteiro (UF 41), 399 municípios

O arquivo DATASUS PAPR continua sendo estadual (não existe recorte FTP);
filtramos os códigos IBGE depois da agregação e gravamos só o recorte no Oracle.
"""
from __future__ import annotations

import os

import pandas as pd

# Mesorregião Sudoeste Paranaense (IBGE 4107) — códigos oficiais.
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


def recorte_atual() -> str:
    valor = os.getenv("RECORTE", "sudoeste").strip().lower()
    if valor in {"parana", "pr", "estado", "uf41", "399"}:
        return "parana"
    return "sudoeste"


def aplicar_recorte(cadastro: pd.DataFrame) -> pd.DataFrame:
    modo = recorte_atual()
    if modo == "parana":
        return cadastro.copy()
    return cadastro[cadastro["codigo_ibge"].isin(CODIGOS_SUDOESTE)].copy().reset_index(drop=True)


def n_municipios_esperado() -> int:
    return 399 if recorte_atual() == "parana" else len(CODIGOS_SUDOESTE)


def descricao_recorte() -> str:
    if recorte_atual() == "parana":
        return "Paraná inteiro (UF 41 / 399 municípios)"
    return f"Sudoeste Paranaense (IBGE 4107 / {len(CODIGOS_SUDOESTE)} municípios)"
