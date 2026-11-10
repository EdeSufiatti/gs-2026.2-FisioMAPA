"""Limpa e cruza série + cadastro. Esta função é a mesma que vai para a Lambda de tratamento."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.caminhos import DATA_PROCESSED, DATA_RAW, garantir_pastas

COLUNAS_SERIE = {"codigo_ibge", "municipio", "ano_mes", "atendimentos"}
COLUNAS_CAD = {"codigo_ibge", "municipio", "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas"}


def _ler(caminho: Path, obrigatorias: set[str]) -> pd.DataFrame:
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    df = pd.read_csv(caminho)
    faltando = obrigatorias - set(df.columns)
    if faltando:
        raise ValueError(f"{caminho.name} sem colunas {sorted(faltando)}")
    if "simulado" not in df.columns:
        df["simulado"] = False
    return df


def executar() -> Path:
    garantir_pastas()
    serie = _ler(DATA_RAW / "sia_fisioterapia_mensal.csv", COLUNAS_SERIE)
    cadastro = _ler(DATA_RAW / "cnes_ibge_municipios.csv", COLUNAS_CAD)
    serie["ano_mes"] = pd.to_datetime(serie["ano_mes"]).dt.to_period("M").astype(str)
    serie["atendimentos"] = pd.to_numeric(serie["atendimentos"], errors="coerce")
    serie = serie.dropna(subset=["atendimentos", "codigo_ibge"]).copy()
    serie["atendimentos"] = serie["atendimentos"].clip(lower=0).astype(int)
    cadastro = cadastro.drop_duplicates("codigo_ibge")
    cadastro["fisios_por_10k"] = (cadastro["fisioterapeutas"] / cadastro["populacao"] * 10000).round(2)
    painel = serie.merge(
        cadastro.drop(columns=["municipio"], errors="ignore"),
        on="codigo_ibge",
        how="inner",
        suffixes=("", "_cad"),
    )
    painel["simulado"] = painel["simulado"].astype(bool) | painel.get("simulado_cad", False)
    painel = painel.sort_values(["codigo_ibge", "ano_mes"]).reset_index(drop=True)
    saida = DATA_PROCESSED / "painel_mensal.csv"
    painel.to_csv(saida, index=False)
    cadastro.to_csv(DATA_PROCESSED / "municipios.csv", index=False)
    return saida


if __name__ == "__main__":
    print(executar())
