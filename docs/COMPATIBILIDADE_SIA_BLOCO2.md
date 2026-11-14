# Compatibilidade dos consumidores SIA — revisão corretiva do Bloco 2

Data: 10/11/2026. Branch: `feature/auditoria-eda-ml-georgia`.

Esta análise estática examina os contratos e a interpretação dos dados SIA pelos
consumidores existentes. Não executa tratamento, treinamento, índice, dashboard,
ingestão, consultas ao Oracle ou downloads. Dados sintéticos podem verificar o
software, mas não validam empiricamente os dados, a EDA ou os modelos da Global
Solution. A exigência **VAL-01** depende de dados oficiais DATASUS, CNES e IBGE.

As referências de linha abaixo correspondem ao código inspecionado nesta revisão
e podem se deslocar. O nome de cada função identifica o ponto de forma estável.
O Bloco 1 permanece fora do escopo de alteração desta análise.

## Contrato SIA que deve ser preservado

- Uma quantidade observada e válida pode ser `0`; esse zero deve ser preservado.
- Ausência de registro não comprova ausência de produção. A grade de ingestão
  representa essa situação como `qualidade='ausente'` e quantidade `NA`.
- O esquema atual exige quantidade não nula; ausências são omitidas da inserção,
  sem criação de zeros artificiais. Consequentemente, uma leitura do banco pode
  trazer séries esparsas e não revela sozinha por que cada par está ausente.
- Uma quantidade ou competência inválida bloqueia a publicação; não deve virar
  zero, ser somada ou substituída silenciosamente.
- Presença de pares município/mês, inclusive para os 399 municípios, não
  certifica completude oficial, atualidade da versão ou autenticidade da origem.
- Revisões de produção e mudanças de metadados devem ser discriminadas no plano,
  preservando os valores anteriores. Nenhuma revisão ou exclusão histórica é
  autorizada por este documento.

`src/db/persistencia.py::ler_painel()` mantém o contrato existente de colunas:
`codigo_ibge`, `municipio`, `ano_mes`, `atendimentos`, `lat`, `lon`, `populacao`,
`pct_idosos`, `fisioterapeutas`, `fisios_por_10k`, `simulado`. As colunas auxiliares
de qualidade da grade não são acrescentadas ao painel por alteração de esquema.

## Matriz de compatibilidade

| Consumidor | Compatibilidade estrutural | Compatibilidade semântica e risco | Critério para liberação |
| --- | --- | --- | --- |
| `src/tratamento/limpar.py::executar()` | O painel existente continua com as colunas esperadas. Linhas ausentes não exigem coluna nova. | Apenas avisa quando há menos municípios que o recorte; não audita a sequência mensal de cada município. A coerção `to_numeric(...).fillna(0).clip(lower=0)` converteria nulos, textos inválidos e negativos em zero. O esquema SIA atual impede novos nulos persistidos, mas esse comportamento continua sendo um risco de entrada. | Auditar separadamente a matriz município/mês e a validade das quantidades antes do uso analítico. Não interpretar um aviso de cobertura parcial como autorização para imputação. |
| `src/modelo/treino.py::executar()` e `_janelas()` | O formato de entrada continua aceito para observações válidas. O módulo não recebe a coluna `qualidade` da ingestão. | Ordena `ano_mes` e monta janelas por posição, sem verificar meses consecutivos. Uma série janeiro/março/abril pode ser tratada como três meses consecutivos. Municípios com poucas observações são omitidos, alterando a população avaliada. | Definir recorte e período, registrar municípios excluídos e só formar janelas com continuidade comprovada ou método de ausência aprovado. Usar exclusivamente dados reais oficiais em treino e avaliação; os testes sintéticos não comprovam desempenho. |
| `src/indice.py::executar()` | As previsões e o cadastro municipal mantêm as colunas usadas no índice. O SIA não é lido diretamente. | O índice inclui municípios com previsão; municípios excluídos do treino não são recuperados pela junção. Não conhece cobertura SIA, versão do conjunto ou revisão pendente. Previsões e índices antigos podem continuar no banco após uma ingestão bloqueada. | Conferir cobertura dos municípios com previsões, período/horizonte e vínculo do artefato com o conjunto real auditado. Não divulgar um índice antigo como recalculado após bloqueio da ingestão. |
| `src/dashboard/app.py::competencias_status()` e exibição | As colunas de painel, previsão e índice permanecem disponíveis. | A heurística de volume abaixo de 30% da mediana classifica meses como preliminares e chama os demais de completos, sem comprovação oficial. `demanda_obs_3m` usa `fillna(0)`; a soma de uma seleção vazia no gráfico também produz zero. Somar três linhas observadas não garante três meses consecutivos nem cobertura integral. | Separar observação, ausência e completude verificada; definir comunicação de cobertura e competência antes de liberar uma apresentação empírica. O dashboard atual permanece com essas limitações documentadas. |
| `src/pipeline.py::executar()` | A sequência ingestão → tratamento → treino → índice mantém seus retornos. | Uma exceção da ingestão interrompe a sequência antes dos consumidores. Esse comportamento protege o fluxo encadeado, mas não bloqueia execuções isoladas dos consumidores e não invalida artefatos antigos. | Manter propagação do bloqueio e validar o conjunto real antes de autorizar etapas analíticas. Um retorno da ingestão sem revisão não certifica aptidão para treinamento. |

Referências do código inspecionado:

- `limpar.py::executar()`: cobertura, linhas 16–23; coerção de quantidades,
  linhas 27–30; gravação de log na linha 32.
- `treino.py::_janelas()`: linhas 43–50; grupos, ordenação e criação de janelas,
  linhas 82–87; persistência de previsões e artefatos, linhas 174–183.
- `indice.py::executar()`: agregação e junção a partir das previsões,
  linhas 23–28; persistência do índice, linhas 52–53.
- `app.py::competencias_status()`: linhas 92–101; demanda observada com
  preenchimento de zero, linhas 132–141; barra com soma da seleção, linha 210;
  rótulo de três meses completos, linha 280.
- `pipeline.py::executar()`: chamadas sequenciais, linhas 30–33.
- `persistencia.py::ler_painel()`: `JOIN` interno com cadastro municipal. Um
  registro SIA sem cadastro correspondente seria omitido da leitura; a auditoria
  SELECT precisa verificar órfãos antes de usar o painel como inventário total.

Não se modificam os consumidores nesta revisão. Corrigir as interpretações acima
exige definição metodológica e implementação posterior, após revisão independente.
Não há evidência de compatibilidade empírica apenas porque o contrato de colunas
foi preservado.

## Reprocessamento e custo de baixar todas as competências

No fluxo inspecionado, `_competencias_completas()` não certifica nenhum mês pelo
número de municípios e `_ingerir_sia()` planeja as últimas `n_meses` disponíveis,
processando cada arquivo selecionado novamente. O padrão `SIA_MESES` é nove em
`src/caminhos.py`. Mesmo um recorte municipal pequeno utiliza arquivos PAPR
estaduais. `processar_sia_arquivo()` baixa e expande um arquivo por vez, agrega em
memória e remove o microdado temporário; não existe cache permanente de conteúdo.
O modo por regiões processa o SIA estadual uma vez por competência, não uma vez
por mesorregião.

Esse comportamento pode repetir transferência, descompressão e leitura de nove
arquivos estaduais por execução, mesmo quando nenhuma quantidade muda. A
docstring do adaptador alerta que um DBF expandido pode superar 1 GB; não houve
medição de tamanho, tempo ou tráfego com dados reais nesta revisão. A vantagem
da revalidação é não confiar em pares previamente presentes como prova de versão
atual. Pular por nome de arquivo ou apenas pela chave municipal/mensal perderia
essa garantia de comparação.

Controle seguro a ser verificado nos testes locais da revisão:

1. Preservar o padrão de últimas N competências para compatibilidade, expondo o
   escopo efetivamente planejado no relatório.
2. Permitir `competencias_processar` explícitas, com competências válidas,
   presentes na listagem e `justificativa_escopo` registrada. Um subconjunto
   permite reprocessar um período delimitado; não representa uma janela apta
   para treino ou uma certificação de completude.
3. Impor `limite_arquivos` ao plano antes de processar qualquer arquivo. O limite
   controla a quantidade de arquivos; não estima bytes, duração ou atualidade.
4. Manter escolha explícita e justificada quando houver mais de uma origem por
   competência. Não somar alternativas nem inferir precedência por sufixo.
5. Tratar a atualidade da listagem e a completude oficial como não verificadas.
   Um manifesto futuro com checksum, versão, origem, transformação e escopo
   poderá justificar reaproveitamento; essa proposta não autoriza mudança de
   esquema nem download nesta revisão.

O processamento atômico das competências SIA deve reunir e validar o lote antes
de qualquer inserção. Isso aumenta a memória dos agregados mensais retidos, mas
não exige manter todos os DBFs. O limite de arquivos limita esse volume de
trabalho. A atomicidade SIA não implica atomicidade do cadastro IBGE/CNES,
dos logs ou do pipeline inteiro; esses fluxos continuam sujeitos às limitações
documentadas no registro de melhorias.

## Evidências locais pertinentes

Além das leituras estáticas, foram executados dois testes locais em
`tests/test_sia_consumidores.py`, por meio do comando:

```text
python -m unittest discover -s tests -p 'test_sia_consumidores.py' -v
```

Resultado: **2 aprovados, 0 falhas, 0 erros**. Um teste carrega somente a
orquestração do pipeline com todos os módulos de etapas e seus pacotes
substituídos, verificando que a revisão pendente impede chamar tratamento,
treinamento e índice. O outro carrega o getter de persistência sob um alias com
conexão falsa, DDL e dotenv bloqueados, verificando colunas, zero observado e
preservação de uma lacuna sem materializar linhas fictícias. Nenhuma etapa
analítica, configuração real, conexão Oracle ou cliente de rede é executado.
Essas verificações não declaram aptidão de séries lacunadas ao treino.

Os resultados de regressão da revisão completa estão registrados em
`docs/REGISTRO_MELHORIAS_GEORGIA.md` e se limitam ao funcionamento do software
com entradas sintéticas e serviços substituídos.

Os testes de regressão do Bloco 2 devem demonstrar, com conectores e serviços
falsos, bloqueio integral antes das inserções quando uma competência posterior
diverge; distinção entre revisão de quantidade e metadados; enumeração de
históricos ausentes da nova coleta; idempotência; preservação de zero observado;
rejeição de competência inválida; seleção explícita e limite antes do
processamento. O teste isolado da propagação de erro pelo pipeline mencionado
acima verifica chamadas substituídas sem executar treinamento.

Não executar toda a suíte indiscriminadamente: `tests/test_tratamento.py` e
parte de `tests/test_oracle_contrato.py` chamam o cliente IBGE real. Imports
diretos de consumidores também podem carregar configuração real; testes locais
devem substituir essas dependências antes da importação, como nos testes SIA de
integração. A existência desses testes anteriores não autoriza acessos externos.

## Critérios e pendências para VAL-01

O procedimento SELECT preparado para auditar o Oracle deve ser apresentado e
permanecer sem execução até a revisão do plano. A sessão e o usuário deverão
garantir ausência de escrita; não chamar `garantir_schema()`, funções de
persistência, ingestão, sequência de log ou scripts de migração.

Antes de liberar EDA, treino, avaliação de modelos e validação empírica:

1. Definir um recorte e calendário explícitos, incluindo meses inicial e final.
   Congelar o inventário/snapshot real usado e registrar data da extração,
   consultas, parâmetros e limitações de consistência entre consultas.
2. Auditar cobertura por competência e município, pares ausentes, duplicados,
   órfãos, competências inválidas e lacunas temporais. Comparar a grade esperada
   com a observada sem preencher ausências com zero e sem usar 399 como selo de
   completude oficial.
3. Separar zeros armazenados de ausências e quantidades inválidas. Um zero
   histórico com fonte genérica não comprova que foi observado no arquivo;
   pode exigir reconstrução da linhagem ou futura conferência oficial, sem
   alteração automática do histórico.
4. Examinar distribuição, extremos, totais e mudanças mensais dos atendimentos,
   registrando indícios a investigar. Um valor baixo ou alto não deve ser
   excluído ou classificado como incompleto somente por uma heurística.
5. Inventariar fontes SIA, CNES e IBGE, flags de simulação, cobertura do cadastro
   e datas disponíveis. `simulado=False` e texto de fonte são evidências
   declaradas pelo sistema; não bastam para autenticar ou versionar uma origem.
   Dados oficiais ausentes ou de origem não demonstrável são pendência VAL-01.
6. Definir a política metodológica para ausência, inclusão de municípios e
   janelas contínuas, bem como vínculo entre conjunto, previsões, métricas e
   índice. Registrar exclusões sem criar profissionais ou atendimentos fictícios.
7. Conduzir a EDA, o treinamento e a avaliação em uma etapa futura autorizada,
   usando exclusivamente dados oficiais reais. A auditoria SELECT identifica
   qualidade e cobertura; não executa essas etapas nem certifica desempenho.

Permanecem pendentes **DAD-01** (semântica de ausências e zeros históricos),
**DAD-02** (aprovação e aplicação futura de revisões), **DAD-08** (integridade
temporal real e aptidão dos consumidores), **DAD-09** (validade empírica das
quantidades), **DAD-11** (sobreposição real de arquivos), **DAD-12** (linhagem e
versões demonstráveis) e **VAL-01**. O registro principal detalha o que foi
validado localmente e o que continua sem comprovação real.
