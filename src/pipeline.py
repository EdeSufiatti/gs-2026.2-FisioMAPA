"""Pipeline oficial: APIs públicas → Oracle FIAP → treino → índice.

Uso, na raiz do repositório (com .env Oracle preenchido):
    python -m src.pipeline
"""
from __future__ import annotations

import json

from src.ingestao import baixar
from src.tratamento import limpar
from src.modelo import treino
from src import indice


def executar() -> dict:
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
        "dashboard": "streamlit run src/dashboard/app.py",
    }
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    return resumo


if __name__ == "__main__":
    executar()
