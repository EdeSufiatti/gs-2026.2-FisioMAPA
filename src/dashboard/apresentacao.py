"""Transformações de apresentação, sem banco ou inicialização do Streamlit."""
from __future__ import annotations

import pandas as pd


def preparar_ranking(visivel: pd.DataFrame) -> pd.DataFrame:
    """Copia o ranking e exibe a proporção de idosos como porcentagem.

    pct_idosos permanece entre 0 e 1 nos dados de origem e no índice. Somente
    esta cópia, destinada à tabela Streamlit, usa a escala de 0 a 100.
    Não preenche ausências, arredonda ou recalcula indicadores.
    """
    mostra = visivel[[
        "municipio", "uf", "mesorregiao", "indice_vazio", "prioridade",
        "demanda_obs_3m", "demanda_3m", "fisios_por_10k", "pct_idosos",
    ]].copy(deep=True)
    mostra["pct_idosos"] = mostra["pct_idosos"] * 100
    return mostra.rename(columns={
        "municipio": "Município",
        "uf": "UF",
        "mesorregiao": "Mesorregião",
        "indice_vazio": "Índice de vazio",
        "prioridade": "Prioridade",
        "demanda_obs_3m": "Demanda observada (3 meses completos)",
        "demanda_3m": "Demanda prevista (3 meses)",
        "fisios_por_10k": "Fisios / 10 mil hab.",
        "pct_idosos": "% idosos",
    })
