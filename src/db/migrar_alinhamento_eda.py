"""Migração idempotente do schema para o contrato da EDA (2026-11-15).

Uso (após backup):  python -m src.db.migrar_alinhamento_eda
Aplica apenas o que falta, conforme o catálogo USER_TAB_COLUMNS/USER_CONSTRAINTS.
SQL equivalente documentado em scripts/oracle/04_migrar_alinhamento_eda.sql.
"""
from __future__ import annotations

import json

from src.db.conexao import conectar

CHECK_STATUS = (
    "ALTER TABLE reabmap_sia_mensal ADD CONSTRAINT ck_reabmap_sia_status CHECK ("
    "(status_dado = 'observado' AND atendimentos IS NOT NULL AND atendimentos >= 0) "
    "OR (status_dado = 'sem_valor_exibido_tabnet' AND atendimentos IS NULL))"
)
COMENTARIOS = [
    "COMMENT ON TABLE reabmap_sia_mensal IS 'Procedimentos de fisioterapia (SIGTAP 0302) aprovados no SIA/SUS por município de residência e mês de processamento (AAAA-MM). Base canônica da EDA (TabNet). Não equivale a pacientes nem a demanda.'",
    "COMMENT ON COLUMN reabmap_sia_mensal.atendimentos IS 'Quantidade aprovada (procedimentos). NULL quando a fonte não exibiu valor (STATUS_DADO=sem_valor_exibido_tabnet); nunca imputado como zero.'",
    "COMMENT ON COLUMN reabmap_sia_mensal.status_dado IS 'observado | sem_valor_exibido_tabnet (mesmo vocabulário do CSV da EDA).'",
    "COMMENT ON TABLE reabmap_predicao IS 'Previsão operacional de procedimentos aprovados (protocolo do notebook 02) para ago–out/2026, só para municípios elegíveis (janelas completas, sem imputação).'",
    "COMMENT ON COLUMN reabmap_predicao.previsto IS 'Previsão do modelo publicado: menor MAE no teste acadêmico (média móvel de 3 meses).'",
    "COMMENT ON COLUMN reabmap_predicao.previsto_baseline IS 'Previsão Ridge(alpha=1) com o mesmo protocolo.'",
    "COMMENT ON COLUMN reabmap_predicao.previsto_lstm IS 'Previsão LSTM(16)+Dense(3) com o mesmo protocolo.'",
    "COMMENT ON COLUMN reabmap_predicao.modelo_principal IS 'Identificador do modelo que gerou PREVISTO.'",
    "COMMENT ON TABLE reabmap_indice IS 'Índice territorial EXPERIMENTAL (0-100, relativo à rodada) e faixa baixa/media/alta, só para municípios com previsão válida. Não é classificação clínica nem medida validada de necessidade assistencial.'",
]


def _colunas(cur, tabela: str) -> dict[str, str]:
    cur.execute(
        "SELECT column_name, nullable FROM user_tab_columns WHERE table_name = :1", [tabela]
    )
    return {r[0]: r[1] for r in cur.fetchall()}


def _constraint(cur, nome: str) -> bool:
    cur.execute("SELECT COUNT(*) FROM user_constraints WHERE constraint_name = :1", [nome])
    return int(cur.fetchone()[0]) > 0


def migrar() -> dict:
    aplicados: list[str] = []
    with conectar() as conn:
        with conn.cursor() as cur:
            sia = _colunas(cur, "REABMAP_SIA_MENSAL")
            if sia.get("ATENDIMENTOS") == "N":
                cur.execute("ALTER TABLE reabmap_sia_mensal MODIFY (atendimentos NULL)")
                aplicados.append("sia.atendimentos_nullable")
            if "STATUS_DADO" not in sia:
                cur.execute(
                    "ALTER TABLE reabmap_sia_mensal ADD (status_dado VARCHAR2(40) "
                    "DEFAULT 'observado' NOT NULL)"
                )
                aplicados.append("sia.status_dado")
            if not _constraint(cur, "CK_REABMAP_SIA_STATUS"):
                cur.execute(CHECK_STATUS)
                aplicados.append("sia.ck_status")
            pred = _colunas(cur, "REABMAP_PREDICAO")
            if "PREVISTO_LSTM" not in pred:
                cur.execute("ALTER TABLE reabmap_predicao ADD (previsto_lstm NUMBER(14,4))")
                aplicados.append("predicao.previsto_lstm")
            if "MODELO_PRINCIPAL" not in pred:
                cur.execute("ALTER TABLE reabmap_predicao ADD (modelo_principal VARCHAR2(40))")
                aplicados.append("predicao.modelo_principal")
            for sql in COMENTARIOS:
                cur.execute(sql)
            estado = {
                "sia": _colunas(cur, "REABMAP_SIA_MENSAL"),
                "predicao": sorted(_colunas(cur, "REABMAP_PREDICAO")),
                "ck_status": _constraint(cur, "CK_REABMAP_SIA_STATUS"),
            }
        conn.commit()
    return {"aplicados": aplicados, "estado": estado}


if __name__ == "__main__":
    print(json.dumps(migrar(), ensure_ascii=False, indent=2))
