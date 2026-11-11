# VAL-01 — Auditoria dos dados reais existentes

Data: **10/11/2026**. Branch: feature/auditoria-eda-ml-georgia.
Situação: **preparado para revisão; não executado no Oracle**. Nenhuma conexão,
consulta ao banco, ingestão, alteração de histórico, download ou treinamento foi
realizado para produzir este plano. Testes estáticos locais não comprovam a
execução do SQL nem a qualidade dos dados reais.

## Regra de uso dos dados

A EDA, o treinamento, a avaliação dos modelos e a validação empírica da Global
Solution devem utilizar dados reais oficiais do **DATASUS SIA/SUS, CNES e IBGE**.
Dados sintéticos são permitidos exclusivamente para verificar o funcionamento do
software. Testes sintéticos não validam cobertura, procedência ou desempenho
empírico. SIMULADO = 0, texto FONTE, presença dos 399 municípios e uma competência
armazenada não certificam origem oficial nem completude. Previsões e índice são
produtos derivados, mesmo quando sua flag é zero.

## Garantia e limite do procedimento

O artefato [val01_select.sql](../scripts/auditoria/val01_select.sql) contém
somente SELECT e CTEs de leitura, sobre tabelas agregadas REABMAP_* e os catálogos
USER_TAB_COLUMNS, USER_CONSTRAINTS e USER_CONS_COLUMNS. Não contém DML, DDL,
PL/SQL, funções de aplicação, sequences ou bloqueio de linhas. Não há executor
automático nem importação de módulos de conexão, credenciais ou configuração.
**O procedimento não realizará operações de escrita no Oracle.**

Antes de qualquer execução futura, apresentar este plano e obter confirmação
explícita do usuário para as consultas de leitura. Esta entrega encerra a
preparação e aguarda a revisão independente. Não executar o SQL nesta etapa.

Preferir uma credencial já autorizada e restrita a leitura. Não criar usuários,
conceder privilégios ou alterar o banco. Se faltar acesso adequado, registrar o
impedimento. Não utilizar pipeline, ingestão, tratamento, treino, índice,
garantir_schema, registrar_log ou scripts de criação/migração para esta auditoria:
esses caminhos podem escrever no banco.

## Parâmetros e pré-condições

Executar consultas individualmente em cliente Oracle já disponível, com binds,
sem interpolação de texto e sem instalar cliente, driver ou biblioteca:

| Bind | Tipo e significado |
| --- | --- |
| :inicio | VARCHAR2, competência inicial inclusiva AAAA-MM, ano de 0001 a 9999. |
| :fim | VARCHAR2, competência final inclusiva, mesmo formato e maior ou igual a :inicio. |
| :uf_ibge | VARCHAR2 de dois dígitos; '41' para Paraná. NULL inclui todo o cadastro existente, sem certificar cobertura nacional. |

Definir a janela a partir do período da pesquisa e disponibilidade oficial,
registrando a justificativa. Não deduzir a última competência oficial da data
corrente ou do maior mês no banco. Para o Sudoeste, filtrar resultados locais por
lista versionada de códigos oficiais; '41' audita o Paraná cadastrado. Antes de
gerar a grade, dimensionar municípios × meses e confirmar que os parâmetros
aprovados são pertinentes; evitar consultas nacionais ou centenárias desnecessárias.

Executar Q00 e interromper se PARAMETROS_VALIDOS != 1. Executar Q01–Q02 antes das
demais; comparar com src/db/schema.sql. Objetos ausentes ou tipos incompatíveis
exigem revisão do plano, sem criar ou adaptar o schema. Valores inválidos de
competência são reportados como texto. Conversões numéricas de competências
ocorrem dentro de CASE que valida o formato completo e exclui ano zero, sem
depender da ordem de avaliação de filtros pelo otimizador.

## Execução futura após autorização

1. Registrar localmente data/hora e fuso, revisão Git, SHA-256 do SQL, parâmetros,
   recorte, cliente/versão e identidade lógica do ambiente. Nunca registrar senha,
   token, string de conexão ou conteúdo de .env. Registrar início/fim de consultas
   e falhas; não escrever logs de auditoria no Oracle.
2. Executar Q00–Q02, preservar resultados e interromper diante de impedimentos.
3. Executar Q03–Q16 individualmente, conservando cada resultado como CSV UTF-8.
   Preservar NULL como ausente e a competência como texto; não preencher ausências
   com zero nem somar duplicatas. Registrar contagem de linhas, nomes/tipos de
   colunas, parâmetros, horários e hash de cada resultado.
4. Produzir relatório local de exceções por município/competência, evidência,
   classe, impacto, decisão pendente e responsável. Preservar os arquivos
   originais. Não alterar históricos nem publicar credenciais ou detalhes de acesso.
5. Comparar municípios exportados com relação oficial IBGE já disponível e
   versionada. Q07 mede cobertura do cadastro; município ausente do próprio cadastro
   só aparece nessa comparação externa. Sem catálogo oficial, registrar pendência;
   não tratar 399 como prova de completude.
6. Comprovar procedência mediante arquivos oficiais e metadados já existentes e
   autorizados: nome, competência, UF, origem oficial, data de obtenção, checksum,
   versão/revisão e transformações. SIA: PA_QTDAPR, SIGTAP 0302 e município de
   residência. CNES: CBO 2236, competência e regra de identificação do Bloco 1.
   IBGE: ano da população, Censo 2022/60+, códigos e origem das coordenadas.
   A falta dessas evidências não autoriza downloads nesta etapa.
7. Consolidar parecer por conjunto, município e competência, distinguindo
   observação, zero de origem não comprovada e ausência. Apresentar exceções e
   decisões metodológicas antes do uso em EDA, treino, avaliação ou índice.
   Executar esses consumidores não integra o procedimento de auditoria.

Cada SELECT possui consistência de leitura individual no Oracle. Q00–Q16 podem
observar instantes diferentes se houver escritores concorrentes. Solicitar uma
janela sem escritores e registrar essa condição. Se não for possível garanti-la,
declarar a limitação e repetir em snapshot consistente por mecanismo de leitura
suportado e previamente aprovado. O artefato não obtém SCN, configura sessão ou
executa comandos transacionais.

## Consultas e interpretação

| Consulta | Evidência e limite |
| --- | --- |
| Q00 | Parâmetros e instante; qualquer parâmetro inválido interrompe o procedimento. |
| Q01–Q02 | Colunas, tipos e PK/FK reais, inclusive estado das restrições. |
| Q03 | Inventário global, flags e atualização; flag zero não prova procedência. |
| Q04 | Competências inválidas em todo o acervo SIA do escopo, inclusive fora da janela. |
| Q05–Q06 | Códigos inválidos, órfãos e duplicatas. Q05 é global para não ocultar códigos inválidos pelo filtro UF. |
| Q07–Q08 | Cobertura mensal do cadastro e grade de ausências, inclusive meses inteiramente vazios. Não certificam completude oficial nem atribuem produção zero. |
| Q09–Q10 | Nulos, negativos, frações, excesso de NUMBER(12), distribuição/percentis por flag e zeros com fonte. Zeros históricos podem ter sido imputados. |
| Q11 | Lacunas entre pares; diferenças e variações apenas em meses consecutivos. Não soma duplicatas ou impõe limiar arbitrário para excluir saltos. |
| Q12–Q13 | Fontes, atualização, datas futuras e falta de metadados. Fonte detalhada também exige comprovação externa. |
| Q14–Q15 | Qualidade IBGE/CNES: população, idosos, códigos, coordenadas, contagens, taxa recalculada/nula/negativa, atualização nula/futura e cadastro duplicado. Limites geográficos globais não provam pertencimento municipal. |
| Q16 | Competência, flags e atualização dos produtos derivados; sem afirmar validade empírica. |

Q09 separa flags; a análise empírica só poderá aceitar observações oficiais
comprovadas. Q11 utiliza o acervo anterior à janela para encontrar o mês anterior
na borda inicial, sem transformar lacuna em variação mensal.

## Artefatos e aceite

Proposta de pasta local para futura execução: artifacts/val01/IDENTIFICADOR/,
sem criá-la agora nem versionar exportações automaticamente. Conservar
manifesto.json com parâmetros, período, recorte, revisão e hashes; q00.csv a
q16.csv; excecoes.csv; evidências de origem disponíveis; e parecer.md com aptidão
e limitações. Hash assegura integridade local, não autenticidade da fonte.

Aptidão exige procedência oficial verificável, chaves e competências válidas,
quantidades inteiras não negativas, duplicidades resolvidas e política explícita
para lacunas e zeros históricos. Não obter ausência de exceções por imputação:
casos sem decisão permanecem sinalizados e fora do conjunto apto. Exclusões
precisam de justificativa e contagem, sem apagar históricos. Confrontar cobertura
com recorte e calendário oficiais. Não inventar limiar de cobertura ou de
variação; submeter evidências à revisão.

Na futura avaliação de modelos, documentar partição temporal, treino anterior ao
teste, escalas ajustadas somente no treino e janelas mensais consecutivas.
Comparar baselines nas mesmas observações oficiais; reportar métricas,
zeros/ausências, amostra e exclusões. Não declarar desempenho empírico com base
nos testes de software.

## Pendências metodológicas e estruturais

- **VAL-01:** execução de leitura não autorizada nem realizada; origem oficial,
  cobertura real e resultados empíricos ainda não validados.
- **DAD-01/DAD-08/DAD-09:** investigar zeros anteriormente imputados. O schema
  ATENDIMENTOS NOT NULL não representa desconhecido; agregados existentes não
  permitem reconstruir automaticamente sua origem.
- **DAD-02/DAD-11/DAD-12:** comprovar revisões e sobreposições por arquivos,
  checksums e recortes. FONTE e ATUALIZADO_EM não substituem versionamento nem
  provam a data original de publicação. Não substituir históricos sem evidência.
- **DAD-04:** agregado CNES não preserva identificadores nem registros sem ID;
  não permite repetir a deduplicação ou comprovar zeros históricos. Ausência
  de oferta não pode ser decidida apenas pela taxa.
- O cadastro combina IBGE e CNES numa fonte e não preserva competência
  estruturada de cada atributo. Propor manifesto versionado e metadados
  separados em bloco futuro, sem alteração estrutural neste trabalho.
- Compatibilidade de tratamento, treino, índice e dashboard depende da revisão
  do Bloco 2, especialmente para séries incompletas. Não executar esses
  consumidores para conduzir a auditoria.

Todo o Bloco 1 permanece preservado.
