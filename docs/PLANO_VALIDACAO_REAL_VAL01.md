# VAL-01 — Auditoria dos dados reais existentes

> **Estado vigente — 14/11/2026, lote 2:** o pedido explícito desta rodada autorizou acesso Oracle somente leitura e substituiu a espera por autorização dos registros históricos abaixo. Foram executadas Q00–Q16 e C01–C03, sem DML/DDL/procedimentos, commit ou registro de logs no banco. Evidências em `data/auditoria_20261114_lote2/oracle_leitura/manifesto.json`; executor opt-in em `scripts/auditoria/executar_val01_leitura.py`; resultados e limites na seção K da [auditoria consolidada](AUDITORIA_CONSOLIDADA_DADOS.md). **Execução técnica concluída; validação de procedência/semântica e saneamento continuam pendentes.** As seções seguintes preservam o plano e a checklist anteriores; “não autorizado/não executado” nelas descreve aquelas etapas.

Os parâmetros executados foram início `2023-09`, fim `2026-08`, UF `41`, para confrontar as 36 competências do CSV. Inventário global Q03 separou 5.571 municípios cadastrados do universo PR de 399. Consultas têm snapshots individuais; não foi certificada ausência de escritores concorrentes. A tentativa restrita falhou com DPY-6005; a repetição autorizada com rede concluiu às 06:14:52 (America/Bahia) de 14/11/2026. Senha, usuário e DSN não constam dos relatórios. O SQL aprovado permaneceu byte a byte igual.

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

## Checklist VAL-01 — preparação do Bloco 3A (10/11/2026)

Esta seção complementa o plano sem substituir seus registros anteriores.
**VAL-01 permanece pendente de validação com dados reais.** O aceite local da
preparação do painel verifica comportamento do software; não comprova a origem,
a disponibilidade ou a qualidade empírica do acervo do Oracle. Nenhuma consulta
ao Oracle foi autorizada ou executada neste Bloco 3A.

### Preparação e verificação local

- [x] Separar a preparação e a auditoria do painel das operações de escrita:
  `src/tratamento/painel.py` recebe um DataFrame e produz diagnóstico local;
  `src/tratamento/limpar.py` não registra logs no Oracle durante o tratamento.
- [x] Preservar zeros armazenados e bloquear quantidades ausentes ou inválidas,
  sem `fillna(0)`, recorte de negativos, soma de duplicatas ou exclusão silenciosa.
  Um zero armazenado permanece dependente de comprovação de origem e método.
- [x] Diagnosticar duplicidades município/competência, lacunas mensais,
  competências inválidas e cobertura por competência, com referências explícitas
  de municípios e período quando disponíveis; a contagem municipal isolada não
  certifica completude oficial.
- [x] Manter no resultado da leitura os registros SIA sem correspondência no
  cadastro municipal, para que sejam diagnosticados e bloqueiem a preparação.
- [x] Separar validade estrutural de procedência oficial no diagnóstico:
  `SIMULADO=0`, uma fonte textual ou o êxito dos testes não comprovam origem
  DATASUS/CNES/IBGE.
- [x] Preparar regressões locais com entradas sintéticas, abrangendo o contrato
  do painel, zeros, ausências, quantidades inválidas, cobertura, continuidade,
  duplicidades e divergências cadastrais. Evidência reproduzível, sem banco,
  ingestão ou treinamento:

  ```powershell
  python -m unittest discover -s tests -p 'test_painel*.py' -v
  ```

  Consultar no `REGISTRO_MELHORIAS_GEORGIA.md` o resultado executado e a contagem
  final desta rodada; os resultados validam apenas os cenários de software.
- [x] Confirmar por teste local explícito a preparação de janelas de 1 a 36 meses,
  inclusive escala de 399 municípios × 36 meses, lacunas nas bordas e um mês
  inteiramente ausente. Evidência: `python -m unittest discover -s tests -p
  'test_painel_historico.py' -v`, com **11 aprovados, 0 falhas, 0 erros**.
  Esse aceite técnico não comprova disponibilidade de 36 meses reais.

### Validação com dados oficiais e decisões pendentes

- [ ] Revisar este plano e obter autorização explícita antes de qualquer
  conexão/consulta de leitura ao Oracle. Nesta etapa não executar o SQL,
  pipeline, ingestão, treinamento ou qualquer gravação no banco.
- [ ] Definir o recorte e o calendário oficial esperado, com lista versionada de
  municípios IBGE e competências SIA/CNES; não inferir o calendário oficial
  somente dos meses observados no acervo.
- [ ] Inventariar a disponibilidade real da série pretendida, de até 36 meses,
  explicitando início/fim, meses presentes e ausentes por município. Eventual
  coleta adicional exige autorização futura; não presumir que a série já exista
  nem realizar downloads neste bloco.
- [ ] Executar, após autorização, somente os SELECTs previstos neste plano e
  preservar resultados, parâmetros, revisão Git, horários e hashes locais.
- [ ] Comprovar origem oficial, competência/ano de referência e transformações
  dos dados reais DATASUS SIA/SUS, CNES e IBGE, usando arquivos/manifestos e
  metadados verificáveis. `SIMULADO=0` não satisfaz esse requisito.
- [ ] Revisar a cobertura real, órfãos, divergências cadastrais, duplicidades,
  lacunas, quantidades, distribuição e zeros históricos; definir a política de
  ausência/zero sem imputar produção nem alterar históricos automaticamente.
- [ ] Resolver e documentar as pendências DAD-01, DAD-04, DAD-08, DAD-09 e
  DAD-12 pertinentes ao painel, mantendo DAD-02/DAD-11 dependentes da comprovação
  de revisões e sobreposições. Nenhum agregado ou teste sintético substitui
  evidência sobre o acervo real.
- [ ] Revisar os impactos semânticos nos consumidores que leem diretamente o
  banco; preservar a metodologia de treinamento e do índice neste Bloco 3A.
- [ ] Liberar EDA, treinamento, avaliação dos modelos e validação empírica
  somente com dados reais oficiais DATASUS/CNES/IBGE e um parecer de aptidão
  documentado. Dados sintéticos permanecem exclusivos para testes de software.
- [ ] Submeter os resultados e as decisões metodológicas à auditoria
  independente antes de encerrar VAL-01 ou iniciar outro bloco.

Nenhuma alteração estrutural, gravação de logs ou mudança nos dados do Oracle
integra esta checklist. A validação empírica, o acesso de leitura ao banco e a
eventual disponibilização de uma janela real de 36 meses continuam pendentes.

## Complemento da checklist — limites municipais (10/11/2026)

- [x] Validar localmente população inteira positiva, fisioterapeutas inteiros
  não negativos, idosos entre 0 e 100, latitude entre -90 e 90, longitude entre
  -180 e 180 e taxa não negativa. Diagnosticar campo, regra e posição da linha,
  bloqueando a preparação sem corrigir ou substituir valores.
- [x] Verificar coerência da taxa com `fisioterapeutas / populacao * 10000`,
  usando tolerância absoluta inclusiva de 0,005000000001: 0,005 pelo
  arredondamento existente a duas casas e 0,000000000001 para representação
  numérica. Comparação racional exata, sem arredondar a entrada; dependências
  inválidas ou ausentes bloqueiam sem gerar uma taxa presumida.
- [x] Executar regressões sintéticas específicas: `python -m unittest discover
  -s tests -p 'test_painel_limites.py' -v`, com **31 aprovados, 0 falhas e
  0 erros**. A suíte `test_painel*.py` totalizou **109 aprovados, 0 falhas e
  0 erros**, incluindo os 78 cenários anteriores. Detalhes e demais regressões
  estão na seção 10.2 de `REGISTRO_MELHORIAS_GEORGIA.md`.
- [ ] Resolver a unidade de `pct_idosos` com evidência e decisão metodológica:
  a ingestão/schema atuais usam proporção 0–1, enquanto o limite solicitado
  para esta correção é 0–100. Não converter automaticamente nem inferir unidade
  pelo valor. Compatibilizar posteriormente a documentação, os consumidores e
  a auditoria Q14, que conserva o critério de proporção no SQL não executado.
- [ ] Comprovar as bases oficiais e referências temporais da população e do
  CNES. Coerência aritmética não certifica origem, completude ou compatibilidade
  temporal dos atributos; DAD-04/DAD-12 e VAL-01 continuam dependentes disso.

As verificações anteriores de VAL-01 permanecem abertas. Nenhuma consulta foi
executada no Oracle, nem foram alterados dados, estrutura ou o SQL de auditoria.
Correção complementar encerrada, aguardando nova auditoria independente.

## Ajuste de unidade — proporção de idosos (10/11/2026)

**Esta seção substitui a faixa 0–100 e a pendência de definição da unidade de
software do complemento anterior, mantido como histórico.** `pct_idosos` é a
proporção IBGE de residentes com 60 anos ou mais: idosos/população, entre 0 e 1.
Por exemplo, 0,15 equivale a 15%. A unidade de cada conjunto real continua
dependente da comprovação de sua origem; não inferir a escala pela magnitude.

- [x] Exigir intervalo inclusivo 0–1 na preparação, preservando valor e tipo;
  rejeitar negativos e valores superiores a 1 com diagnóstico e bloqueio, sem
  dividir por 100, arredondar ou substituir a entrada.
- [x] Converter para 0–100 exclusivamente na cópia de apresentação do ranking
  Streamlit, sem alterar a fonte, os filtros, o índice ou o treinamento.
- [x] Executar `test_painel*.py`: **113 aprovados, 0 falhas, 0 erros**, incluindo
  quatro novas regressões de unidade e casos imediatamente fora dos limites.
- [x] Executar `test_dashboard_apresentacao.py`: **10 aprovados, 0 falhas,
  0 erros**, incluindo o bloco real do ranking com Streamlit substituído por
  stub, sem inicializar a aplicação ou consultar o Oracle.
- [x] Confirmar compatibilidade da regra local com a ingestão IBGE, o schema
  e o SELECT Q14 existentes. O SQL de auditoria não foi alterado ou executado.
- [ ] Auditar os dados reais e suas referências/manifestos, após autorização
  específica, para comprovar que a unidade armazenada corresponde à proporção
  oficial. Não reescalar registros ou históricos automaticamente.
- [ ] Localizar e auditar a dashboard React, ausente neste checkout, sem
  modificá-la neste bloco. Seu contrato deve receber proporção 0–1 e formatar
  0,15 como 15% somente na apresentação, uma única vez, preservando os dados
  enviados ao backend e ao índice. Revisar separadamente eventuais APIs/mocks
  que já usem percentuais; não presumir sua unidade.
- [ ] Validar visualmente o Streamlit completo em etapa autorizada e revisar
  os leitores diretos que ainda contornam a preparação. Os testes locais de
  apresentação não certificam a qualidade dos dados nem a aplicação inteira.

Comandos reproduzíveis e as **268 aprovações locais, sem falhas ou erros**,
estão na seção 10.3 de `REGISTRO_MELHORIAS_GEORGIA.md`. **VAL-01 continua
pendente**, assim como os demais itens de validação empírica. Nenhum acesso ao
Oracle, mudança React, pipeline ou alteração de dados reais foi realizado.
