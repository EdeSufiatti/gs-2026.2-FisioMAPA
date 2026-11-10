"""Índice de vazio de reabilitação: demanda prevista x oferta x envelhecimento."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.caminhos import DATA_PROCESSED, garantir_pastas


def _z(s: pd.Series) -> pd.Series:
    desvio = s.std(ddof=0)
    if desvio == 0 or np.isnan(desvio):
        return pd.Series(np.zeros(len(s)), index=s.index)
    return (s - s.mean()) / desvio


def executar() -> Path:
    garantir_pastas()
    pred = pd.read_csv(DATA_PROCESSED / "predicoes.csv")
    mun = pd.read_csv(DATA_PROCESSED / "municipios.csv")
    demanda = (
        pred.groupby(["codigo_ibge", "municipio"], as_index=False)["previsto"]
        .sum()
        .rename(columns={"previsto": "demanda_3m"})
    )
    painel = demanda.merge(mun, on=["codigo_ibge", "municipio"], how="left")
    painel["demanda_por_10k"] = painel["demanda_3m"] / painel["populacao"] * 10000
    # Quanto maior a demanda e o envelhecimento, e menor a oferta, maior o vazio.
    bruto = _z(painel["demanda_por_10k"]) - _z(painel["fisios_por_10k"]) + 0.5 * _z(painel["pct_idosos"])
    # escala 0-100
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
    painel["simulado"] = True
    saida = DATA_PROCESSED / "indice_vazio.csv"
    painel.sort_values("indice_vazio", ascending=False).to_csv(saida, index=False)
    return saida


if __name__ == "__main__":
    print(executar())
