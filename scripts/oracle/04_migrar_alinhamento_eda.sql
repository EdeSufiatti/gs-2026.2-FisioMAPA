-- =============================================================================
-- FisioMAPA — migração do alinhamento EDA (2026-11-15)
-- Executada pelo projeto com:  python -m src.db.migrar_alinhamento_eda
-- (o módulo Python aplica cada passo só se ainda for necessário).
-- Pré-requisito: backup com  python scripts/oracle/backup_reabmap.py
-- =============================================================================

-- 1) Série SIA: ausência da fonte passa a ser NULL + STATUS_DADO (nunca zero)
ALTER TABLE reabmap_sia_mensal MODIFY (atendimentos NULL);
ALTER TABLE reabmap_sia_mensal ADD (status_dado VARCHAR2(40) DEFAULT 'observado' NOT NULL);
ALTER TABLE reabmap_sia_mensal ADD CONSTRAINT ck_reabmap_sia_status CHECK (
    (status_dado = 'observado' AND atendimentos IS NOT NULL AND atendimentos >= 0)
    OR (status_dado = 'sem_valor_exibido_tabnet' AND atendimentos IS NULL)
);
COMMENT ON COLUMN reabmap_sia_mensal.atendimentos IS 'Quantidade aprovada (procedimentos). NULL quando a fonte não exibiu valor (STATUS_DADO=sem_valor_exibido_tabnet); nunca imputado como zero.';
COMMENT ON COLUMN reabmap_sia_mensal.status_dado IS 'observado | sem_valor_exibido_tabnet (mesmo vocabulário do CSV da EDA).';

-- 2) Previsões: as três saídas do protocolo do notebook 02
ALTER TABLE reabmap_predicao ADD (previsto_lstm NUMBER(14,4));
ALTER TABLE reabmap_predicao ADD (modelo_principal VARCHAR2(40));

-- 3) Recarga (feita pelo módulo src.ingestao.carga_eda numa transação única):
--    DELETE FROM reabmap_predicao; DELETE FROM reabmap_indice;
--    DELETE FROM reabmap_sia_mensal; INSERT dos 14.292 pares do CSV canônico.
