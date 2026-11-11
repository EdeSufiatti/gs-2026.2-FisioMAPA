-- VAL-01: plano de auditoria; NAO EXECUTADO contra o Oracle.
-- Apenas consultas. Rodar individualmente, depois da aprovacao descrita no plano.
-- Binds VARCHAR2: :inicio e :fim no formato AAAA-MM; :uf_ibge = '41' ou NULL.
-- NULL seleciona todo o cadastro existente, nao certifica Brasil completo.
-- Q00 deve retornar parametros_validos=1 antes das consultas seguintes.
-- Nao usar ferramentas do projeto que inicializam schema ou registram logs.

-- Q00: validar parametros sem conversoes que falhem em texto invalido.
SELECT :inicio AS inicio, :fim AS fim, :uf_ibge AS uf_ibge,
       CASE WHEN REGEXP_LIKE(:inicio, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                  AND SUBSTR(:inicio, 1, 4) BETWEEN '0001' AND '9999'
                  AND REGEXP_LIKE(:fim, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                  AND SUBSTR(:fim, 1, 4) BETWEEN '0001' AND '9999'
                  AND :inicio <= :fim
                  AND (:uf_ibge IS NULL OR :uf_ibge IN
                       ('11','12','13','14','15','16','17','21','22','23','24','25',
                        '26','27','28','29','31','32','33','35','41','42','43',
                        '50','51','52','53'))
            THEN 1 ELSE 0 END AS parametros_validos,
       CURRENT_TIMESTAMP AS instante_consulta
FROM dual;

-- Q01: contrato real; ausencia de objetos/colunas exige interromper.
SELECT table_name, column_id, column_name, data_type, data_length,
       data_precision, data_scale, nullable
FROM user_tab_columns
WHERE table_name IN ('REABMAP_MUNICIPIO', 'REABMAP_SIA_MENSAL',
                     'REABMAP_PREDICAO', 'REABMAP_INDICE', 'REABMAP_INGESTAO_LOG')
ORDER BY table_name, column_id;

-- Q02: PK/FK e estado de validacao; nao presumir constraints ativas.
SELECT c.table_name, c.constraint_name, c.constraint_type, c.status,
       c.validated, cc.column_name, cc.position, c.r_constraint_name
FROM user_constraints c
LEFT JOIN user_cons_columns cc ON cc.constraint_name = c.constraint_name
WHERE c.table_name IN ('REABMAP_MUNICIPIO', 'REABMAP_SIA_MENSAL',
                       'REABMAP_PREDICAO', 'REABMAP_INDICE')
ORDER BY c.table_name, c.constraint_name, cc.position;

-- Q03: inventario global; nao remove simulados silenciosamente.
SELECT 'MUNICIPIO' AS objeto, COUNT(*) AS linhas,
       SUM(CASE WHEN simulado = 0 THEN 1 ELSE 0 END) AS flag_nao_simulado,
       SUM(CASE WHEN simulado = 1 THEN 1 ELSE 0 END) AS flag_simulado,
       SUM(CASE WHEN simulado IS NULL OR simulado NOT IN (0,1) THEN 1 ELSE 0 END) AS flag_invalido,
       MIN(atualizado_em) AS atualizado_min, MAX(atualizado_em) AS atualizado_max
FROM reabmap_municipio
UNION ALL
SELECT 'SIA_MENSAL', COUNT(*),
       SUM(CASE WHEN simulado = 0 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado = 1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado IS NULL OR simulado NOT IN (0,1) THEN 1 ELSE 0 END),
       MIN(atualizado_em), MAX(atualizado_em)
FROM reabmap_sia_mensal
UNION ALL
SELECT 'PREDICAO', COUNT(*),
       SUM(CASE WHEN simulado = 0 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado = 1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado IS NULL OR simulado NOT IN (0,1) THEN 1 ELSE 0 END),
       MIN(atualizado_em), MAX(atualizado_em)
FROM reabmap_predicao
UNION ALL
SELECT 'INDICE', COUNT(*),
       SUM(CASE WHEN simulado = 0 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado = 1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN simulado IS NULL OR simulado NOT IN (0,1) THEN 1 ELSE 0 END),
       MIN(atualizado_em), MAX(atualizado_em)
FROM reabmap_indice;

-- Q04: competencias invalidas em todo o acervo do escopo, inclusive fora da janela.
SELECT codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em
FROM reabmap_sia_mensal
WHERE (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
  AND (ano_mes IS NULL
       OR NOT REGEXP_LIKE(ano_mes, '^[0-9]{4}-(0[1-9]|1[0-2])$')
       OR SUBSTR(ano_mes, 1, 4) NOT BETWEEN '0001' AND '9999')
ORDER BY codigo_ibge, ano_mes;

-- Q05: dominio global de codigo IBGE e orfaos, sem esconder falhas pelo filtro UF.
SELECT s.codigo_ibge, s.ano_mes, s.atendimentos, s.fonte, s.simulado,
       CASE WHEN s.codigo_ibge IS NULL OR s.codigo_ibge != TRUNC(s.codigo_ibge)
                      OR s.codigo_ibge NOT BETWEEN 1000000 AND 9999999
            THEN 1 ELSE 0 END AS codigo_invalido,
       CASE WHEN m.codigo_ibge IS NULL THEN 1 ELSE 0 END AS municipio_sem_cadastro
FROM reabmap_sia_mensal s
LEFT JOIN reabmap_municipio m ON m.codigo_ibge = s.codigo_ibge
WHERE s.codigo_ibge IS NULL OR s.codigo_ibge != TRUNC(s.codigo_ibge)
   OR s.codigo_ibge NOT BETWEEN 1000000 AND 9999999 OR m.codigo_ibge IS NULL
ORDER BY s.codigo_ibge, s.ano_mes;

-- Q06: duplicatas reais, mesmo que o schema esperado declare PK.
SELECT codigo_ibge, ano_mes, COUNT(*) AS registros,
       MIN(atendimentos) AS quantidade_min, MAX(atendimentos) AS quantidade_max,
       COUNT(DISTINCT fonte) AS fontes_distintas
FROM reabmap_sia_mensal
WHERE (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
GROUP BY codigo_ibge, ano_mes
HAVING COUNT(*) > 1
ORDER BY codigo_ibge, ano_mes;

-- Q07: cobertura por mes versus cadastro atual, sem declarar completude oficial.
-- Indices mensais evitam converter competencias invalidas em datas.
WITH parametros AS (
    SELECT CASE WHEN REGEXP_LIKE(:inicio, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                     AND SUBSTR(:inicio, 1, 4) BETWEEN '0001' AND '9999'
                THEN 12 * TO_NUMBER(SUBSTR(:inicio, 1, 4)) + TO_NUMBER(SUBSTR(:inicio, 6, 2)) - 1 END AS mes_inicio,
           CASE WHEN REGEXP_LIKE(:fim, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                     AND SUBSTR(:fim, 1, 4) BETWEEN '0001' AND '9999'
                THEN 12 * TO_NUMBER(SUBSTR(:fim, 1, 4)) + TO_NUMBER(SUBSTR(:fim, 6, 2)) - 1 END AS mes_fim
    FROM dual
), numeros AS (
    SELECT p.mes_inicio + LEVEL - 1 AS mes_indice, p.mes_inicio, p.mes_fim
    FROM parametros p CONNECT BY LEVEL <= p.mes_fim - p.mes_inicio + 1
), meses AS (
    SELECT LPAD(TRUNC(mes_indice / 12), 4, '0') || '-' ||
           LPAD(MOD(mes_indice, 12) + 1, 2, '0') AS ano_mes
    FROM numeros WHERE mes_indice BETWEEN mes_inicio AND mes_fim
), municipios AS (
    SELECT codigo_ibge FROM reabmap_municipio
    WHERE :uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge
), pares AS (
    SELECT codigo_ibge, ano_mes, COUNT(*) AS registros,
           SUM(CASE WHEN atendimentos = 0 THEN 1 ELSE 0 END) AS zeros,
           SUM(CASE WHEN simulado != 0 OR simulado IS NULL THEN 1 ELSE 0 END) AS flags_nao_oficiais
    FROM reabmap_sia_mensal GROUP BY codigo_ibge, ano_mes
)
SELECT meses.ano_mes, COUNT(m.codigo_ibge) AS municipios_no_cadastro,
       COUNT(p.codigo_ibge) AS municipios_com_par,
       COUNT(m.codigo_ibge) - COUNT(p.codigo_ibge) AS municipios_sem_par,
       SUM(p.registros) AS registros_presentes, SUM(p.zeros) AS zeros_armazenados,
       SUM(p.flags_nao_oficiais) AS flags_nao_oficiais
FROM meses LEFT JOIN municipios m ON 1 = 1
LEFT JOIN pares p ON p.codigo_ibge = m.codigo_ibge AND p.ano_mes = meses.ano_mes
GROUP BY meses.ano_mes ORDER BY meses.ano_mes;

-- Q08: grade explicita de ausencias; NAO atribuir atendimentos=0.
WITH parametros AS (
    SELECT CASE WHEN REGEXP_LIKE(:inicio, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                     AND SUBSTR(:inicio, 1, 4) BETWEEN '0001' AND '9999'
                THEN 12 * TO_NUMBER(SUBSTR(:inicio, 1, 4)) + TO_NUMBER(SUBSTR(:inicio, 6, 2)) - 1 END AS mes_inicio,
           CASE WHEN REGEXP_LIKE(:fim, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                     AND SUBSTR(:fim, 1, 4) BETWEEN '0001' AND '9999'
                THEN 12 * TO_NUMBER(SUBSTR(:fim, 1, 4)) + TO_NUMBER(SUBSTR(:fim, 6, 2)) - 1 END AS mes_fim
    FROM dual
), numeros AS (
    SELECT p.mes_inicio + LEVEL - 1 AS mes_indice, p.mes_inicio, p.mes_fim
    FROM parametros p CONNECT BY LEVEL <= p.mes_fim - p.mes_inicio + 1
), meses AS (
    SELECT LPAD(TRUNC(mes_indice / 12), 4, '0') || '-' ||
           LPAD(MOD(mes_indice, 12) + 1, 2, '0') AS ano_mes
    FROM numeros WHERE mes_indice BETWEEN mes_inicio AND mes_fim
)
SELECT m.codigo_ibge, m.municipio, meses.ano_mes, 'ausente_no_banco' AS qualidade
FROM reabmap_municipio m CROSS JOIN meses
WHERE (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(m.codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
  AND NOT EXISTS (SELECT 1 FROM reabmap_sia_mensal s
                  WHERE s.codigo_ibge = m.codigo_ibge AND s.ano_mes = meses.ano_mes)
ORDER BY m.codigo_ibge, meses.ano_mes;

-- Q09: distribuicao por competencia e flag; invalidos separados dos percentis.
WITH base AS (
    SELECT ano_mes, simulado, atendimentos,
           CASE WHEN atendimentos BETWEEN 0 AND 999999999999
                     AND atendimentos = TRUNC(atendimentos)
                THEN atendimentos END AS quantidade_valida
    FROM reabmap_sia_mensal
    WHERE ano_mes BETWEEN :inicio AND :fim
      AND REGEXP_LIKE(ano_mes, '^[0-9]{4}-(0[1-9]|1[0-2])$')
      AND SUBSTR(ano_mes, 1, 4) BETWEEN '0001' AND '9999'
      AND (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
)
SELECT ano_mes, simulado, COUNT(*) AS registros,
       SUM(CASE WHEN atendimentos IS NULL THEN 1 ELSE 0 END) AS nulos,
       SUM(CASE WHEN atendimentos < 0 THEN 1 ELSE 0 END) AS negativos,
       SUM(CASE WHEN atendimentos != TRUNC(atendimentos) THEN 1 ELSE 0 END) AS fracionarios,
       SUM(CASE WHEN atendimentos > 999999999999 THEN 1 ELSE 0 END) AS excede_limite_number12,
       SUM(CASE WHEN atendimentos = 0 THEN 1 ELSE 0 END) AS zeros_armazenados,
       COUNT(quantidade_valida) AS quantidades_validas,
       SUM(quantidade_valida) AS total, MIN(quantidade_valida) AS minimo,
       AVG(quantidade_valida) AS media, MEDIAN(quantidade_valida) AS mediana,
       PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY quantidade_valida) AS p25,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY quantidade_valida) AS p75,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY quantidade_valida) AS p95,
       MAX(quantidade_valida) AS maximo
FROM base GROUP BY ano_mes, simulado ORDER BY ano_mes, simulado;

-- Q10: zero armazenado nao comprova observacao de producao na origem.
SELECT codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em,
       'zero_armazenado_origem_a_comprovar' AS qualidade
FROM reabmap_sia_mensal
WHERE atendimentos = 0 AND ano_mes BETWEEN :inicio AND :fim
  AND REGEXP_LIKE(ano_mes, '^[0-9]{4}-(0[1-9]|1[0-2])$')
  AND SUBSTR(ano_mes, 1, 4) BETWEEN '0001' AND '9999'
  AND (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
ORDER BY codigo_ibge, ano_mes;

-- Q11: lacunas entre pares e diferencas de producao; sem somar duplicatas.
WITH validos AS (
    SELECT codigo_ibge, ano_mes, atendimentos,
           CASE WHEN REGEXP_LIKE(ano_mes, '^[0-9]{4}-(0[1-9]|1[0-2])$')
                     AND SUBSTR(ano_mes, 1, 4) BETWEEN '0001' AND '9999'
                THEN 12 * TO_NUMBER(SUBSTR(ano_mes, 1, 4)) + TO_NUMBER(SUBSTR(ano_mes, 6, 2)) - 1 END AS mes_indice
    FROM reabmap_sia_mensal
    WHERE (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
), mensal AS (
    SELECT codigo_ibge, ano_mes, mes_indice, COUNT(*) AS registros,
           CASE WHEN COUNT(*) = 1 THEN MIN(atendimentos) END AS atendimentos
    FROM validos WHERE mes_indice IS NOT NULL
    GROUP BY codigo_ibge, ano_mes, mes_indice
), comparacao AS (
    SELECT codigo_ibge, ano_mes, atendimentos, registros, mes_indice,
           LAG(ano_mes) OVER (PARTITION BY codigo_ibge ORDER BY mes_indice) AS mes_anterior,
           LAG(mes_indice) OVER (PARTITION BY codigo_ibge ORDER BY mes_indice) AS indice_anterior,
           LAG(atendimentos) OVER (PARTITION BY codigo_ibge ORDER BY mes_indice) AS valor_anterior
    FROM mensal
)
SELECT codigo_ibge, ano_mes, atendimentos, registros, mes_anterior, valor_anterior,
       mes_indice - indice_anterior - 1 AS meses_ausentes_entre_pares,
       CASE WHEN mes_indice - indice_anterior = 1 THEN atendimentos - valor_anterior END AS diferenca_mensal,
       CASE WHEN mes_indice - indice_anterior = 1 AND valor_anterior > 0
            THEN (atendimentos - valor_anterior) / valor_anterior END AS variacao_relativa
FROM comparacao WHERE ano_mes BETWEEN :inicio AND :fim
ORDER BY codigo_ibge, ano_mes;

-- Q12: fontes literais e atualizacoes para verificacao externa.
SELECT ano_mes, fonte, simulado, COUNT(*) AS registros,
       MIN(atualizado_em) AS atualizado_min, MAX(atualizado_em) AS atualizado_max,
       SUM(CASE WHEN atualizado_em IS NULL THEN 1 ELSE 0 END) AS sem_data_atualizacao,
       SUM(CASE WHEN atualizado_em > SYSDATE THEN 1 ELSE 0 END) AS atualizacao_futura
FROM reabmap_sia_mensal
WHERE ano_mes BETWEEN :inicio AND :fim
  AND (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
GROUP BY ano_mes, fonte, simulado ORDER BY ano_mes, fonte, simulado;

-- Q13: datas futuras e metadados insuficientes; fonte detalhada tambem exige prova.
SELECT codigo_ibge, ano_mes, fonte, simulado, atualizado_em,
       CASE WHEN ano_mes > TO_CHAR(SYSDATE, 'YYYY-MM') THEN 1 ELSE 0 END AS competencia_futura,
       CASE WHEN TRIM(fonte) IS NULL THEN 1 ELSE 0 END AS sem_fonte,
       CASE WHEN fonte IS NULL OR INSTR(fonte, 'arquivo=') = 0 THEN 1 ELSE 0 END AS sem_arquivo_na_fonte,
       CASE WHEN fonte IS NULL OR INSTR(fonte, 'cmp=' || ano_mes) = 0 THEN 1 ELSE 0 END AS competencia_nao_documentada
FROM reabmap_sia_mensal
WHERE (:uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge)
  AND (ano_mes > TO_CHAR(SYSDATE, 'YYYY-MM') OR TRIM(fonte) IS NULL
       OR INSTR(fonte, 'arquivo=') = 0 OR INSTR(fonte, 'cmp=' || ano_mes) = 0)
ORDER BY codigo_ibge, ano_mes;

-- Q14: cadastro IBGE/CNES e consistencia aritmetica; nenhum valor e corrigido.
SELECT codigo_ibge, municipio, populacao, pct_idosos, lat, lon,
       fisioterapeutas, fisios_por_10k, fonte, simulado, atualizado_em,
       CASE WHEN codigo_ibge != TRUNC(codigo_ibge) OR codigo_ibge NOT BETWEEN 1000000 AND 9999999
            THEN 1 ELSE 0 END AS codigo_invalido,
       CASE WHEN TRIM(municipio) IS NULL THEN 1 ELSE 0 END AS nome_ausente,
       CASE WHEN populacao IS NULL OR populacao <= 0 OR populacao != TRUNC(populacao)
            THEN 1 ELSE 0 END AS populacao_invalida,
       CASE WHEN pct_idosos IS NULL OR pct_idosos < 0 OR pct_idosos > 1 THEN 1 ELSE 0 END AS proporcao_idosos_invalida,
       CASE WHEN lat IS NULL OR lon IS NULL OR lat NOT BETWEEN -90 AND 90 OR lon NOT BETWEEN -180 AND 180
            THEN 1 ELSE 0 END AS coordenadas_invalidas,
       CASE WHEN fisioterapeutas IS NULL OR fisioterapeutas < 0 OR fisioterapeutas != TRUNC(fisioterapeutas)
            THEN 1 ELSE 0 END AS contagem_cnes_invalida,
       CASE WHEN fisios_por_10k IS NULL OR fisios_por_10k < 0 THEN 1 ELSE 0 END AS taxa_cnes_invalida,
       CASE WHEN atualizado_em IS NULL OR atualizado_em > SYSDATE THEN 1 ELSE 0 END AS data_atualizacao_inconsistente,
       CASE WHEN populacao > 0 AND fisioterapeutas >= 0
            THEN ROUND(fisioterapeutas / populacao * 10000, 2) END AS taxa_recalculada,
       CASE WHEN populacao > 0 AND fisioterapeutas >= 0
            THEN fisios_por_10k - ROUND(fisioterapeutas / populacao * 10000, 2) END AS diferenca_taxa
FROM reabmap_municipio
WHERE :uf_ibge IS NULL OR SUBSTR(TO_CHAR(codigo_ibge, 'FM0000000'), 1, 2) = :uf_ibge
ORDER BY codigo_ibge;

-- Q15: duplicatas de cadastro.
SELECT codigo_ibge, COUNT(*) AS registros FROM reabmap_municipio
GROUP BY codigo_ibge HAVING COUNT(*) > 1 ORDER BY codigo_ibge;

-- Q16: produtos derivados nao equivalem a observacoes oficiais.
SELECT 'PREDICAO' AS produto, ano_mes, simulado, COUNT(*) AS registros,
       MIN(atualizado_em) AS atualizado_min, MAX(atualizado_em) AS atualizado_max
FROM reabmap_predicao GROUP BY ano_mes, simulado
UNION ALL
SELECT 'INDICE', CAST(NULL AS VARCHAR2(7)), simulado, COUNT(*),
       MIN(atualizado_em), MAX(atualizado_em)
FROM reabmap_indice GROUP BY simulado;
