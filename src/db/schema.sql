-- =============================================================================
-- ReabMap — script de criação do schema no Oracle FIAP
-- Banco: oracle.fiap.com.br:1521/ORCL (schema do aluno, sem custo de RDS)
-- Recorte: todos os 399 municípios do Paraná (UF IBGE 41, sigla PR — não confundir
--          com PA, que é Pará). O prefixo PA nos arquivos DATASUS é o tipo
--          "produção ambulatorial" (PAPR*.dbc).
-- Conteúdo: somente dados agregados. Sem prontuário, CPF, nome de paciente ou
--           de profissional.
-- Como executar:
--   1) Pelo projeto (recomendado):  python -m src.db.criar_schema
--   2) No SQL Developer / DBeaver: rode também scripts/oracle/01_criar_tabelas.sql
--      (é o mesmo conteúdo deste arquivo).
-- Os objetos são criados no seu usuário. Não use DROP neste script.
-- =============================================================================

-- Cadastro municipal (IBGE: população, idosos e coordenadas; CNES: oferta)
CREATE TABLE reabmap_municipio (
    codigo_ibge      NUMBER(7)      PRIMARY KEY,
    municipio        VARCHAR2(80)   NOT NULL,
    lat              NUMBER(9,6),
    lon              NUMBER(9,6),
    populacao        NUMBER(12),
    pct_idosos       NUMBER(8,6),
    fisioterapeutas  NUMBER(8),
    fisios_por_10k   NUMBER(10,2),
    mesorregiao      VARCHAR2(80),
    fonte            VARCHAR2(240),
    simulado         NUMBER(1)      DEFAULT 0 NOT NULL,
    atualizado_em    DATE           DEFAULT SYSDATE
);

COMMENT ON TABLE reabmap_municipio IS 'Cadastro dos 399 municípios do Paraná. População e envelhecimento (IBGE), oferta de fisioterapeutas (CNES, só a contagem).';
COMMENT ON COLUMN reabmap_municipio.codigo_ibge IS 'Código IBGE de 7 dígitos do município.';
COMMENT ON COLUMN reabmap_municipio.pct_idosos IS 'Proporção de residentes com 60 anos ou mais (Censo 2022, tabela 9514).';
COMMENT ON COLUMN reabmap_municipio.fisioterapeutas IS 'Contagem de profissionais da família CBO 2236 no município. Sem identificação.';
COMMENT ON COLUMN reabmap_municipio.mesorregiao IS 'Nome da mesorregião IBGE. Rótulo territorial por codigo_ibge; os indicadores do board não são calculados aqui.';
COMMENT ON COLUMN reabmap_municipio.simulado IS '0 = dado oficial; 1 = amostra ilustrativa.';

-- Produção ambulatorial de fisioterapia (SIA/SUS, subgrupo SIGTAP 03.02)
CREATE TABLE reabmap_sia_mensal (
    codigo_ibge      NUMBER(7)      NOT NULL,
    ano_mes          VARCHAR2(7)    NOT NULL,
    atendimentos     NUMBER(12)     NOT NULL,
    fonte            VARCHAR2(240),
    simulado         NUMBER(1)      DEFAULT 0 NOT NULL,
    atualizado_em    DATE           DEFAULT SYSDATE,
    CONSTRAINT pk_reabmap_sia PRIMARY KEY (codigo_ibge, ano_mes),
    CONSTRAINT fk_reabmap_sia_mun FOREIGN KEY (codigo_ibge)
        REFERENCES reabmap_municipio (codigo_ibge)
);

COMMENT ON TABLE reabmap_sia_mensal IS 'Atendimentos de fisioterapia aprovados no SIA/SUS, agregados por município de residência e competência (AAAA-MM).';
COMMENT ON COLUMN reabmap_sia_mensal.atendimentos IS 'Soma de PA_QTDAPR dos procedimentos cujo código começa com 0302.';

CREATE INDEX idx_reabmap_sia_mes ON reabmap_sia_mensal (ano_mes);

-- Previsão dos 3 meses seguintes, gravada após o treino para o dashboard/AWS lerem o mesmo banco
CREATE TABLE reabmap_predicao (
    codigo_ibge         NUMBER(7)      NOT NULL,
    municipio           VARCHAR2(80)   NOT NULL,
    ano_mes             VARCHAR2(7)    NOT NULL,
    previsto            NUMBER(14,4),
    previsto_baseline   NUMBER(14,4),
    simulado            NUMBER(1)      DEFAULT 0 NOT NULL,
    atualizado_em       DATE           DEFAULT SYSDATE,
    CONSTRAINT pk_reabmap_pred PRIMARY KEY (codigo_ibge, ano_mes)
);

COMMENT ON TABLE reabmap_predicao IS 'Previsão de atendimentos (modelo principal e baseline Ridge) para os 3 meses após a última competência observada.';

CREATE TABLE reabmap_indice (
    codigo_ibge      NUMBER(7)      PRIMARY KEY,
    municipio        VARCHAR2(80)   NOT NULL,
    demanda_3m       NUMBER(14,4),
    demanda_por_10k  NUMBER(14,4),
    fisios_por_10k   NUMBER(10,2),
    pct_idosos       NUMBER(8,6),
    indice_vazio     NUMBER(6,1),
    prioridade       VARCHAR2(10),
    simulado         NUMBER(1)      DEFAULT 0 NOT NULL,
    atualizado_em    DATE           DEFAULT SYSDATE
);

COMMENT ON TABLE reabmap_indice IS 'Índice de vazio de reabilitação (0-100) e prioridade baixa/media/alta, um registro por município.';

-- Log da ingestão. Sequence compatível com o Oracle da FIAP (evita IDENTITY).
CREATE SEQUENCE reabmap_log_seq START WITH 1 INCREMENT BY 1 NOCACHE;

CREATE TABLE reabmap_ingestao_log (
    id               NUMBER         PRIMARY KEY,
    etapa            VARCHAR2(40)   NOT NULL,
    status           VARCHAR2(20)   NOT NULL,
    n_linhas         NUMBER,
    observacao       VARCHAR2(400),
    executado_em     DATE           DEFAULT SYSDATE
);

COMMENT ON TABLE reabmap_ingestao_log IS 'Histórico das etapas de ingestão (IBGE, SIA, CNES, gravação no Oracle). O id vem de REABMAP_LOG_SEQ.';
