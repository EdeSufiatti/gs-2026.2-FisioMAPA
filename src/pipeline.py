"""Pipeline oficial alinhado à EDA: CSV canônico → Oracle FIAP → treino → índice.

Uso, na raiz do repositório (com .env Oracle preenchido):
    python scripts/oracle/backup_reabmap.py      # 1) backup antes de qualquer recarga
    python -m src.pipeline                       # 2) migração + carga + treino + índice

Etapas (todas com conferência e log em REABMAP_INGESTAO_LOG):
    1. src.db.migrar_alinhamento_eda   ATENDIMENTOS nullable + STATUS_DADO
    2. src.ingestao.carga_eda          14.292 pares do CSV da EDA (SHA-256 fixado)
    3. src.modelo.treino_eda           protocolo do notebook 02 (acadêmico + operacional)
                                       e índice territorial experimental

O cadastro municipal (IBGE/CNES) não é recarregado aqui. Para atualizá-lo, o
caminho legado de microdados continua disponível:  python -m src.pipeline legado
(ele NÃO é a fonte da série SIA da aplicação desde 2026-11-15).
"""
from __future__ import annotations

import json
import os
import sys


def executar_legado() -> dict:
    from src.ingestao import baixar
    from src.tratamento import limpar
    from src.modelo import treino
    from src import indice

    if any(a.lower() in {"overnight", "regioes", "regiões"} for a in sys.argv[1:]):
        os.environ["RECORTE"] = "regioes"
        from src.ingestao.overnight import executar as overnight

        return overnight()
    ingestao = baixar.executar()
    painel = limpar.executar()
    metricas = treino.executar(painel)
    vazio = indice.executar()
    return {"ingestao": ingestao, "indice_linhas": int(len(vazio)), "metricas": metricas}


def executar() -> dict:
    if any(a.lower() in {"legado", "overnight", "regioes", "regiões"} for a in sys.argv[1:]):
        return executar_legado()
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
    executar()
