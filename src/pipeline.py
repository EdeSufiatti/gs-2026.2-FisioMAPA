"""Roda a PoC local: ingestão → limpeza → treino → índice.

Uso, na raiz do repositório:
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
    metricas = treino.executar()
    vazio = indice.executar()
    resumo = {
        "ingestao": ingestao,
        "painel": str(painel),
        "indice": str(vazio),
        "metricas": metricas,
        "dashboard": "streamlit run src/dashboard/app.py",
    }
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    return resumo


if __name__ == "__main__":
    executar()
