"""Caminhos do projeto. Os mesmos nomes viram variáveis de ambiente na Lambda."""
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


DATA_RAW = _p("DATA_RAW", "data/raw")
DATA_PROCESSED = _p("DATA_PROCESSED", "data/processed")
DATA_SAMPLE = RAIZ / "data" / "sample"
MODELS_DIR = _p("MODELS_DIR", "models")
USAR_AMOSTRA = os.getenv("USAR_AMOSTRA", "true").strip().lower() in {"1", "true", "sim", "yes"}


def garantir_pastas() -> None:
    for pasta in (DATA_RAW, DATA_PROCESSED, MODELS_DIR):
        pasta.mkdir(parents=True, exist_ok=True)
