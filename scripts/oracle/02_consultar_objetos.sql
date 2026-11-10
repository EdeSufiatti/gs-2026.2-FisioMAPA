-- Lista os objetos ReabMap no seu schema (rode no SQL Developer / DBeaver).
-- Não altera nada.

SELECT table_name
FROM   user_tables
WHERE  table_name LIKE 'REABMAP_%'
ORDER  BY table_name;

SELECT sequence_name
FROM   user_sequences
WHERE  sequence_name LIKE 'REABMAP_%'
ORDER  BY sequence_name;

SELECT table_name, comments
FROM   user_tab_comments
WHERE  table_name LIKE 'REABMAP_%'
ORDER  BY table_name;

SELECT table_name, NUM_ROWS
FROM   user_tables
WHERE  table_name LIKE 'REABMAP_%'
ORDER  BY table_name;
