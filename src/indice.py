"""Índice de vazio de reabilitação: lê previsões e cadastro no Oracle e grava o índice."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.db.persistencia import gravar_indice, ler_municipios, ler_predicoes, registrar_log


def _z(s: pd.Series) -> pd.Series:
    desvio = s.std(ddof=0)
    if desvio == 0 or np.isnan(desvio):
        return pd.Series(np.zeros(len(s)), index=s.index)
    return (s - s.mean()) / desvio


def executar() -> pd.DataFrame:
    pred = ler_predicoes()
    mun = ler_municipios()
    if pred.empty or mun.empty:
        raise RuntimeError("Oracle sem previsões ou municípios. Rode o pipeline completo.")

    demanda = (
        pred.groupby(["codigo_ibge", "municipio"], as_index=False)["previsto"]
        .sum()
        .rename(columns={"previsto": "demanda_3m"})
    )
    painel = demanda.merge(mun, on=["codigo_ibge", "municipio"], how="left")
    painel["demanda_por_10k"] = painel["demanda_3m"] / painel["populacao"].clip(lower=1) * 10000
    bruto = (
        _z(painel["demanda_por_10k"])
        - _z(painel["fisios_por_10k"].fillna(0))
        + 0.5 * _z(painel["pct_idosos"].fillna(0))
    )
    minimo, maximo = bruto.min(), bruto.max()
    if maximo == minimo:
        painel["indice_vazio"] = 50.0
    else:
        painel["indice_vazio"] = ((bruto - minimo) / (maximo - minimo) * 100).round(1)
    painel["prioridade"] = pd.cut(
        painel["indice_vazio"],
        bins=[-0.1, 33, 66, 100.1],
        labels=["baixa", "media", "alta"],
    )
    painel["simulado"] = False
    saida = painel[
        [
            "codigo_ibge", "municipio", "demanda_3m", "demanda_por_10k",
            "fisios_por_10k", "pct_idosos", "indice_vazio", "prioridade", "simulado",
        ]
    ].sort_values("indice_vazio", ascending=False)
    n = gravar_indice(saida)
    registrar_log("indice", "ok", n, "indice de vazio gravado no Oracle")
    return saida


if __name__ == "__main__":
    print(executar().head())
