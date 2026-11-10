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
