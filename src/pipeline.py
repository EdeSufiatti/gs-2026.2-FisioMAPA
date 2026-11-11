"""Pipeline oficial: APIs públicas → Oracle FIAP → treino → índice.

Uso, na raiz do repositório (com .env Oracle preenchido):
    python -m src.pipeline

Overnight Paraná (região a região, sem apagar SIA/município):
    set RECORTE=regioes
    python -m src.ingestao.overnight
"""
from __future__ import annotations

import json
import os
import sys

from src.ingestao import baixar
from src.tratamento import limpar
from src.modelo import treino
from src import indice


def executar() -> dict:
    # Atalho: python -m src.pipeline overnight
    if any(a.lower() in {"overnight", "regioes", "regiões"} for a in sys.argv[1:]):
        os.environ["RECORTE"] = "regioes"
        from src.ingestao.overnight import executar as overnight

        return overnight()

    ingestao = baixar.executar()
    painel = limpar.executar()
    metricas = treino.executar(painel)
    vazio = indice.executar()
    resumo = {
        "ingestao": ingestao,
        "municipios_painel": int(painel["codigo_ibge"].nunique()),
        "meses_painel": int(painel["ano_mes"].nunique()),
        "indice_linhas": int(len(vazio)),
        "metricas": metricas,
        "banco": "oracle.fiap.com.br",
        "ui": "python -m src.api.app  # + cd web && npm run dev → :5173",
    }
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    return resumo


if __name__ == "__main__":
    executar()
