# FisioMAPA — Registro de Implementação e Validação

Responsável: Georgia
Início: 10/11/2026
Branch: feature/auditoria-eda-ml-georgia
Projeto: Global Solution 2026.2 — FIAP

## 1. Diagnóstico inicial

Auditoria estática realizada antes das alterações.

Principais grupos de problemas identificados:
- Integridade e atualização dos dados SIA/SUS.
- Contagem e rastreabilidade dos profissionais CNES.
- Ausência de validações completas no tratamento.
- Vazamento temporal no treinamento.
- Construção incorreta das previsões futuras.
- Avaliação insuficiente dos modelos preditivos.
- EDA/CRISP-DM incompleta.
- Limitações metodológicas do índice assistencial.
- Cobertura insuficiente de testes automatizados.
- Dependências e documentação não reproduzíveis.

## 2. Métricas originais

Valores registrados em models/metricas.json antes das correções:

| Modelo | MAE | MAPE |
|---|---:|---:|
| Média móvel | 180,87 | 429,02% |
| Ridge | 200,46 | 837,32% |
| LSTM | 209,35 | 488,50% |

Observação: métricas armazenadas, ainda não reproduzidas.
A validação temporal original apresenta limitações identificadas na auditoria.

## 3. Sequência de implementação

- [ ] Bloco 1 — Integridade SIA/CNES e testes.
- [ ] Bloco 2 — Tratamento e validação das séries temporais.
- [ ] Bloco 3 — Eliminação de vazamento temporal.
- [ ] Bloco 4 — Correção das previsões e avaliação dos modelos.
- [ ] Bloco 5 — EDA e documentação CRISP-DM.
- [ ] Bloco 6 — Revisão metodológica do índice assistencial.
- [ ] Bloco 7 — Testes, reprodutibilidade e documentação final.

## 4. Registro das alterações

Cada implementação deverá registrar:

- Identificador e objetivo.
- Problema original e arquivo afetado.
- Correção realizada.
- Testes e evidências.
- Resultado obtido.
- Limitações remanescentes.
- Commit correspondente.

### 4.1. Bloco 1 — Correção e testes da contagem CNES (10/11/2026)

Pendências trabalhadas: **DAD-03, DAD-04 e TST-02**, no escopo CNES solicitado.

**Verificação inicial e preservação**

- Branch confirmada antes das alterações: `feature/auditoria-eda-ml-georgia`.
- Estado inicial: `?? docs/` e `?? tests/test_cnes_contagem.py`; nenhum diff em
  arquivos rastreados. O teste e este registro já existiam e foram ampliados,
  preservando o conteúdo anterior e os três testes originais.

**Problema original**

`processar_cnes_arquivo()` mantinha IDs em `vistos` e registros sem ID em
`totais`. A presença de qualquer ID fazia descartar todos os `totais`, inclusive
de outros municípios. Quando não havia IDs, registros eram tratados como
profissionais distintos. Valores vazios ou contendo apenas espaços também
podiam entrar na deduplicação como IDs presentes.

**Arquivos modificados ou criados**

| Arquivo | Alteração |
|---|---|
| `src/ingestao/cnes_contagem.py` | Novo módulo puro, sem bibliotecas externas. |
| `src/ingestao/datasus_pr.py` | Uso do resumo e interrupção explícita para registros sem ID. |
| `tests/test_cnes_contagem.py` | Três testes preservados e nove acrescentados. |
| `tests/test_cnes_integracao.py` | Onze testes com fontes e operações de I/O simuladas. |
| `docs/REGISTRO_MELHORIAS_GEORGIA.md` | Evidências, impacto e limitações deste bloco. |

**Correção implementada**

- `resumir_registros_cnes()` consome pares `(codigo_ibge, identificador)` em
  uma única passagem e deduplica IDs por município. O mesmo ID pode contar
  uma vez em cada município em que aparece.
- IDs não nulos são convertidos em texto, mantendo compatibilidade com campos
  DBF numéricos, e passam por `strip()`. `None`, texto vazio e somente espaços
  incrementam `sem_identificador`. Não há validação formal de CPF, alteração
  de caixa ou remoção de zeros e espaços internos da representação recebida.
- Cada município observado permanece no resumo com `identificados` e
  `sem_identificador`. O segundo campo conta registros, sem pressupor pessoas
  distintas. Zero em `identificados` não significa zero profissionais.
- O retorno e a mensagem de erro contêm somente agregados; IDs não são
  incluídos na saída. A deduplicação usa IDs apenas em memória.
- `processar_cnes_arquivo()` mantém filtros CBO/IBGE e o contrato legado
  `pd.Series` inteira, com índice IBGE7 e nome `fisioterapeutas`, para dados
  completos. Se houver registro elegível sem ID, lança
  `ContagemCNESIncompletaError`, cujo atributo `resumo` preserva os agregados
  de todos os municípios observados. A série incompleta não é entregue.
- `baixar_cnes_fisioterapeutas()` propaga essa exceção antes do tratamento
  genérico, evitando descartar a UF incompleta e entregar uma série parcial
  que posteriormente seria preenchida com zeros. Isso é uma proteção contra
  publicação de um total indeterminado; não define uma estimativa para ele.

**Avaliação dos consumidores antes de manter o contrato**

- `src/ingestao/baixar.py`, em `_enriquecer_cnes()`, converte ausências em zero
  e calcula `fisios_por_10k`. Por isso, devolver nulos ou omitir municípios
  sem ID não resolveria o problema.
- `src/db/persistencia.py`, em `gravar_municipios()`, converte contagem nula
  em zero e substitui contagem/taxa no `MERGE`. O schema SQL aceita nulos,
  mas não possui campos para registros sem ID ou qualidade da contagem.
- `src/indice.py` converte taxa ausente em zero antes de subtrair seu z-score
  no índice assistencial. Uma ausência interpretada como oferta zero pode
  afetar o índice e a prioridade municipal.
- Não foram alterados os consumidores, o schema nem a fórmula do índice.
  A mudança de comportamento para dados incompletos é explícita: a etapa CNES
  interrompe com um resumo auditável até a definição metodológica.

**Testes executados e resultados**

Ambiente existente: Python 3.14.4; nenhuma instalação ou alteração de ambiente.

| Comando/verificação | Resultado |
|---|---|
| `python -m unittest discover -s tests -p test_cnes_contagem.py -v` antes da implementação | 1 erro de importação: módulo `src.ingestao.cnes_contagem` inexistente. |
| Mesmo comando após a implementação final da função pura | 12 testes aprovados, 0 falhas, 0 erros. |
| `python -m unittest discover -s tests -p 'test_cnes*.py' -v` após a revisão dos mocks | 23 testes aprovados: 12 puros e 11 de integração simulada; 0 falhas, 0 erros. |
| `git diff --check` | Sem erros de whitespace nos arquivos rastreados. |

Os casos cobrem duplicidades, municípios independentes, conjuntos mistos,
município somente sem ID, todos sem ID, `None`/vazio/espaços, IDs numéricos,
normalização, iteráveis vazios, processamento em uma passagem, aliases de
colunas, filtros CBO/IBGE, colunas obrigatórias ausentes, contrato da série e
propagação da incompletude antes/depois de uma UF válida.

`dbfread` não está instalado. A leitura DBF foi substituída por tabela sintética
em memória; download, conversão, diretório temporário e monitoramento de disco
também são simulados. O módulo de disco é substituído antes da importação para
evitar a carga indireta de `.env`. Não houve leitura de DBF real, download,
conexão Oracle nem execução do pipeline. A suíte geral não foi executada:
`tests/test_oracle_contrato.py` contém uma consulta real à API IBGE.

**Estado das pendências e limitações**

- **DAD-03:** correção da contagem e da perda de municípios implementada e
  validada com dados sintéticos; sem validação com microdados reais.
- **DAD-04:** preservação dos registros sem ID e bloqueio de sua conversão em
  pessoas/zeros validados; permanece aberta a definição de como representar
  essa incerteza nos dados persistidos, no indicador e no índice.
- **TST-02:** cobertura automatizada CNES implementada e validada neste bloco.
  Isso não representa validação dos demais componentes ou da suíte completa.
- Não se pode estimar quantos profissionais distintos existem nos registros
  sem ID nem somá-los automaticamente aos identificados. Uma política para
  contagens parciais, nulos e sinalizadores de qualidade exige decisão
  metodológica e revisão conjunta dos consumidores.
- A proteção nova não torna o pipeline transacional: `_executar_lote()` e
  `_executar_por_regioes()` gravam cadastro IBGE antes do CNES; esse cadastro
  inicializa oferta em zero. Uma falha posterior no CNES não desfaz essas
  gravações anteriores. Esse risco existente permanece fora deste bloco.
- Falhas genéricas de listagem/processamento ainda podem gerar cobertura
  parcial; ausência de registros ou cobertura incompleta ainda pode ser
  convertida em zero pelos consumidores existentes. A proteção implementada
  cobre especificamente a ausência de ID em registros CNES elegíveis.
- Não foram validados conteúdo de arquivos oficiais, unicidade do campo
  profissional na origem, cobertura temporal, dados já persistidos nem
  indicadores reais. As decisões metodológicas acima continuam pendentes.

Nenhum commit, push, merge ou pull request realizado. Execução encerrada no
Bloco 1 CNES; o Bloco 2 e o escopo SIA da checklist macro não foram iniciados.

## 5. Restrições

Não alterar a branch main.
Não executar gravações no Oracle compartilhado durante os testes.
Não registrar credenciais, senhas ou dados sensíveis.
Validar as correções antes de integrar alterações ao projeto principal.

## 6. Histórico

10/11/2026 — Auditoria estática concluída.
10/11/2026 — Iniciado o registro controlado das melhorias.

## 7. Encerramento do Bloco 1 — Contagem CNES

Data: **10/11/2026**.
Pendências trabalhadas: **DAD-03, DAD-04 e TST-02**.

Correção concluída: deduplicação municipal de identificadores CNES,
preservação dos registros sem ID em contagem separada e bloqueio de publicação
de contagens incompletas. Registros sem identificação não são presumidos como
profissionais distintos nem convertidos automaticamente em zero profissionais.

Evidência de validação: execução independente local de confirmação do comando:

```powershell
python -m unittest discover -s tests -p 'test_cnes*.py' -v
```

Resultado: **23 testes aprovados, 0 falhas, 0 erros**, sendo 12 testes da função
pura e 11 de integração com fontes sintéticas e operações de I/O simuladas.

| Pendência | Situação no encerramento |
|---|---|
| DAD-03 | Validada localmente com dados sintéticos. |
| DAD-04 | Parcialmente validada; permanecem pendências metodológicas. |
| TST-02 | Validada localmente com dados sintéticos, no escopo CNES deste bloco. |

Arquivos implementados e testados no Bloco 1:

- `src/ingestao/cnes_contagem.py` — resumo independente e deduplicação municipal.
- `src/ingestao/datasus_pr.py` — integração do resumo e propagação do bloqueio
  de contagens incompletas.
- `tests/test_cnes_contagem.py` — testes unitários com dados sintéticos.
- `tests/test_cnes_integracao.py` — testes de integração simulada do processamento
  e da consolidação CNES.

Limitações remanescentes: não foram executados testes com arquivos CNES reais;
a representação de dados incompletos no Oracle, no indicador e no índice ainda
exige definição metodológica; outras falhas de listagem ou processamento podem
continuar produzindo cobertura parcial. Permanecem também as limitações já
registradas na seção 4.1.

**Nenhuma alteração no Oracle.** Esta atualização acrescenta somente o
encerramento a este documento, preservando os registros anteriores. Não houve
alteração de código, testes ou outros documentos nesta atualização, nem commit,
push ou merge. O Bloco 2 não foi iniciado.

## 8. Bloco 2 — Integridade e atualização dos dados SIA/SUS (10/11/2026)

Pendências trabalhadas: **DAD-01, DAD-02, DAD-08, DAD-09, DAD-11 e DAD-12**.
Branch verificada antes das alterações: `feature/auditoria-eda-ml-georgia`.
Estado inicial limpo; HEAD `6e91862`, com o Bloco 1 CNES já registrado.
Todos os registros anteriores deste documento foram preservados.

### Diagnóstico e correções

- **DAD-01:** `_completar_grade()` imputava zero onde não havia registro.
  A implementação foi extraída para `completar_grade_sia()`: quantidade ausente
  permanece `pd.NA`, em coluna `Int64`, com `qualidade=ausente`. Somente uma
  quantidade zero explicitamente observada e válida gera zero observado.
  A presença de registro continua sem comprovar completude oficial.
- **DAD-09:** o agregador anterior convertia quantidades inválidas em zero,
  descartava zeros observados e arredondava frações. Agora valida inteiros
  não negativos, finitos e compatíveis com `NUMBER(12)`, incluindo o limite da
  soma municipal. Nulos, texto inválido, frações, negativos e estouros bloqueiam
  a publicação do arquivo com `SIAInvalidoError` e contadores agregados.
- **DAD-08:** competências usam formato canônico `AAAA-MM` e calendário válido.
  O nome completo do arquivo e `PA_CMP` (`AAAAMM`) são validados. Competência
  ausente, inválida ou divergente do arquivo não é substituída automaticamente.
  A janela de arquivos verifica lacunas internas e quantidade insuficiente de
  competências. O relatório da execução inclui lacunas municipais em relação
  à janela explicitamente selecionada, preservando a diferença entre ausência
  de observação e zero observado. Isso não define a janela oficial do DATASUS.
- `_competencias_completas()` deixa de certificar meses pela presença dos
  municípios e retorna conjunto vazio, sem consultar o banco. A retomada
  revalida as origens; não pula uma competência com base nos pares existentes.
  A repetição automática da ingestão como suposto complemento foi removida:
  baixar novamente o mesmo arquivo não comprova produção ausente.
- **DAD-11:** vários arquivos distintos de uma competência não são somados.
  O planejamento lança `SobreposicaoSIAError` antes do processamento; não se
  presume que sufixos indiquem partes disjuntas ou precedência de revisão.
  Uma seleção explícita de um candidato exige justificativa e preserva todas
  as alternativas e a justificativa no relatório. A escolha deve ser baseada
  em análise externa; o código não certifica qual arquivo é autoritativo.
  Repetição do mesmo nome na listagem não provoca processamento duplicado.
- A agregação continua somando microregistros válidos de um único arquivo.
  Não há deduplicação por conteúdo de município/procedimento/quantidade:
  registros idênticos podem representar produções distintas e não foi
  estabelecida uma chave confiável de microregistro.
- Para preservar a métrica já documentada, o adaptador exige `PA_QTDAPR`,
  `PA_MUNPCN`, `PA_PROC_ID` e `PA_CMP`. Os fallbacks para `PA_QTDPRO` e
  `PA_UFMUN` foram removidos: produção realizada e município do estabelecimento
  não substituem automaticamente produção aprovada e município de residência.
  A adoção de outras medidas/geografias exige uma decisão metodológica.

### Persistência, revisão e limites do esquema

- **DAD-02:** `planejar_revisao_sia()` compara snapshots fornecidos em memória
  e gera plano com ações `novo`, `inalterado` e `revisado`, quantidades, fontes
  e flags anteriores/propostas. O plano não executa SQL nem autoriza atualização.
- `gravar_sia_competencia()` mantém a assinatura e o retorno inteiro, preserva
  observações idênticas e insere somente pares novos. Mudança de quantidade,
  fonte ou flag gera `RevisaoSIAPendenteError` com o plano e impede toda a
  gravação daquela competência. Não há soma automática de pares duplicados,
  `UPDATE`, `DELETE` ou DDL no caminho SIA. A validação ocorre antes da conexão.
- O esquema atual exige `ATENDIMENTOS NOT NULL`. Somente linhas explicitamente
  marcadas como ausentes e com quantidade nula são omitidas da persistência;
  elas permanecem na grade e no relatório de qualidade. Nulo sem essa marcação,
  origem ausente, flag ambígua ou qualidade inválida bloqueia o lote. Não foi
  aplicada migração para persistir a ausência como uma observação desconhecida.
- **DAD-12:** a fonte genérica foi substituída pela origem efetivamente usada:
  arquivo, competência, filtro SIGTAP, campos de quantidade/município/competência,
  estado observado e versão `sia-v1` da validação. Fontes novas devem caber em
  240 bytes UTF-8 e não são truncadas. Fontes históricas são preservadas no plano,
  inclusive valores nulos ou textos antigos. Mudança apenas da fonte também
  exige revisão explícita.
- Contadores de registros lidos, filtrados, observados, zeros e inválidos ficam
  no resumo ou nos atributos do agregado. A orquestração retorna esses dados,
  a origem selecionada, as alternativas e a auditoria temporal, e prepara logs
  que distinguem municípios observados/ausentes sem certificar completude.
  A estrutura do banco não foi alterada para armazenar o relatório completo.

### Arquivos implementados e testados

| Arquivo | Responsabilidade |
|---|---|
| `src/ingestao/sia_qualidade.py` | Validação pura de competências/quantidades e agregação streaming auditável. |
| `src/ingestao/sia_planejamento.py` | Grade com ausências, calendário e escolha explícita de arquivos. |
| `src/ingestao/datasus_pr.py` | Adaptador DBF SIA com campos e validações explícitos. |
| `src/ingestao/baixar.py` | Orquestração SIA sem soma de arquivos nem inferência de completude pela grade. |
| `src/db/sia_revisao.py` | Preparação de candidatos e planejamento de revisões em memória. |
| `src/db/persistencia.py` | Persistência SIA conservadora e bloqueio de divergências. |
| `tests/test_sia_qualidade.py` | Quantidades, competências, agregação e contadores sintéticos. |
| `tests/test_sia_planejamento.py` | Ausência/zero, lacunas, origem e sobreposição de arquivos. |
| `tests/test_sia_persistencia.py` | Planos de revisão, idempotência e persistência com conexão simulada. |
| `tests/test_sia_integracao.py` | Adaptadores e orquestração com operações externas simuladas. |
| `docs/REGISTRO_MELHORIAS_GEORGIA.md` | Registro do escopo, evidências e limitações deste bloco. |

### Limitações e propostas não aplicadas

- A aplicação de revisões históricas permanece pendente: exige análise do plano,
  autorização específica e projeto de auditoria/versionamento e concorrência.
  O bloco disponibiliza o plano e bloqueia a sobrescrita, sem uma rotina
  operacional de atualização de históricos.
- Histórico sem candidato observado continua intacto e não recebe ação de
  exclusão nem linha de revisão no plano. Isso inclui zeros anteriormente
  imputados e registros que desapareçam de uma nova versão. Reconciliação
  desses casos e saneamento histórico exigem decisão metodológica separada.
- `gravar_sia()` valida localmente todos os meses antes da primeira conexão,
  mas o bloqueio de revisões e a transação são por competência. Não há uma
  transação global de todos os meses nem do pipeline IBGE/SIA/CNES.
- Lacunas e validações estruturais não comprovam completude, atualidade ou
  correção oficial. Não foram consultados arquivos oficiais para verificar
  diferenças entre `PA_CMP` e o mês do arquivo ou sobreposição real dos sufixos.
- Nome de arquivo e versão da validação não identificam o conteúdo exato de
  uma revisão DATASUS. Propõe-se manifesto com checksum, versão, datas de
  obtenção/publicação, relação entre arquivos e estatísticas de qualidade.
  Propõe-se também representar observação/ausência/invalidez e histórico de
  revisão explicitamente no banco. Nenhuma proposta estrutural foi aplicada.
- Contratos de leitura de treinamento, índice e dashboard foram preservados.
  Esses consumidores não foram alterados: `tratamento/limpar.py` ainda possui
  conversão de inválidos em zero; treino não valida lacunas em suas janelas;
  dashboard usa uma heurística de completude. O relatório SIA não torna esses
  consumidores validados, e a avaliação de séries incompletas fica pendente.
- Os riscos preexistentes de cadastro IBGE/CNES e de gravações anteriores à
  falha de outra etapa, documentados no Bloco 1, continuam fora desta correção.

Nenhum dado histórico foi alterado. Nenhuma conexão ou alteração no Oracle,
download DATASUS, pipeline completo, instalação, migração, commit, push, merge
ou pull request foi executado. O schema e os arquivos de dados foram preservados.

### Validação local executada e situação das pendências

Ambiente existente: Python 3.14.4 e pandas já disponível. Não houve instalação
ou alteração de ambiente. Os testes usam somente dados sintéticos; DBF,
listagens, disco, logs e conexões de persistência são substituídos por simuladores
antes da execução dos caminhos de integração. Importações que poderiam carregar
`.env` ou o Oracle real são substituídas antes de carregar os módulos testados.

Comandos executados na validação final:

```powershell
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
git diff --check
```

| Grupo | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| SIA — qualidade e agregação pura | 26 | 0 | 0 |
| SIA — grade e planejamento de arquivos | 28 | 0 | 0 |
| SIA — revisão e persistência simulada | 22 | 0 | 0 |
| SIA — adaptadores e orquestração simulada | 11 | 0 | 0 |
| **Total SIA** | **87** | **0** | **0** |
| Regressão CNES do Bloco 1 | 23 | 0 | 0 |
| **Total local selecionado** | **110** | **0** | **0** |

`git diff --check` passou. Comparação estrutural por AST contra `6e91862`
confirmou preservação de `_meses_recentes`, `_ibge7`, `mapa_ibge6_para_7`,
`ContagemCNESIncompletaError`, `processar_cnes_arquivo`,
`baixar_cnes_fisioterapeutas` e `_enriquecer_cnes`. O módulo de contagem e os dois
arquivos de testes CNES não têm alterações. A comparação do histórico documental
confirmou que todo o conteúdo anterior ao Bloco 2 permanece preservado.

Não foi executada a suíte completa: há testes antigos que consultam a API IBGE.
Não foram usados Oracle, arquivos DATASUS reais nem pipeline completo para
validar estas correções. Aprovação sintética não representa validação oficial.

| Pendência | Situação neste bloco |
|---|---|
| DAD-01 | Distinção entre ausência e zero observado validada localmente; persistência estruturada de ausências e saneamento histórico permanecem pendentes. |
| DAD-02 | Parcial: plano de revisão, idempotência e bloqueio de sobrescrita validados; aplicação de revisão histórica não implementada nem executada. |
| DAD-08 | Formatos, consistência, lacunas da janela e auditoria municipal validados localmente; completude oficial e adequação dos consumidores permanecem pendentes. |
| DAD-09 | Validação estrutural de quantidades e rejeição de registros inválidos validadas com dados sintéticos; sem validação de microdados reais. |
| DAD-11 | Investigação estática e proteção contra soma indevida validadas; sobreposição real e escolha autoritativa de arquivos não determinadas. |
| DAD-12 | Parcial: fonte específica e relatórios de qualidade validados; manifesto por conteúdo, versionamento e armazenamento completo da qualidade permanecem propostos. |

Execução encerrada no Bloco 2 SIA/SUS, sem iniciar alterações de treinamento,
previsões, índice ou dashboard.

## 9. Bloco 2 — Revisão corretiva e preparação VAL-01 (10/11/2026)

Continuação autorizada exclusivamente na branch
`feature/auditoria-eda-ml-georgia`, HEAD `6e91862`. A árvore inicial já continha
as alterações do Bloco 2 descritas na seção 8; elas foram preservadas e revistas.
A auditoria independente confirmou os 87 testes SIA da rodada anterior. Esses
testes verificam software e não constituem evidência empírica com dados reais.
As seções anteriores permanecem como histórico; os avanços abaixo substituem
especificamente as limitações da rodada anterior que foram corrigidas.

### Ajustes corretivos

1. **DAD-02 — atomicidade entre competências.** `_ingerir_sia()` reúne todas
   as grades municipais antes de chamar `gravar_sia()` uma única vez.
   Falha de leitura/validação de um arquivo posterior não envia competências
   anteriores à persistência. O caminho de persistência faz o preflight local
   de todos os meses, abre uma conexão com autocommit desabilitado, consulta e
   compara todas as competências antes da primeira inserção. Executa um lote
   de inserções novas e um commit, com rollback explícito em erro. Uma revisão
   posterior bloqueia todo o lote SIA. O wrapper por competência preserva a
   assinatura e o retorno inteiro. Logs de sucesso são preparados somente
   depois do retorno da persistência do lote completo.
2. **DAD-02/DAD-12 — produção versus metadados.** O plano agora diferencia
   `revisado` (quantidade), `metadados_alterados` (somente fonte) e
   `classificacao_alterada` (flag de simulação), além de `novo` e `inalterado`.
   Flags independentes preservam alterações simultâneas. Valores, fontes e
   flags anteriores/propostos são mantidos literalmente. Mudança apenas de
   origem não é descrita como alteração da produção, mas continua pendente
   de revisão de rastreabilidade, sem atualização automática ou descarte.
3. **DAD-01/DAD-02/DAD-08 — histórico sem nova observação.** O plano inclui
   `historico_sem_coleta` quando existe histórico no escopo, mas a nova coleta
   não apresenta uma observação correspondente. A quantidade proposta fica
   desconhecida, nunca zero. A fonte da coleta que declarou a ausência é
   preservada quando disponível. Sem histórico, uma ausência explícita aparece
   como `ausente`, sem ser inserida. Nenhuma dessas ações autoriza exclusão.
   O argumento `codigos_escopo` permite comparação explícita de snapshots;
   histórico fora do recorte não é considerado desaparecimento. Na ingestão,
   a grade bruta, incluindo ausências, fornece o escopo de cada competência.
   Snapshot vazio sem escopo não presume uma cobertura estadual completa.
4. **DAD-08/DAD-11/DAD-12 — custo e escopo de reprocessamento.** Sem opções
   adicionais, o padrão das N competências recentes continua disponível.
   `competencias_processar` e `justificativa_escopo` permitem revisão dirigida,
   inclusive de um mês antigo, com até `n_meses` competências solicitadas.
   `limite_arquivos` rejeita planos acima do limite antes de downloads ou
   processamento; a listagem remota ainda seria necessária na execução real.
   O relatório preserva meses fora do escopo, ambiguidades não processadas,
   escolhas, justificativas, limites e lacunas de calendário. Um subconjunto
   não contíguo não é rotulado como apto ao treinamento. Não foi implementado
   cache nem skip por nome/PK; isso exige manifesto de conteúdo e versão.
5. **Compatibilidade dos consumidores.** A matriz em
   `docs/COMPATIBILIDADE_SIA_BLOCO2.md` verifica tratamento, treinamento,
   índice, dashboard e a interrupção do pipeline. O contrato de colunas foi
   preservado; a compatibilidade semântica permanece condicionada à qualidade
   real. Lacunas podem ser tratadas como posições consecutivas pelo treino;
   tratamento/dashboard ainda possuem coerções para zero e heurística de
   completude. Previsões e índices antigos podem continuar disponíveis após
   um bloqueio. Nenhum consumidor analítico foi modificado ou executado.

A atomicidade implementada limita-se ao lote SIA de uma chamada. Não abrange
cadastro IBGE/CNES, logs posteriores ou todo o pipeline. Não houve teste de
transação no Oracle real. Concorrência, reconciliação histórica e aplicação de
revisões continuam pendentes; o código não executa UPDATE/DELETE/DDL no caminho
SIA nem aplica as revisões apresentadas no plano.

### VAL-01 — uso obrigatório de dados oficiais reais

**VAL-01 permanece pendente de execução e validação empírica.** A EDA, o
treinamento, a avaliação dos modelos e a validação empírica da Global Solution
deverão usar dados oficiais reais DATASUS/SIA, CNES e IBGE. Dados sintéticos
ficam restritos a testes de funcionamento do software e não comprovam qualidade
das bases, desempenho preditivo ou conclusões empíricas.

Foram preparados um plano reproduzível e consultas de auditoria para os dados
reais já existentes no Oracle. A execução deverá ocorrer somente após a revisão
do plano e autorização específica. Ela não poderá chamar ingestão, funções de
persistência, criação de schema, sequências de log, treino ou pipeline.
O procedimento será apresentado como consulta, não como saneamento de dados.

### Pendências remanescentes da revisão

- **DAD-01:** distinguir ausência, zero realmente observado e zero histórico
  imputado na base real; definir representação persistente da ausência sem
  alterar o esquema nesta rodada.
- **DAD-02:** revisar os planos por categoria e aprovar eventual aplicação
  futura com auditoria/versionamento; testar a atomicidade na infraestrutura
  em etapa autorizada e definir proteção de concorrência. Nada foi atualizado.
- **DAD-04:** mantém-se a pendência metodológica CNES registrada no Bloco 1;
  a contagem e os testes do Bloco 1 continuam preservados.
- **DAD-08:** auditar calendário e cobertura reais, definir janela/recorte e
  política para séries incompletas antes de liberar consumidores analíticos.
- **DAD-09:** verificar empiricamente distribuição, extremos, quantidades
  inválidas e coerência das observações reais; não remover extremos por regra
  estatística arbitrária.
- **DAD-11:** verificar a relação entre arquivos oficiais e eventual sobreposição
  real, sem inferir partição ou precedência por sufixos.
- **DAD-12:** comprovar linhagem e versões oficiais; propor manifesto/checksums,
  registro persistente completo de qualidade e vínculo com artefatos/modelos.
  Nome de arquivo, fonte textual e `simulado=0` não autenticam uma origem.
- **VAL-01:** revisar/autorizar e executar somente as consultas propostas;
  depois analisar o conjunto real e deliberar sobre o uso analítico. Não há
  resultado real de cobertura, zeros ou desempenho nesta revisão local.

Nenhuma conexão Oracle, consulta real, gravação ou alteração de dados foi feita.
Não foram executados ingestão, treinamento, pipeline completo, download,
instalação, migração, commit, push ou merge. Encerrada esta revisão corretiva,
novas implementações e execução real aguardam revisão independente e autorização.

### Plano VAL-01 apresentado para revisão, sem execução

Artefatos: [plano reproduzível](PLANO_VALIDACAO_REAL_VAL01.md) e
[consultas SELECT](../scripts/auditoria/val01_select.sql).
O SQL contém 17 consultas Q00–Q16, somente SELECT/CTE, sem DML, DDL, PL/SQL,
funções de aplicação, sequences ou bloqueio de linhas. Não há executor automático.
Guardas estáticas locais verificam comandos e funções permitidos. Isso não
equivale a executar ou validar a sintaxe no Oracle real.

Procedimento futuro, condicionado à revisão e autorização:

1. Definir recorte e binds `:inicio`/`:fim` (`AAAA-MM`) e `:uf_ibge`
   (`'41'` para Paraná ou NULL para todo o cadastro existente), justificar
   período e registrar localmente revisão, horários e hashes, sem credenciais.
2. Executar Q00 para validar parâmetros e Q01–Q02 para conferir objetos, tipos
   e restrições. Interromper se houver incompatibilidade, sem criar schema.
3. Executar individualmente Q03–Q16 para inventário, competências inválidas,
   duplicatas, órfãos, cobertura por município/mês, ausências, zeros armazenados,
   quantidades inválidas, distribuição/percentis, lacunas, diferenças mensais,
   fontes e coerência IBGE/CNES. Não inferir zero observado a partir de um zero
   histórico genérico nem completude oficial a partir do cadastro.
4. Preservar resultados e NULLs em artefatos locais com manifesto, parâmetros,
   hashes e exceções; não registrar logs no banco. Conferir procedência oficial
   e catálogo IBGE versionado com evidências já disponíveis e autorizadas.
5. Submeter resultados e decisões metodológicas antes de liberar EDA, treino,
   avaliação ou validação empírica. Essas etapas não integram a auditoria SELECT.

**Confirmado na revisão estática: o procedimento proposto não realiza escrita
no Oracle. Não foi executado.** Usar uma credencial de leitura já autorizada,
sem criar usuário ou conceder privilégios. Cada consulta observa um instante;
consultas distintas não garantem snapshot único com escritores concorrentes.
O plano documenta a necessidade de janela sem escritores ou mecanismo consistente
de leitura previamente aprovado, sem comandos transacionais no artefato.

### Arquivos alterados nesta revisão corretiva

- Produção: `src/db/sia_revisao.py`, `src/db/persistencia.py`,
  `src/ingestao/baixar.py` e `src/ingestao/sia_planejamento.py`.
- Regressões: `tests/test_sia_persistencia.py`, `tests/test_sia_integracao.py`,
  `tests/test_sia_planejamento.py`, `tests/test_sia_consumidores.py` e
  `tests/test_val01_select.py`.
- Procedimento: `scripts/auditoria/val01_select.sql`.
- Documentação: este registro, `docs/COMPATIBILIDADE_SIA_BLOCO2.md` e
  `docs/PLANO_VALIDACAO_REAL_VAL01.md`.

`datasus_pr.py`, o módulo de qualidade e seus testes ainda aparecem no conjunto
de alterações da rodada anterior do Bloco 2; não foram alterados por esta revisão.

### Testes locais executados e resultados

```powershell
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
python -m unittest discover -s tests -p 'test_val01_select.py' -v
git diff --check
```

| Grupo | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| SIA — qualidade pura | 26 | 0 | 0 |
| SIA — planejamento/grade/escopo | 35 | 0 | 0 |
| SIA — revisão/persistência atômica simulada | 38 | 0 | 0 |
| SIA — adaptadores/orquestração simulada | 15 | 0 | 0 |
| SIA — contratos/interrupção dos consumidores simulados | 2 | 0 | 0 |
| **Total SIA** | **116** | **0** | **0** |
| CNES — regressão do Bloco 1 | 23 | 0 | 0 |
| VAL-01 — guardas estáticas do SQL, sem conexão | 6 | 0 | 0 |
| **Total local selecionado** | **145** | **0** | **0** |

Regressões verificam revisão no segundo mês sem inserção no primeiro, todos os
SELECTs antes do INSERT simulado, commit único, rollback solicitado em falha,
metadados separados de produção, histórico sem coleta dentro do recorte,
proveniência de ausências, idempotência, limites/seleção e consumidores isolados.
Os testes de VAL-01 leem somente o arquivo SQL local, sem driver ou Oracle.
`git diff --check` passou; aviso de CRLF/LF no registro não é falha de validação.

Comparação AST com `6e91862` confirmou os sete blocos CNES antes verificados;
módulo de contagem e dois arquivos de testes CNES permanecem sem diff. O histórico
documental do commit também foi preservado. A suíte geral não foi executada,
pois testes antigos incluem chamadas reais à API IBGE.

As aprovações acima validam exclusivamente funcionamento de software com entradas
sintéticas e o conteúdo estático do plano. **VAL-01 não está validada**: origem,
cobertura, distribuição e desempenho sobre dados oficiais reais continuam sem
resultado empírico nesta rodada. Trabalho encerrado, aguardando revisão independente.

## 10. Bloco 3A — Tratamento e preparação do painel (10/11/2026)

Branch confirmada antes das alterações: `feature/auditoria-eda-ml-georgia`.
Estado inicial limpo; HEAD `7a17a32`, após a conclusão do Bloco 2.
Escopo recebido: seis problemas do tratamento e da leitura do painel. A mensagem
de requisitos terminou em "lacunas tempor"; foi solicitada complementação, sem
presumir autorização para outros blocos. As restrições anteriores de execução
local, preservação dos blocos anteriores e ausência de operações reais continuam.

### Diagnóstico e correção

- **DAD-01/DAD-09:** `fillna(0)` e `clip(lower=0)` foram removidos do tratamento.
  Quantidades ausentes e inválidas são diagnosticadas separadamente e bloqueiam
  a entrega do painel. Negativos, frações, booleanos, texto não numérico,
  não finitos e valores fora de `NUMBER(12)` não são corrigidos silenciosamente.
  Zeros presentes são preservados, sem inventar observações para pares ausentes.
- **DAD-08:** cobertura insuficiente deixa de ser somente aviso. A referência
  mínima é verificada em cada competência, não apenas pela união de municípios
  de todo o período. Um catálogo explícito também identifica municípios
  inteiramente ausentes e códigos fora do recorte, mesmo com contagem igual.
- Competências devem ser canônicas `AAAA-MM` e válidas no calendário; datas
  completas não são truncadas para mês. Duplicidades do par município/mês,
  inclusive idênticas, bloqueiam o painel sem deduplicação ou soma automática.
  Lacunas internas e séries municipais desalinhadas são identificadas. Período
  explícito também permite identificar ausências nas bordas da janela.
- **DAD-12:** `ler_painel()` agora usa `LEFT JOIN` ancorado no SIA. Registros sem
  cadastro não desaparecem na leitura. Município ausente/vazio e atributos
  municipais nulos são reportados e bloqueiam a preparação. O diagnóstico usa
  "cadastro ausente ou incompleto", pois nome nulo sozinho não prova um órfão.
- A flag `simulado` é preservada bruta na leitura do painel. Nulos, frações,
  valores diferentes de 0/1 e texto ambíguo não viram booleanos silenciosamente.
  A preparação rejeita registros declarados simulados. Os demais leitores
  mantêm sua conversão anterior; as rotinas de escrita não foram modificadas.
- `limpar.executar()` não importa nem chama `registrar_log`. A preparação
  pode operar com DataFrame fornecido ou leitor injetado, sem Oracle. O caminho
  legado sem argumentos continua disponível como leitura SELECT, com importação
  tardia da persistência; não foi executado contra banco real nesta rodada.
  Os critérios padrão são resolvidos após a leitura para respeitar o recorte
  carregado tardiamente pela configuração da conexão.

### Camada pura e contrato

`src/tratamento/painel.py` fornece:

- `auditar_painel()` retorna relatório sem alterar o DataFrame: contadores,
  ocorrências por posição ordinal da linha, pares duplicados/ausentes,
  municípios ausentes/fora do escopo, cobertura por competência e origem
  explícita ou inferida das referências. Valores brutos inválidos e rótulos
  do índice não são incluídos no diagnóstico.
- `preparar_painel()` entrega uma cópia validada e ordenada ou lança
  `PainelInvalidoError`, com diagnóstico no atributo `relatorio`. Não escreve,
  remove linhas ou cria registros. Normaliza apenas códigos e quantidades
  integrais previamente validados e flags válidas, mantendo as colunas do
  contrato e metadados independentes em `attrs['validacao_painel']`.

As referências podem ser fornecidas em `codigos_esperados`,
`competencias_esperadas` e `minimo_municipios`. Referências inválidas, vazias,
duplicadas ou calendário explicitamente descontínuo não silenciam erros.
Exemplo de uso futuro, com snapshot e referências reais já autorizados em memória:

```python
from src.tratamento.painel import auditar_painel, preparar_painel

criterios = {
    "codigos_esperados": codigos_do_catalogo_oficial,
    "competencias_esperadas": competencias_da_pesquisa,
}
diagnostico = auditar_painel(snapshot_real, **criterios)
painel = preparar_painel(snapshot_real, **criterios)  # bloqueia se houver problemas
```

Sem referência mensal, só o intervalo entre extremos observados é verificável.
Sem catálogo explícito, municípios inteiramente ausentes não são inferidos.
O adaptador legado usa o catálogo local dos 37 municípios quando o recorte é
Sudoeste. PR/BR ainda usam apenas os mínimos numéricos legados como guarda local,
não como catálogo oficial ou prova de identidade/completude. Códigos externos a
uma referência explícita não são filtrados silenciosamente: o painel bloqueia.

### Arquivos alterados

| Arquivo | Alteração |
|---|---|
| `src/tratamento/painel.py` | Novo módulo puro de auditoria e preparação. |
| `src/tratamento/limpar.py` | Adaptador sem escrita e validação bloqueante. |
| `src/db/persistencia.py` | LEFT JOIN e preservação de flags somente na leitura do painel. |
| `tests/test_painel_validacao.py` | Novo arquivo com testes da camada pura. |
| `tests/test_painel_leitura.py` | Novo arquivo de leitura SELECT simulada. |
| `tests/test_painel_tratamento.py` | Novo arquivo de testes do adaptador sem escrita. |
| `docs/REGISTRO_MELHORIAS_GEORGIA.md` | Registro deste bloco, preservando o histórico. |

Os três novos arquivos de testes foram confirmados inexistentes antes de serem
criados. `tests/test_tratamento.py` preexistente foi preservado; contém chamada
real à API IBGE e não foi executado.

### Testes locais executados

```powershell
python -m unittest discover -s tests -p 'test_painel*.py' -v
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
python -m unittest discover -s tests -p 'test_val01_select.py' -v
git diff --check
```

| Grupo | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| Preparação pura do painel | 40 | 0 | 0 |
| Leitura do painel com conexão SELECT simulada | 7 | 0 | 0 |
| Adaptador de tratamento isolado | 9 | 0 | 0 |
| **Total Bloco 3A** | **56** | **0** | **0** |
| Regressão SIA do Bloco 2 | 116 | 0 | 0 |
| Regressão CNES do Bloco 1 | 23 | 0 | 0 |
| Guardas estáticas do SQL VAL-01 | 6 | 0 | 0 |
| **Total local selecionado** | **201** | **0** | **0** |

Na revisão local foram corrigidos parâmetros escalares que geravam TypeError,
diagnóstico incompleto de painel vazio com referências e a ordem de resolução
da configuração no adaptador legado. Regressões específicas passaram após cada
ajuste. Os testes substituem driver, conexão, schema e `.env` antes dos imports
que poderiam acessar serviços; não usam Oracle, downloads ou dados reais.
Os testes estáticos de VAL-01 apenas leem o arquivo SQL local.

### Limitações e pendências remanescentes

- **VAL-01 continua pendente.** Os testes sintéticos verificam software, não
  procedência oficial, qualidade empírica, cobertura real ou desempenho de modelo.
  O procedimento de auditoria SELECT preparado no Bloco 2 não foi executado.
- Zero armazenado pode ter origem em imputação histórica. A preparação o
  preserva numericamente, mas não o certifica como produção realmente observada.
  Origem oficial e reconstrução da linhagem permanecem em DAD-01/DAD-12/VAL-01.
- A flag do painel é somente `s.simulado`; a flag e competência do cadastro
  municipal não são expostas no contrato atual. Não há certificação de origem
  IBGE/CNES apenas por uma flag SIA válida ou pela existência do cadastro.
- Atributos municipais são verificados quanto à ausência neste bloco; seus
  domínios, consistência das taxas e referências censitárias continuam sujeitos
  à auditoria real. Não foi alterada a metodologia CNES ou do índice.
- `treino.executar(None)` e o dashboard ainda podem ler `ler_painel()` diretamente
  e contornar esta preparação. O LEFT JOIN torna problemas visíveis, mas não
  corrige as interpretações desses consumidores. A adoção universal da validação,
  o comportamento do dashboard e os artefatos antigos permanecem pendentes.
- Catálogo exato PR/BR, janela oficial, política para ausências e critérios de
  inclusão analítica exigem referências aprovadas. Um painel validado com
  referências inferidas não equivale a uma competência oficialmente completa.

Nenhuma conexão, consulta ou escrita no Oracle foi executada. Não houve ingestão,
pipeline, treinamento real, download, instalação, migração, commit, push ou merge.
Os blocos CNES e SIA anteriores e seus testes foram preservados. Execução encerrada
no Bloco 3A, sem iniciar nova etapa analítica ou implementação de outros blocos.

### 10.1. Complementação dos requisitos completos do Bloco 3A (10/11/2026)

Recebida a versão integral dos requisitos, mantendo a mesma branch e o escopo
do Bloco 3A. As alterações anteriores, ainda sem commit, foram preservadas.
Esta complementação conclui os pontos de diagnóstico municipal, divergências
cadastrais, capacidade de até 36 meses e checklist VAL-01. O registro anterior
sobre a mensagem interrompida permanece como histórico, sem pendência de escopo.

**Diagnóstico enriquecido, versão `painel-v2`:**

- `cobertura_por_municipio` informa competências esperadas/presentes/ausentes,
  meses com quantidade válida, quantidade ausente/inválida e duplicidades. A
  cobertura por competência também distingue município com registro de município
  com quantidade numericamente válida. Presença de chave não comprova produção
  válida ou origem oficial; problemas mantêm o painel bloqueado.
- `divergencias_cadastrais` identifica campos e posições conflitantes para o
  mesmo código IBGE. O contrato atual repete um único snapshot municipal; a
  mistura de cadastros é bloqueada sem eleger o atributo correto. Uma futura
  série com atributos cadastrais realmente versionados exige contrato próprio;
  não se declara uma mudança temporal oficial como inválida por princípio.
- Representações numéricas equivalentes, como `1000`, `1000.0` e
  `Decimal('1000')`, são equivalentes apenas na comparação; os atributos
  originais são preservados. Nomes são comparados literalmente, sem padronização
  de caixa, acentos ou espaços. Textos em atributos numéricos, booleanos,
  não escalares e não finitos são reportados como cadastro inválido, sem coerção.
  Zeros legítimos não são rejeitados genericamente. Domínios e metodologias
  dos indicadores IBGE/CNES continuam sujeitos à validação real.
- O relatório distingue quantidade ausente em linha existente de par
  município/competência totalmente inexistente. Nenhuma dessas situações gera
  zero, duplicação, soma ou linha fabricada na saída.

**Preparação de séries de até 36 meses:**

- Testes cobrem todas as extensões de 1 a 36 meses e a escala sintética de
  399 municípios × 36 competências (14.364 linhas), com ordenação, zeros,
  passagem de ano, lacunas internas, bordas ausentes, duplicidades e painel vazio.
- Não foi definido um período fixo obrigatório, preenchido histórico ausente
  nem presumida a disponibilidade dos dados. O objeto `historico` no relatório
  registra meses observados/esperados, capacidade testada e disponibilidade real
  `nao_verificada`. Um único mês não é ampliado para 36 meses.
- Não houve consulta, download ou criação de dados de negócio para preencher
  os 36 meses. As entradas sintéticas verificam exclusivamente o software.

**Compatibilidade e checklist:**

- As 11 colunas do painel foram mantidas e o diagnóstico em `attrs` foi
  ampliado. A normalização validada e a ordenação continuam determinísticas.
  Nenhuma metodologia de treinamento, previsão ou índice foi alterada.
- Os apontamentos históricos do Bloco 2 sobre `INNER JOIN` e `fillna/clip`
  no tratamento foram superados pela implementação do Bloco 3A. Permanecem os
  impactos de leitores diretos do treino/dashboard, artefatos antigos, origem
  não demonstrada e ausência de referências oficiais completas.
- A checklist explícita foi acrescentada em
  `docs/PLANO_VALIDACAO_REAL_VAL01.md`, preservando o plano anterior. Preparação
  local e testes até 36 meses estão assinalados como concluídos; autorização de
  leitura, disponibilidade real, calendário/catálogo oficial, comprovação de
  origem e aceite empírico continuam abertos. **VAL-01 não está validada.**
  `SIMULADO=0` não comprova origem oficial. EDA, treino, avaliação e validação
  empírica continuam condicionados a dados reais oficiais DATASUS/CNES/IBGE.

**Arquivos adicionais desta complementação:**

- `src/tratamento/painel.py`: cadastro, diagnóstico municipal e histórico.
- `tests/test_painel_validacao.py`: atualização do contrato de diagnóstico
  enriquecido, preservando os cenários anteriores.
- `tests/test_painel_cadastro.py`: novo arquivo, 11 testes de cadastro/cobertura.
- `tests/test_painel_historico.py`: novo arquivo, 11 testes de séries históricas.
- `docs/PLANO_VALIDACAO_REAL_VAL01.md`: checklist de preparação e aceite real.
- `docs/REGISTRO_MELHORIAS_GEORGIA.md`: este complemento, sem excluir histórico.

Os dois arquivos novos de testes foram confirmados inexistentes antes da criação.
A rodada inicial apontou quatro falhas de assertions que esperavam exatamente os
campos antigos do relatório; os testes foram ajustados ao diagnóstico aditivo e
reexecutados, sem excluir cenários nem alterar observações para obter aprovação.

**Validação final executada:**

```powershell
python -m unittest discover -s tests -p 'test_painel*.py' -v
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
python -m unittest discover -s tests -p 'test_val01_select.py' -v
git diff --check
```

| Grupo | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| Camada pura do painel | 40 | 0 | 0 |
| Cadastro e cobertura municipal | 11 | 0 | 0 |
| Histórico de 1 a 36 meses | 11 | 0 | 0 |
| Leitura SELECT simulada | 7 | 0 | 0 |
| Adaptador de tratamento isolado | 9 | 0 | 0 |
| **Total do Bloco 3A** | **78** | **0** | **0** |
| Regressão SIA | 116 | 0 | 0 |
| Regressão CNES | 23 | 0 | 0 |
| Guardas estáticas VAL-01 | 6 | 0 | 0 |
| **Total local selecionado** | **223** | **0** | **0** |

Os comandos usam somente testes locais seguros e serviços substituídos; a suíte
geral com chamadas IBGE reais não foi executada. Os testes do SQL leem apenas
seu texto local. As pendências metodológicas e de validação empírica da seção 10
continuam abertas, com os avanços de software acima.

Nenhum dado real ou histórico foi alterado; nenhum acesso ao Oracle, download,
instalação, pipeline, treinamento real, migração, commit, push ou merge foi feito.
Bloco 3A encerrado, aguardando auditoria independente antes de outra etapa.

### 10.2. Correção complementar: limites e consistência municipal (10/11/2026)

A auditoria independente reproduziu os 78 testes anteriores do painel e
identificou que a validação de tipo e finitude ainda aceitava atributos
municipais fora de domínio e taxas incompatíveis com suas bases. Esta correção
complementa o Bloco 3A na branch `feature/auditoria-eda-ml-georgia`, preservando
os registros anteriores e os Blocos 1 e 2.

**Regras implementadas em `src/tratamento/painel.py`:**

| Atributo | Condição para liberação |
|---|---|
| População | Inteiro matemático estritamente positivo |
| Fisioterapeutas | Inteiro matemático não negativo |
| Percentual de idosos | Intervalo inclusivo de 0 a 100, conforme requisito |
| Latitude | Intervalo inclusivo de -90 a 90 |
| Longitude | Intervalo inclusivo de -180 a 180 |
| Fisioterapeutas por 10 mil habitantes | Não negativo e consistente com `fisioterapeutas / populacao * 10000` |

Os atributos continuam exigindo valores numéricos finitos. Representações
integrais equivalentes (`1000`, `1000.0`, `Decimal('1000')`) são aceitas sem
reescrever seus tipos ou valores. Textos, booleanos, frações nas contagens,
negativos indevidos e valores fora dos limites não são convertidos ou corrigidos.
Ausências permanecem diagnosticadas e bloqueantes; não geram zeros.

**Tolerância da taxa:** a ingestão existente em `baixar.py` arredonda a duas
casas e o schema declara `NUMBER(10,2)`. O erro absoluto máximo de arredondamento
é 0,005; acrescenta-se margem absoluta de 0,000000000001 para resíduos de
representação numérica. A tolerância total inclusiva é **0,005000000001**, sem
tolerância relativa. Não se arredonda a taxa recebida nem se recalcula a saída.
A comparação usa racionais exatos (`fractions.Fraction`) por multiplicação
cruzada, evitando divisão periódica e dependência da precisão global de Decimal.
Só é executada quando população, contagem e taxa estão presentes, finitas e
dentro de seus domínios. Uma taxa zero pode resultar de arredondamento com
contagem positiva; isso não converte ausência em zero nem certifica ausência
de oferta. Os testes incluem esse caso e desvios imediatamente além da margem.

**Diagnóstico e compatibilidade:** o relatório recebe, de forma aditiva,
`inconsistencias_atributos_municipais`, com posição ordinal (`registro`), código
IBGE validado quando disponível, campo e regra violada. Valores brutos e rótulos
do índice não são expostos. `criterio_taxa_10k` explicita fórmula e tolerância.
Essas falhas também entram em `ocorrencias.cadastro_invalido`, tornam `valido`
falso e fazem `preparar_painel()` lançar `PainelInvalidoError`, impedindo a
liberação. As 11 colunas, os valores municipais originais e as guardas de
ausência, cobertura, duplicidade, continuidade e divergência cadastral foram
preservados. Não houve mudança na metodologia de treinamento ou do índice.

**Arquivos desta correção complementar:**

- `src/tratamento/painel.py`: limites, integralidade, consistência e diagnóstico.
- `tests/test_painel_limites.py`: novo arquivo, confirmado inexistente antes da
  criação; 31 testes de limites válidos/inválidos, arredondamento, tipos, zeros,
  dependências inválidas/ausentes, preservação e bloqueio.
- `tests/test_painel_cadastro.py`: a fixture de municípios distintos já definia
  zero fisioterapeutas para o segundo município, mas mantinha taxa 10. A taxa
  sintética passa a zero para conservar o propósito original com bases coerentes.
  Nenhum dado real foi alterado ou cenário anterior removido.
- `docs/PLANO_VALIDACAO_REAL_VAL01.md`: complemento da checklist local e das
  pendências de unidade e de validação real.
- `docs/REGISTRO_MELHORIAS_GEORGIA.md`: este registro de encerramento.

**Testes locais executados com sucesso:**

```powershell
python -m unittest discover -s tests -p 'test_painel_limites.py' -v
python -m unittest discover -s tests -p 'test_painel*.py' -v
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
python -m unittest discover -s tests -p 'test_val01_select.py' -v
git diff --check
```

| Grupo (sem contar repetições) | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| Painel: 78 anteriores e 31 novos | 109 | 0 | 0 |
| Regressão SIA | 116 | 0 | 0 |
| Regressão CNES | 23 | 0 | 0 |
| Guardas estáticas do SQL VAL-01 | 6 | 0 | 0 |
| **Total local selecionado** | **254** | **0** | **0** |

A execução isolada dos novos testes teve 31 aprovados, sem falhas ou erros,
também incluídos nos 109 do painel. A rodada anterior de 78 testes continuou
aprovada. As verificações usam dados sintéticos ou serviços substituídos;
os testes SQL apenas inspecionam texto local, sem executá-lo no banco.

**Limitações e pendências:**

- Os limites e a coerência numérica foram validados localmente. **VAL-01
  permanece pendente** de dados reais oficiais e de auditoria autorizada.
  Nenhum teste sintético autentica procedência ou qualidade empírica.
- A ingestão IBGE existente calcula `pct_idosos` como proporção de 0 a 1 e o
  schema a descreve como proporção, enquanto o requisito desta correção pede
  limite de 0 a 100. Aplicou-se o limite solicitado sem multiplicar, dividir ou
  inferir a unidade. Valores 0,15 e 15 podem satisfazer a faixa; sua unidade e
  referência precisam de decisão metodológica e comprovação de origem antes
  do uso analítico. O SELECT Q14 já preparado usa a convenção de proporção;
  sua compatibilização permanece pendente e o SQL não foi alterado ou executado.
- Consistência da taxa não prova competência CNES/IBGE compatível, população
  oficial, deduplicação correta ou integridade de registros sem ID (DAD-04 e
  DAD-12). Essas evidências, zeros históricos e cobertura real continuam abertas.
- Leitores diretos de `ler_painel()` ainda podem contornar a preparação, como
  registrado anteriormente. O bloqueio atua na camada validada; adoção universal
  pelos consumidores continua fora desta correção.

Não houve acesso ao Oracle, ingestão, pipeline, treinamento, downloads,
instalações, migrações, commit, push ou merge. Bloco 3A encerrado novamente,
aguardando nova auditoria independente antes de qualquer outra implementação.

### 10.3. Unidade de idosos e apresentação percentual (10/11/2026)

A auditoria confirmou a unidade produzida por `http_ibge.py`: `pct_idosos` é
a proporção de residentes com 60 anos ou mais, calculada como idosos/população
e arredondada a seis casas. O esquema e o SELECT Q14 de VAL-01 já adotam essa
convenção. **O contrato interno passa a ser explicitamente o intervalo inclusivo
de 0 a 1. Esta decisão substitui a faixa de 0 a 100 e encerra a pendência de
definição da unidade de software registrada na seção 10.2.** Os registros
anteriores são mantidos como histórico; a procedência e a unidade efetivamente
usadas no acervo real ainda precisam de validação autorizada em VAL-01.

**Correções implementadas:**

- `src/tratamento/painel.py` valida `pct_idosos` exclusivamente entre 0 e 1,
  sem tolerância adicional, normalização ou conversão de escala. Zero e um são
  aceitos; negativos e valores superiores a um, inclusive 15 e 100, entram em
  `inconsistencias_atributos_municipais` com a regra `intervalo_0_1`, mantêm o
  painel inválido e bloqueiam sua preparação. O valor e o tipo originais são
  preservados. As demais validações municipais e a tolerância da taxa por
  10 mil habitantes continuam como na correção anterior.
- `src/dashboard/apresentacao.py` isola `preparar_ranking()`, uma função pura
  que seleciona e copia as colunas do ranking e multiplica a proporção por 100
  apenas nessa cópia. `src/dashboard/app.py` passa a usar essa função na tabela
  Streamlit: **0,15 aparece como 15 na coluna "% idosos"; 0 e 1 aparecem como
  0 e 100**. Não há preenchimento de ausências, arredondamento dos dados, mudança
  de filtros, alteração do índice calculado ou mutação da fonte. A cópia de
  apresentação não deve ser usada como entrada para cálculos ou persistência.

**Impactos e contratos dos consumidores:**

| Componente | Unidade/impacto deste ajuste |
|---|---|
| Ingestão IBGE (`http_ibge.py`) | Conserva idosos/população em 0–1; nenhuma mudança ou execução |
| Persistência e leitores Oracle | Conservam a proporção; sem alteração de dados, schema ou funções neste ajuste |
| Preparação do painel | Rejeita registros fora de 0–1, sem tentar identificar ou reescalar percentuais legados |
| Índice (`src/indice.py`) | Continua recebendo a proporção e usando sua padronização existente; nenhum recálculo ou mudança metodológica |
| Treinamento (`src/modelo/treino.py`) | Usa atendimentos, não esse atributo; variáveis e metodologia preservadas |
| Streamlit | Converte para escala percentual exclusivamente na tabela exibida |
| SQL VAL-01 Q14 | Já verifica 0–1; compatibilidade da regra estática confirmada, sem alteração ou execução do SQL |
| Dashboard React | Contrato de integração deve receber proporção 0–1 e formatar porcentagem uma única vez na apresentação |

A dashboard React não foi localizada neste checkout: a busca de arquivos locais,
inclusive ocultos fora de `.git`, não encontrou JS/JSX/TS/TSX ou `package.json`.
**Nenhuma alteração React foi realizada.** A revisão de sua implementação real
continua pendente. Ao consumir `pct_idosos`, deve exibir `0.15` como `15%`, usando
multiplicação por 100 ou um formatador percentual, sem aplicar ambos e sem
reenviar a escala exibida ao backend ou ao índice. Campos de API ou mocks com
percentuais já convertidos precisam de revisão explícita de contrato; não se
deve inferir a unidade pela magnitude ou corrigir dados silenciosamente.

**Arquivos modificados/criados neste ajuste:**

- `src/tratamento/painel.py`: domínio 0–1 e documentação da unidade.
- `src/dashboard/app.py`: uso da cópia de apresentação no ranking.
- `src/dashboard/apresentacao.py`: nova função pura de apresentação, após
  confirmar que o arquivo ainda não existia.
- `tests/test_painel_validacao.py` e `tests/test_painel_cadastro.py`: fixtures
  sintéticas antes em 10 agora em 0,10, mantendo o propósito de cada cenário.
- `tests/test_painel_limites.py`: fixture antes em 15 agora em 0,15, ampliação
  dos testes de extremos e quatro regressões adicionais sobre a proporção.
- `tests/test_dashboard_apresentacao.py`: novo arquivo, confirmado inexistente
  antes da criação; dez regressões de apresentação e isolamento da fonte.
- `docs/PLANO_VALIDACAO_REAL_VAL01.md`: decisão de unidade e aceite local.
- `docs/REGISTRO_MELHORIAS_GEORGIA.md`: este complemento, preservando o histórico.

As mudanças nas fixtures não transformam observações reais nem removem cenários
anteriores. Os testes incluem `float` e `Decimal`, valores imediatamente além
de 0 e 1, ausência de reescala, diagnóstico específico e divergência de duas
proporções válidas para o mesmo município. A apresentação cobre 0/0,15/1,
ausências, chamadas repetidas, filtros e preservação da entrada e dos demais
indicadores. Um teste executa somente o bloco Ranking real extraído por AST,
com Streamlit substituído por um stub; não importa nem inicializa `app.py`.

**Validação local executada:**

```powershell
python -m unittest discover -s tests -p 'test_painel*.py' -v
python -m unittest discover -s tests -p 'test_dashboard_apresentacao.py' -v
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
python -m unittest discover -s tests -p 'test_val01_select.py' -v
git diff --check
```

| Grupo (sem contar repetições) | Aprovados | Falhas | Erros |
|---|---:|---:|---:|
| Painel: 109 anteriores adaptados à unidade e 4 novos | 113 | 0 | 0 |
| Apresentação Streamlit isolada | 10 | 0 | 0 |
| Regressão SIA | 116 | 0 | 0 |
| Regressão CNES | 23 | 0 | 0 |
| Guardas estáticas do SQL VAL-01 | 6 | 0 | 0 |
| **Total local selecionado** | **268** | **0** | **0** |

**Limitações e pendências:** VAL-01 permanece aberta para comprovação de origem,
referências temporais, unidade e integridade do acervo real. Não houve validação
visual da aplicação Streamlit completa nem auditoria da React externa. Leitores
diretos do banco ainda podem contornar a camada de preparação; o helper de
apresentação não substitui a validação dos dados. As demais pendências de
cobertura, zeros históricos e qualidade CNES/SIA registradas anteriormente
permanecem abertas. Nenhum histórico real foi reescalado ou atualizado.

Trabalho restrito à branch `feature/auditoria-eda-ml-georgia`, sem acesso ao
Oracle, pipeline, ingestão, treinamento, download, instalação, commit, push ou
merge. Ajuste do Bloco 3A encerrado, aguardando auditoria independente.
