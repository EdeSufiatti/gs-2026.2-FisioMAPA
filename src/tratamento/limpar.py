"""Monta o painel analítico a partir do Oracle (sem CSV)."""
from __future__ import annotations

import pandas as pd

from src.db.persistencia import ler_painel, registrar_log
from src.ingestao.recorte import descricao_recorte, n_municipios_esperado


def executar() -> pd.DataFrame:
    painel = ler_painel()
    if painel.empty:
        raise RuntimeError(
            "Oracle sem dados SIA/município. Rode `python -m src.ingestao.baixar` primeiro."
        )
    esperado = n_municipios_esperado()
    n = int(painel["codigo_ibge"].nunique())
    if n < esperado:
        # Permite painel parcial enquanto a ingestão ainda corre, mas avisa.
        print(
            f"Aviso: painel com {n} municípios; recorte atual espera {esperado} ({descricao_recorte()}).",
            flush=True,
        )
    if bool(painel["simulado"].any()):
        raise RuntimeError("Há linhas simuladas no Oracle. Esta PoC exige dados oficiais.")

    painel["ano_mes"] = pd.to_datetime(painel["ano_mes"]).dt.to_period("M").astype(str)
    painel["atendimentos"] = (
        pd.to_numeric(painel["atendimentos"], errors="coerce").fillna(0).clip(lower=0).astype(int)
    )
    painel = painel.sort_values(["codigo_ibge", "ano_mes"]).reset_index(drop=True)
    registrar_log("tratamento", "ok", len(painel), descricao_recorte())
    return painel


if __name__ == "__main__":
    df = executar()
    print(df.shape, df["codigo_ibge"].nunique(), df["ano_mes"].nunique())
