"""Pipeline oficial alinhado à EDA: CSV canônico → Oracle FIAP → treino → índice.

Uso, na raiz do repositório (com .env Oracle preenchido):
    .venv\\Scripts\\python.exe scripts/oracle/backup_reabmap.py
    .venv\\Scripts\\python.exe -m src.pipeline

Etapas (todas com conferência e log em REABMAP_INGESTAO_LOG):
    1. src.db.migrar_alinhamento_eda   ATENDIMENTOS nullable + STATUS_DADO
    2. src.ingestao.carga_eda          14.292 pares do CSV da EDA (SHA-256 fixado)
    3. src.modelo.treino_eda           protocolo do notebook 02 (acadêmico + operacional)
                                       e índice territorial experimental

O cadastro municipal (IBGE/CNES) não é recarregado aqui.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def _continuar_no_ambiente_da_eda() -> None:
    """O notebook 02 treina a LSTM. O Python do PATH pode não ter TensorFlow."""
    try:
        import tensorflow  # noqa: F401
        return
    except ModuleNotFoundError:
        pass
    venv = Path(__file__).resolve().parents[1] / ".venv" / "Scripts" / "python.exe"
    atual = Path(sys.executable).resolve()
    if not venv.is_file() or atual == venv.resolve():
        raise SystemExit(
            "TensorFlow não está neste interpretador. "
            "O protocolo da EDA precisa dele para a LSTM. "
            "Use .\\.venv\\Scripts\\python.exe -m src.pipeline"
        )
    concluido = subprocess.run([str(venv), "-m", "src.pipeline", *sys.argv[1:]], check=False)
    raise SystemExit(concluido.returncode)


def executar() -> dict:
    from src.db.migrar_alinhamento_eda import migrar
    from src.ingestao import carga_eda
    from src.modelo import treino_eda

    migracao = migrar()
    carga = carga_eda.executar(persistir=True)
    treino = treino_eda.executar(persistir=True)
    m = treino["metricas"]
    resumo = {
        "migracao": migracao["aplicados"],
        "carga": carga["validacao_pos_carga"],
        "academico": {k: (v["mae"], v["rmse"]) for k, v in m["academico"]["metricas"].items()},
        "publicado": m["modelo_principal"],
        "predicoes": treino["n_predicoes"],
        "indice": treino["n_indice"],
        "banco": "oracle.fiap.com.br",
        "ui": "python -m src.api.app  # + cd web && npm run dev → :5173",
    }
    print(json.dumps(resumo, ensure_ascii=False, indent=2, default=str))
    return resumo


if __name__ == "__main__":
    _continuar_no_ambiente_da_eda()
    executar()
