-- ATENÇÃO: apaga só os objetos do ReabMap neste schema. Não rode na ingestão.
-- Use apenas se precisar recriar o schema do zero.
-- Ordem: tabelas filhas primeiro, depois a sequence.

DROP TABLE reabmap_sia_mensal CASCADE CONSTRAINTS;
DROP TABLE reabmap_predicao CASCADE CONSTRAINTS;
DROP TABLE reabmap_indice CASCADE CONSTRAINTS;
DROP TABLE reabmap_ingestao_log CASCADE CONSTRAINTS;
DROP TABLE reabmap_municipio CASCADE CONSTRAINTS;
DROP SEQUENCE reabmap_log_seq;
