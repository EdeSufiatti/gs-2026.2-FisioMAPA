"""Exporta snapshot JSON do Oracle para hospedagem estática (S3/CloudFront)."""
from __future__ import annotations

import sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[1]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.api.dados import SNAPSHOT_PATH, exportar_snapshot


def main() -> None:
    destino = exportar_snapshot()
    print(f"Snapshot gravado em {destino}")
    print(f"Tamanho: {destino.stat().st_size / 1024:.1f} KB")
    print(f"Caminho padrão: {SNAPSHOT_PATH}")


if __name__ == "__main__":
    main()
