"""Configuração de caminhos e variáveis de ambiente."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

RAIZ = Path(__file__).resolve().parents[1]


def _p(chave: str, padrao: str) -> Path:
    valor = os.getenv(chave, padrao)
    caminho = Path(valor)
    return caminho if caminho.is_absolute() else RAIZ / caminho


# Artefatos leves de modelo (métricas/joblib). Microdados DATASUS NÃO ficam no disco.
MODELS_DIR = _p("MODELS_DIR", "models")
SIA_MESES = int(os.getenv("SIA_MESES", "12"))


def garantir_pastas() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
