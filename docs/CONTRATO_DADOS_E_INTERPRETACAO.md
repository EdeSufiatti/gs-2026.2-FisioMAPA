# Contrato de dados e interpretação — FisioMAPA

Versão documental iniciada em 14/11/2026 e atualizada em 17/11/2026 após a validação técnica final. AT-07 identifica a reprodução independente de cadastro, carga e produtos EDA–Oracle–dashboard informada pela responsável e já integrada pelo PR #5. Esta revisão é exclusivamente documental: não altera Oracle/API, fórmulas, componentes ou artefatos. O [contrato técnico interno histórico](../config/contrato.md) permanece preservado; suas cláusulas sobre ausência de CSV, LSTM opcional/MAE-MAPE e recortes 37/399 não descrevem a rota canônica AT-07. O fluxo atual usa CSV versionado, treinamento com TensorFlow, MAE/RMSE e API com série de 397 municípios e cadastro de 399. Este documento especifica o significado dos indicadores; [execução e reprodução](EXECUCAO_E_REPRODUCAO.md), [resultados e metodologia](RESULTADOS_E_METODOLOGIA.md) e [testes e evidências](TESTES_E_EVIDENCIAS.md) detalham os procedimentos e suas fontes. O [guia gerencial](GUIA_INTERPRETACAO_GESTOR.md) descreve seu uso, e o [relatório](AUDITORIA_CONSOLIDADA_DADOS.md) preserva os diagnósticos históricos.

## Regras comuns e estado da integração

### Situação operacional validada — AT-07

A responsável informou a execução das cargas, treinamento, validação Oracle e dashboard na conta independente. O fluxo atual é [cadastro IBGE/CNES](../src/ingestao/cadastro_municipal.py) → [carga do CSV canônico](../src/ingestao/carga_eda.py) → [treinamento pelo protocolo do notebook 02](../src/modelo/treino_eda.py) → previsões e índice → API/React. O [procedimento de reprodução](EXECUCAO_E_REPRODUCAO.md) documenta essa sequência; nenhuma dessas etapas foi repetida nesta revisão. A integração Git da AT-07 está concluída: `99089e8`, PR #5, merge `987a2ae`; as correções finais B/C e de isolamento dos testes IBGE permanecem locais. A [validação Python de 17/11](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) aprovou 577 testes e 715 subtestes separados, com fontes externas simuladas; não é uma nova consulta ao Oracle.

| Produto | Resultado da execução validada informada |
| --- | --- |
| Cadastro municipal | 399 municípios PR, dez mesorregiões |
| Série SIA | 14.292 registros, 397 municípios, 36 competências (set/2023–ago/2026) |
| Valores SIA | 10.658 observados e 3.634 ausências preservadas como `NULL`, com `STATUS_DADO`; nenhum zero observado no CSV canônico |
| Previsões operacionais | 648 previsões para 216 municípios, ago–out/2026 |
| Municípios sem previsão e índice | 181 entre os 397 presentes na série SIA; Flórida e Rio Bom são os outros dois municípios do cadastro, fora dessa série |
| Índice territorial experimental | 216 municípios com previsão válida |

Flórida e Rio Bom permanecem no cadastro, sem registros SIA artificiais. O schema aceita `ATENDIMENTOS NULL` com `STATUS_DADO='sem_valor_exibido_tabnet'`; zero numérico observado e ausência têm estados distintos. O caso CNES de zero comprovado é descrito na ficha de `fisioterapeutas`.

As evidências versionadas [02_carga_sia.json](../assets/evidencias_alinhamento_eda/02_carga_sia.json), [03_treino.json](../assets/evidencias_alinhamento_eda/03_treino.json) e [resultados.json](../assets/evidencias_dashboard/resultados.json) registram o alinhamento e a homologação anteriores de 15/11/2026, com os mesmos totais SIA/previsões/índice; não são logs da reprodução posterior AT-07. A versão de `models/metricas.json` anteriormente registrada no Git declara 15/11/2026 às 20:14:07, código `17da34f`; a execução posterior declara 16/11/2026 às 20:34:24, código `669f84c`. Somente `gerado_em` e `commit_codigo` diferem; os demais resultados são iguais. O README e este contrato no commit AT-07 `99089e8` já associavam a versão posterior à reprodução informada pela responsável, sustentando sua candidatura ao futuro commit final, ainda não realizado nesta revisão, sem alterar os metadados originais. Já `03_treino.json` identifica outra execução, de 15/11/2026 às 11:46:15, código `bcae97d`. Igualdade de métricas não comprova identidade de treinamentos, pesos ou scalers; não foi localizado log bruto específico de 16/11 nem manifesto completo por ajuste. A [proveniência das métricas](RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas) reúne as fontes e a decisão. O log municipal real não está versionado. Essas referências não garantem resultados idênticos em futuras atualizações; PDF, vídeo e controles formais da entrega têm seus estados no [acompanhamento acadêmico](ACOMPANHAMENTO_ENTREGA_GS_2026_2.md).

**Histórico do lote 3 (14/11/2026):** `previsto_baseline=0` passou a ser preservado na persistência local; baseline ausente permaneceu NULL, sem usar o principal. Valores inválidos passaram a bloquear o lote antes da conexão. A proporção 60+ já exigia nove faixas; a validação também passou a conferir variável 93/Pessoas, período 2022, sexo total, declaração da idade total e duplicatas mesmo quando o valor estava ausente. Naquele lote não houve recálculo ou alteração do Oracle. A seção L da auditoria preserva o diagnóstico e o checklist daquela etapa; não descreve o estoque posterior da AT-07.

### Contrato mínimo de rastreabilidade operacional — proposta local v1

O sidecar completo continua sendo uma proposta para execução operacional futura autorizada, com identificação anterior ao processamento; essa pendência não significa que a integração EDA–Oracle esteja por executar. **Não foi criado um manifesto fictício para os resultados legados ou para a AT-07.** O verificador puro `scripts/auditoria/rastreabilidade_operacional.py::validar_manifesto_rodada` recebe um dicionário, sem acessar arquivos, modelos, Oracle ou API. O resultado verifica estrutura e declarações, nunca certifica execução ou origem oficial.

| Campo do sidecar | Conteúdo exigido e vínculo |
| --- | --- |
| `versao_contrato`, `rodada_id`, `gerado_em` | `fisiomapa-rodada-v1`, ID criado antes da execução e data com fuso. |
| `fonte` | `origem`, `versao`, `painel_sha256`, `codigo_sha256`; manifesto dos arquivos oficiais e parâmetros da extração acompanha a fonte. Hash de consulta não substitui hash do painel. |
| `modelos`, por ID | `familia`, `versao`, `parametros`, `transformacoes`, `inicio`/`fim` de treino e `coorte_treino_sha256`. Modelo aprendido exige `pesos_sha256` e `scalers_sha256`; lista vazia exige `normalizacao="nenhuma"`. Média móvel registra janela/regra, sem inventar pesos/scaler. |
| `avaliacao` | `inicio`, `fim`, `coorte_sha256`, `alvos_sha256`, `n_alvos`, `unidade`, `metricas`. Coorte precisa preservar códigos e chaves das observações junto de seu manifesto. |
| `avaliacao.metricas[]` | `modelo_id`, mesma coorte/alvos/número/unidade da avaliação e MAE; RMSE e MAPE quando aplicáveis. MAPE exige `n_alvos_mape`, exclusões explícitas e NULL se nenhum alvo válido; não é acurácia. |
| `previsoes` | `modelo_id`, `baseline_id` quando disponível, `inicio`, `fim`, `n_municipios`, `n_linhas`, `coorte_sha256`, `sha256` da saída; três competências consecutivas, distintas da avaliação. |
| `indice` | `sha256`, `previsoes_sha256`, `coorte_sha256`, `formula_versao`; a referência deve apontar à mesma saída e população municipal daquela rodada. Referências IBGE/CNES e pesos ficam no manifesto da fórmula/entradas. |
| `api`, quando observada | `rodada_id`, `indice_sha256`, `resposta_sha256`; endpoint/data da observação devem acompanhar a evidência da resposta. Sem observação, manter etapa não verificada. |

Um ID de modelo identifica **um ajuste**, não apenas uma família. Se houver refit prospectivo, ele recebe outro ID/pesos/scalers e período; métricas apontam ao modelo retrospectivo, previsões ao prospectivo. A relação entre ambos e a política de refit deve constar da versão metodológica, sem apresentar pesos prospectivos como aqueles avaliados. O mesmo município pode estar no treino e teste temporal; chaves de observações e cortes devem permitir auditar separação, e a mera igualdade de contagens não basta. O verificador confere datas/referências declaradas; inspeção dos arquivos e das chaves efetivas continua necessária.

Validação local não garante que os hashes declarados existam, que o modelo foi executado, que fonte seja oficial, que Oracle e arquivos sejam atômicos ou que a API implantada use a mesma rodada. Isso exige conferência independente de bytes/observações da execução e resultados do consumidor. As fixtures completas nos testes são sintéticas e não integram os dados reais.

**Plano de integração do sidecar, não executado:** gerar e preservar sidecars versionados; verificar falhas entre escrita de artefatos, previsões e índice em ambiente isolado; projetar vínculo Oracle por rodada e política de promoção/retorno; somente depois revisar produtor/consumidor e qualquer migração/campo público mediante autorização específica. Não sobrescrever histórico nem preencher `rodada_id` legado por proximidade de horários. Não mudar API pública ou schema para ativar esta proposta nesta revisão.

### Semântica não certificada no legado — histórico até 14/11/2026

Na antiga série Oracle, 1.546 pares em 235 municípios somavam CSV−Oracle=18.679, sempre positivo; a causa não foi identificada. O antecedente TabNet e seus parâmetros não foram localizados. Além de movimento/realização e instrumentos, o confronto entre **UF do arquivo PAPR** e o universo da extração por residência permanece hipótese histórica a verificar, sem prova de fluxo individual. A série foi substituída pelo CSV canônico, com igualdade par a par validada; isso não explica retroativamente as divergências anteriores.

O `models/metricas.json` examinado naquele acervo declarava LSTM/399 municípios, sem período/alvos/ID suficientes para identificar as 1.197 previsões ou vinculá-las à LSTM CSV. Esse diagnóstico permanece válido para os artefatos legados. O formato atual, presente nas duas versões identificadas acima, de 15/11 e 16/11/2026, registra `protocolo-notebook02-v1`, avaliação acadêmica e rodada operacional separadas, modelo principal `media_movel`, datas e commit; não deve ser descrito pelos metadados antigos. Aritmética conferida e métricas reproduzidas não validam o conceito assistencial nem equivalem a um manifesto completo por ajuste.

**Registro histórico de 14/11/2026, lote 2:** consultas somente leitura VAL-01 e conciliação foram realizadas; veja o [registro daquela etapa](AUDITORIA_CONSOLIDADA_DADOS.md#k-lote-2--conciliação-oracle-qd-01-e-reprodução-final--registro-histórico). Naquele momento: cadastro PR=399, SIA=14.364, previsões=1.197 (set–nov/2026) e índice=399; o cadastro global tinha 5.571 municípios. A fonte textual declarava população **2026**, Censo **2022**, CNES sem competência estruturada. Essas observações substituíam as reservas de “não consultado nesta rodada” do levantamento anterior, sem autenticar o conteúdo oficial; não descrevem o estado operacional AT-07.

Nos lotes 2/3, as correções locais retiraram zeros provisórios do cadastro IBGE, preservaram ausência no merge CNES e no bind municipal e interromperam obtenção CNES parcial. Não foram executadas contra Oracle naquela etapa; `fisioterapeutas`/taxa já aceitavam NULL, sem migração dessas colunas. Posteriormente, o alinhamento EDA passou a preservar NULL também na SIA, e a AT-07 utilizou o schema manual e a nova carga municipal. Nenhum saneamento retroativo dos backups históricos é pressuposto.

### Adequação de exposição por indicador

Esta matriz complementa as fichas de significado, fórmula, unidade, fonte, período, cobertura e limitações abaixo. **D** = adequado à descrição no recorte validado; **R** = depende de ressalvas e comprovação indicada; **I** = inadequado à interpretação assistencial atual. Uma exposição R não autoriza publicação enquanto sua condição estiver pendente.

| Indicador | Exposição e cobertura atual | Condição mínima de publicação além da ficha abaixo |
| --- | --- | --- |
| `qtd_aprovada` | D no recorte descritivo de 397 municípios, CSV e Oracle alinhados | Hash, processamento/residência declarados e ausências visíveis; identidade par a par não demonstra completude oficial ou necessidade assistencial. |
| `demanda_obs_3m` | R, painel Oracle; mai–jul/2026, com soma municipal somente quando os três valores existem | Três competências explícitas e grade válida; agosto/2026 fica isolado cautelarmente, com completude oficial não demonstrada. |
| `demanda_3m` | R, 216 municípios/ago–out/2026 | Três previsões ligadas à mesma rodada/modelo/cadastro, sem soma parcial. |
| `demanda_por_10k` | R, 216 municípios; I como necessidade populacional | Referências IBGE/numerador territorial e temporalmente compatíveis; diferenças entre anos e competências exigem ressalva. |
| `fisioterapeutas` | R, 399 armazenados; I como oferta SUS efetiva | Competência CNES, IDs/filtros/cobertura e origem de zeros documentados. |
| `fisios_por_10k` | R; I como acesso/capacidade | Todos os requisitos CNES e população positiva/compatível; aritmética isolada não basta. |
| `previsto` / `previsto_baseline` | R, 648 pares em 216 municípios; principal média móvel, auxiliar Ridge | Modelo/scaler/dados/corte/horizonte e avaliação rastreáveis; não confundir avaliação retrospectiva e previsão operacional. |
| MAE, RMSE, MAPE | D como avaliação retrospectiva identificada; R para avaliar previsões futuras | O JSON atual contém MAE/RMSE em `academico.metricas`; MAPE não é publicado pelo protocolo atual. Vínculo com ajustes e alvos continua necessário. |
| `indice_vazio` / `prioridade` | 216 índices; I como vazio ou prioridade assistencial; R como composição experimental | Fórmula e universo da rodada, pesos/cortes/limites visíveis e vínculo entre componentes; validade assistencial externa pendente. |

### Suficiência QD-01 no contrato descritivo

QD-01 é o identificador interno da avaliação de suficiência dos dados por pergunta, território e período; não é uma certificação oficial de qualidade ou um indicador clínico.

As classes são “Apto para análise descritiva”, “Interpretar com cautela” e “Não conclusivo”, sempre para **pergunta + município/região + período**. Na análise acadêmica QD-01, o contraste de duas janelas de seis meses exige 12 valores (172 aptos/225 não conclusivos); a história de 35 meses tem 130 integrais/267 parciais sob cautela; a elegibilidade do teste retrospectivo é 197 principais/18 complementares sob cautela/182 sem teste completo. Essas coortes não são a seleção operacional de 216 municípios. A pergunta com denominadores compatíveis continua não conclusiva para 397. Coorte regional apta não certifica universo regional. A regra está implementada e executada na EDA; suas classes e a tabela de encaminhamentos não estão integradas ao React, que apresenta disponibilidade de valores e janelas por outra regra. [O guia](GUIA_INTERPRETACAO_GESTOR.md) orienta a leitura.

O limiar de oito janelas é o protocolo histórico, não uma calibração de suficiência estatística. A descrição de trechos disponíveis não autoriza inferência sobre a trajetória integral. Nenhuma categoria indica confiança estatística, demanda reprimida, prioridade de contratação ou qualidade clínica.

### Evidência de consistência dos produtos armazenados

**Evidência histórica do lote 2 (14/11/2026):** na exportação daquele lote, os 399 índices coincidiram com o recálculo da fórmula e as faixas armazenadas; `demanda_3m` coincidiu com a soma das três previsões, com diferença máxima de representação ≈1,82×10⁻¹². A taxa prevista diferiu no máximo ≈0,000050, compatível com NUMBER(14,4). Taxa CNES e idosos coincidiram com o cadastro exportado. Isso resolveu a conferência aritmética **daquele snapshot local**, sem identificar seu modelo gerador ou certificar validade assistencial. Não é a contagem atual de índices.

**Retificação histórica no lote 3:** o risco `valor_baseline or previsto` foi corrigido localmente: zero é preservado, ausência vira NULL e inválido bloqueia antes da conexão. Naquele lote não houve saneamento das previsões armazenadas; não é possível inferir incidência histórica sem artefato anterior à persistência.

**Fluxo AT-07:** a carga SIA confere o hash antes da conexão e as contagens na transação da recarga; depois do commit relê os pares e registra o log. O treinamento confere o painel Oracle contra o CSV; na execução validada, gerou 648 previsões e calculou 216 índices a partir das previsões em memória e do cadastro. Artefatos, previsões, índice e logs são gravados em etapas/transações distintas, sem identificador transacional comum ou manifesto completo de hashes por ajuste. A API valida as fontes localmente e devolve o índice armazenado, sem recalcular sua fórmula a cada requisição. SELECTs individuais não constituem snapshot global; a rastreabilidade completa continua pendente.

Cada valor publicado deve acompanhar identificação da fonte/versão/hash, data da extração, referência temporal, território, unidade, cobertura, transformação e estado de validação. Atualização de um resultado exige preservar essas referências e verificar os consumidores. Não existe frequência automática certificada por esta auditoria.

O CSV de referência tem SHA-256 `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`, 397 municípios, setembro/2023–agosto/2026. Sua referência declarada é processamento, residência, SIGTAP 0302 e quantidade aprovada. Agosto está fora da análise principal. `carga_eda.py` carrega esse CSV no Oracle e confere identidade par a par; a API consulta o Oracle, sem importar o CSV a cada requisição nem integrar a tabela de encaminhamentos da EDA. A equivalência validada é desse contrato de bytes/pares, não uma autenticação independente dos antecedentes TabNet.

Ausência deve permanecer `null`/não disponível, acompanhada do motivo conhecido. Zero SIA exige observação numérica explícita e rastreável; zero CNES pode decorrer de cobertura municipal comprovada sem registros elegíveis, conforme a ficha abaixo. Não somar ausências como zero nem emitir taxas com denominador ausente, não positivo ou temporalmente incompatível. `simulado=false` não comprova procedência oficial. A API atual mantém procedência oficial, completude oficial e validação empírica como não verificadas, mesmo com o alinhamento ao CSV; `preliminares=[]` não certifica competências completas.

Códigos do CSV têm seis dígitos e os do Oracle/API sete. A correspondência exige catálogo validado, unicidade e cobertura, sem acrescentar um dígito arbitrariamente. Residência e localização de serviços são referências distintas. Mesorregiões históricas não devem receber o rótulo de região de saúde.

## Indicadores observados e descritivos

### `qtd_aprovada` / `atendimentos`

- **Exibição:** “Procedimentos de fisioterapia aprovados registrados”. **Descrição/unidade/cálculo:** quantidade de procedimentos, soma de quantidades aprovadas dentro do recorte; não é contagem de pessoas.
- **Fonte/tempo/território:** CSV SIA/SUS identificado acima, mês de processamento e município de residência, carregado no Oracle por `carga_eda.py` com SHA-256 fixado e comparação par a par. O extrator de microdados `datasus_pr.py`, preservado como rota alternativa/legada, usa `PA_QTDAPR`, `PA_MUNPCN`, procedimentos iniciados em 0302 e filtro de `PA_CMP` pelo mês do arquivo. A adequação desse filtro ao TabNet permanece questão histórica; ele não é a fonte da carga canônica AT-07.
- **Ausências:** 3.634 no CSV e na carga Oracle, com `ATENDIMENTOS NULL` e `STATUS_DADO='sem_valor_exibido_tabnet'`; nenhum zero numérico observado na fonte canônica. O schema atual aceita nulos e liga valor/status por restrição de integridade. A antiga coluna não nula pertence ao estado anterior ao alinhamento, não à reprodução validada.
- **Limites/não exibir:** não apresentar como pacientes, acesso, demanda reprimida ou atendimento ocorrido no mesmo mês. Não afirmar autenticidade de zero legado sem proveniência.
- **Atualização/Oracle:** nova extração requer versão, origem e política explícita de revisão; não sobrescrever o CSV nem usar o banco para completá-lo. A identidade da série atual com o CSV foi validada; a causa das divergências da série substituída permanece sem comprovação.

### `diferenca_equivalente`, `variacao_pct_equivalente` e diferenças adjacentes

- **Exibição:** “Diferença de produção registrada” e “Variação da produção registrada (%)”. **Cálculo/unidade:** B−A em procedimentos; 100×(B−A)/A em %. A comparação anual usa somas fevereiro–julho/2025 e fevereiro–julho/2026, nos mesmos 172 municípios; comparações adjacentes usam somente pares do mesmo município e meses consecutivos disponíveis.
- **Fonte/tempo/território:** CSV, processamento/residência; explicitar as duas janelas e a coorte. Resultados regionais somam somente sua parcela comparável, com n e universo visíveis.
- **Ausências:** suspender a comparação completa se faltar algum dos 12 valores; percentual indefinido quando A=0. Não atravessar lacunas temporais.
- **Limites/não exibir:** sem teste de significância ou causalidade; percentual grande com base pequena não mede urgência. Não comparar somas de conjuntos municipais diferentes como mudança homogênea.
- **Atualização/Oracle:** recalcular com a mesma regra após validar versão e cobertura. Não transplantar percentuais do CSV para séries Oracle sem equivalência demonstrada.

### `volume_observado`, disponibilidade e `encaminhamento_administrativo`

- **Exibição:** “Soma dos meses disponíveis”, “Meses com valor / 35” e “Conferência documental sugerida”. **Cálculo/unidade:** soma dos valores presentes com pelo menos uma observação; disponibilidade=100×n/35; maior lacuna=maior sequência de meses sem valor. Encaminhamento é texto determinístico, sem unidade ou pontuação de prioridade.
- **Fonte/tempo/território:** CSV, 397 municípios de residência, setembro/2023–julho/2026; contraste anual conforme seção anterior. Coorte histórica completa n=130.
- **Ausências:** preservar posição das lacunas; texto identifica ausências dentro e fora dos 12 valores. Ausência total não gera soma zero.
- **Limites/não exibir:** soma com exposições distintas não gera ranking de necessidade. Os seis grupos são descritores exclusivos; concentração ≥50% e sequências de sinais não são critérios assistenciais validados.
- **Atualização/Oracle:** atualizar junto da EDA, mantendo indicadores anteriores e controles de invariância. Tabela não exportada nem integrada à API; não presumir sua presença no banco.

### `demanda_obs_3m`

- **Exibição:** “Produção registrada nos três meses selecionados”. **Cálculo/unidade:** soma de `atendimentos` por município nas últimas três competências observadas não marcadas como incompletas; procedimentos/intervalo informado.
- **Fonte/tempo/território:** Oracle alinhado ao CSV canônico, com residência/processamento declarados, via `src/api/dados.py::montar_board`; meses em `meta.meses_obs_3`. Na execução validada, mai–jul/2026; agosto/2026 permanece isolado cautelarmente. A marca interna de mês incompleto não comprova sua completude ou incompletude oficial.
- **Ausências:** o painel aceita ausências declaradas, mas rejeita falta estrutural de pares, duplicidades e valores/status inválidos. A soma municipal dos três meses só é emitida com os três valores presentes; lacuna mantém `NULL`. Um resultado parcial não representa três meses completos oficiais, e intervalo menor deve ser identificado.
- **Limites/não exibir:** “observada” significa armazenada e validada localmente; não rotular “demanda” ou “três meses completos” oficiais sem comprovação.
- **Atualização/Oracle:** atualizar com o painel e suas datas; não confundir os últimos meses observados com os próximos meses previstos.

## Previsões e avaliação

### `previsto` / `previsto_baseline`

- **Exibição:** “Produção registrada prevista — modelo [nome]”. **Descrição/cálculo/unidade:** previsão mensal em procedimentos; `previsto_baseline` corresponde ao baseline Ridge no produtor atual. Não são observações nem pessoas.
- **Fonte/tempo/território:** produto derivado. O fluxo `treino_eda.py` usa o protocolo do notebook 02: avaliação retrospectiva mai–jul/2026 em 197 municípios/591 alvos e rodada operacional separada, com entrada mai–jul e saída ago–out/2026, em 216 municípios elegíveis na execução validada. O complemento acadêmico de 18 municípios permanece separado. A média móvel de três meses é o principal publicado, selecionado pelo menor MAE no teste principal; Ridge e LSTM ficam em colunas auxiliares. O fluxo anterior com procedimentos/escalas diferentes é histórico. Avaliação acadêmica e ajuste operacional são rodadas distintas; o comando atual preserva os artefatos operacionais. Protocolo e métricas reproduzidos não comprovam identidade de pesos/scalers entre os ajustes.
- **Ausências:** não fabricar previsões para entrada inelegível; flag de disponibilidade e motivo de supressão devem ser explícitos. Baseline é opcional: campo ausente/None/NA/NaN produz NULL no produtor local corrigido, enquanto zero numérico é válido. Não há substituição pelo principal; valores negativos/não finitos/textuais/booleanos são rejeitados antes da persistência.
- **Limites/não exibir:** não publicar como necessidade futura, fila, demanda reprimida, capacidade ou previsão com confiabilidade garantida. Suprimir quando não houver vínculo verificável entre modelo, dados, horizonte e avaliação; critérios quantitativos de supressão ainda precisam de validação.
- **Atualização/Oracle:** registrar modelo/pesos/scalers, hash da base, corte, municípios, versão e horizonte. A execução atual registra metodologia, datas, commit e diagnósticos das duas rodadas, mas não um vínculo transacional completo por hashes entre arquivos e tabelas. A falta de identificação do modelo das 1.197 previsões pertence ao acervo legado; não deve ser atribuída sem distinção às 648 previsões AT-07.

### `MAE`, `RMSE` e `MAPE`

- **Exibição:** “Erro absoluto médio (procedimentos)” e “Raiz do erro quadrático médio (procedimentos)”; MAPE deve ser “Erro percentual absoluto médio (%)”, nunca acurácia.
- **Cálculo/unidade:** MAE=média de |real−previsto|; RMSE=raiz da média de (real−previsto)², calculados na escala original. Como regra geral, MAPE=100×média de |erro/real| somente nos alvos observados diferentes de zero, exigindo número de alvos válidos e exclusões explícitas. O protocolo operacional atual publica MAE/RMSE, sem MAPE ou seus contadores; não inferi-los dos resultados antigos. MSE das curvas LSTM está na escala transformada e não é comparável numericamente aos erros originais.
- **Fonte/tempo/território:** notebook principal, mesmos 591 alvos em 197 municípios, maio–julho/2026: média móvel 212,60/603,81; LSTM 249,14/1.315,10; Ridge 328,64/1.649,72 (MAE/RMSE). Complemento: 54 alvos em 18 municípios, sem combinar as coortes. A LSTM não supera a média móvel no resultado agregado.
- **Ausências/limites/não exibir:** alvos ausentes inviabilizam sua avaliação. Não transformar MAE/RMSE em intervalo preditivo ou erro garantido individual. MAPE é indefinido nos zeros e instável em bases pequenas; informar quantidade de exclusões.
- **Atualização/Oracle:** as duas versões identificadas de `models/metricas.json`, de 15/11 e 16/11/2026, reproduzem, em `academico.metricas`, a avaliação do notebook 02 na escala original:

  | Modelo | MAE | RMSE |
  | --- | ---: | ---: |
  | Média móvel | 212,60 | 603,81 |
  | LSTM | 249,14 | 1.315,10 |
  | Ridge | 328,64 | 1.649,72 |

  A média móvel tem o menor MAE e gera a previsão publicada. São erros retrospectivos de mai–jul/2026; não medem o erro operacional de ago–out/2026, que não foi avaliado nesta reprodução. O JSON legado de 399 municípios declarava MAEs de 180,87 (média móvel), 200,46 (Ridge) e 209,35 (LSTM), sem RMSE/período/vínculo suficientes: esses números permanecem históricos, não são substituídos nem usados como comparação de evolução entre coortes diferentes. Igualdade das métricas atuais com o notebook não identifica necessariamente os mesmos ajustes treinados.

### `demanda_3m`

- **Exibição:** “Produção prevista para três meses”. **Cálculo/unidade:** Σ `previsto` dos três meses; procedimentos no trimestre de previsão.
- **Fonte/tempo/território:** `src/indice.py::calcular_indice_operacional`, chamado por `treino_eda.py` com `meses_previstos` explícitos; ago–out/2026 para os 216 municípios elegíveis na execução validada. O contrato antigo de `calcular_indice`, com três meses após o último observado do painel, é uma rota distinta. Não é necessariamente trimestre civil, e agosto observado parcial não é usado como corte completo.
- **Ausências:** produtor bloqueia mês faltante, duplicata, valor não finito/negativo ou município incompatível. Não calcular soma parcial.
- **Limites/não exibir:** não significa demanda futura total, pessoas ou necessidade não atendida. A conciliação local do lote 2 confirmou soma/horizonte do acervo exportado; a API continua sem repetir essa reconciliação aritmética para cada rodada carregada.
- **Atualização/Oracle:** exige a mesma rodada de previsões, corte e cadastro; nome interno preservado por compatibilidade. O React atual exibe “Procedimentos aprovados” e “Previstos (3 meses)”, sem apresentar esse campo como demanda reprimida.

### `demanda_por_10k`

- **Exibição:** “Produção prevista em três meses por 10 mil habitantes”. **Cálculo/unidade:** `demanda_3m`×10.000/população; procedimentos previstos/10 mil residentes/intervalo de três meses.
- **Fonte/tempo/território:** mesma previsão e cadastro populacional do índice; competência da previsão e ano populacional devem ser explicitados, com território compatível.
- **Ausências:** não calcular sem população positiva e validada ou com previsão incompleta.
- **Limites/não exibir:** não é taxa de pessoas necessitando atendimento nem taxa anual. O numerador Oracle atual segue a residência declarada no CSV; a população é um snapshot municipal, sem reconstrução anual. Permanecem as ressalvas de referência temporal e de diferença entre residência populacional e localização de serviços/CNES; alinhamento tabular não comprova acesso ou necessidade.
- **Atualização/Oracle:** recomputar na mesma versão da população e previsão; impedir publicação interpretativa enquanto referências temporais e semânticas estiverem sem comprovação.

## Denominadores e oferta

### `populacao`

- **Exibição:** “População residente — ano [referência]”. **Descrição/unidade:** residentes, inteiro positivo; não é produção. **Fonte/cálculo:** ingestão consulta IBGE agregado 6579, variável 9324, último elemento da lista de períodos retornada. A AT-07 coletou novamente os atributos IBGE, conforme validação informada; Q14 havia examinado somente os valores e a fonte Oracle do lote 2, sem nova extração.
- **Tempo/território:** na fonte histórica Q14, os 399 registros PR declaravam 2026. A rotina AT-07 identifica o ano da estimativa na fonte textual do novo cadastro; não há coluna específica para cada referência ou manifesto oficial completo que autentique a versão. Conferir o resumo de cada coleta, sem assumir que futuras execuções selecionem o mesmo ano.
- **Ausências:** sem imputação de população; ausência invalida taxas.
- **Limites/não exibir:** não apresentar a última estimativa como população observada em todos os 35 meses; não combinar com numerador de estabelecimento sem justificar o conceito.
- **Atualização/Oracle:** manter versão/ano e auditar revisão do cadastro; o join atual replica um snapshot municipal em todo o histórico, sem reconstruir denominadores anuais.

### `pct_idosos`

- **Exibição:** “Residentes com 60 anos ou mais — Censo 2022 (%)”. **Fonte/cálculo/unidade:** IBGE/SIDRA 9514, variável 93; soma de categorias de 60+ / total do mesmo Censo. Internamente proporção 0–1; multiplicar por 100 somente na apresentação, uma única vez.
- **Tempo/território:** 2022, município de residência, código IBGE de sete dígitos. Q14 conferiu valores armazenados e faixa 0–1 no lote 2, sem reproduzir a extração censitária; a coleta IBGE da AT-07 foi informada como completa, sem ausências. A validação atual verifica as nove faixas 60+, totais e dimensões SIDRA, preservando símbolos de indisponibilidade como ausência.
- **Ausências:** ausência bloqueia painel/índice; não inferir escala pela magnitude nem dividir automaticamente por 100.
- **Limites/não exibir:** proporção censitária não é estimativa atual de idosos nem medida de necessidade de fisioterapia. Não multiplicar por população de outro ano e chamar o resultado de contagem observada de idosos.
- **Atualização/Oracle:** preservar ano, categorias etárias, denominador e fonte. Não misturar versões ou tratar alterações de estimativa como mudança clínica.

### `fisioterapeutas`

- **Exibição:** “Identificadores profissionais distintos, CBO 2236, por município — competência [referência]”. **Fonte/cálculo/unidade:** CNES PF, IDs profissionais distintos dentro do município; não contagem de vínculos nem equivalentes de jornada. Mesmo profissional pode aparecer em municípios diferentes.
- **Tempo/território:** competência do arquivo CNES escolhido e município associado ao cadastro profissional/serviço; não residência do paciente. A insuficiência de competência estruturada foi constatada no estoque legado. A rotina AT-07 preserva arquivo/competência/URL nos metadados e resumos; o texto `FONTE` municipal contém arquivo e competência, sem a URL. Na coleta informada, `PFPR2609.dbc`, 2026-09. Isso não acrescenta coluna temporal específica ou manifesto completo ao Oracle.
- **Ausências no lote 2:** processador bloqueia registros filtrados sem ID; a correção local do lote 2 usa NA no cadastro IBGE e no merge sem correspondência, e None no bind municipal. Falha de obtenção/interpretação de uma UF interrompe a consolidação. Zero explícito recebido é preservado; ausência de registros não vira zero nesse fluxo. Um zero CNES legado foi encontrado no Paraná, sem origem reconstituída.
- **Regra municipal AT-07 — zero comprovado:** em [cadastro_municipal.py](../src/ingestao/cadastro_municipal.py), um município sem linha no agregado filtrado recebe `fisioterapeutas=0` somente se o diagnóstico do mesmo arquivo CNES comprovar pelo menos um registro municipal e nenhum registro da família CBO 2236. Sem cobertura verificável, com zero registros municipais no arquivo ou com ausência explícita na série, o valor permanece `NULL`. Contadores inválidos, arquivo divergente e contagens incompatíveis bloqueiam a integração. Registros elegíveis sem identificação continuam bloqueados pelo processador.
- **Rastreabilidade AT-07:** o cadastro preserva os diagnósticos de cobertura; `zeros_cnes_comprovados` identifica código IBGE, município, arquivo, competência, URL e contadores que justificam cada zero. Na coleta real informada na finalização da AT-07, Uniflor (4128302) apresentou 74 registros municipais e nenhum CBO 2236 em `PFPR2609.dbc`, competência 2026-09; o teste no repositório reproduz esse caso com dados simulados. Zero registros elegíveis nessa extração **não comprova inexistência de fisioterapeutas em atividade no município**, nem ausência de oferta SUS. **Atualização documental de 16/11/2026:** a responsável informou a validação funcional e a carga independente já realizadas. O [roteiro AT-07](../README.md#92-reprodução-independente-no-oracle-fiap-at-07) documenta essa sequência; esta tarefa não repetiu a coleta ou a carga. A pendência de autorização registrada na etapa anterior referia-se àquele momento. O log municipal real não está versionado; o teste simulado não o substitui. A consolidação final depende da revisão e autorização da responsável.
- **Limites/não exibir:** não denominar oferta SUS, profissionais disponíveis, capacidade ou serviços. Não somar contagens municipais como total estadual de pessoas únicas. Não inferir falta de oferta de um zero sem origem demonstrada.
- **Atualização/Oracle:** preservar competência, regra de ID, CBO e cobertura; validar filtros SUS, estabelecimentos e carga horária antes de indicadores de oferta efetiva. O cadastro atual não atende esses requisitos.

### `fisios_por_10k` e outras taxas por 10 mil

- **Exibição:** “Profissionais identificados no cadastro por 10 mil residentes — referências [CNES/IBGE]”. **Cálculo/unidade:** fisioterapeutas×10.000/população; profissionais cadastrados/10 mil residentes. O produtor arredonda a duas casas e o painel confere coerência com tolerância absoluta de 0,005000000001.
- **Fonte/tempo/território:** CNES e IBGE das duas seções anteriores; explicitar competência do estoque, ano populacional e diferença entre localização de serviços e residência.
- **Ausências:** sem numerador rastreável ou denominador positivo, não emitir taxa. Zero produzido por merge/persistência não demonstra ausência de profissionais.
- **Regra municipal AT-07:** zero CNES comprovado produz taxa zero somente com população válida e positiva; população ausente mantém a taxa `NULL`. `completo_para_pipeline` considera os seis atributos obrigatórios após essa distinção: zero comprovado conta como valor disponível, mas qualquer ausência legítima mantém o resultado `false`. O indicador de completude não certifica disponibilidade assistencial nem autoriza executar o pipeline.
- **Limites/não exibir:** aritmética correta não comprova compatibilidade temporal, oferta SUS ou acesso. Taxa de produção observada por 10 mil ainda não foi implementada na EDA por falta de denominadores compatíveis; não inventá-la com o cadastro atual.
- **Atualização/Oracle:** recomputar após validar ambos os componentes; evitar recálculo independente na interface com fontes ou arredondamentos diferentes. Validade assistencial não demonstrada.

## Índice experimental e faixas

### `indice_vazio`

- **Exibição:** “Índice territorial (experimental)”, com pontos relativos de 0 a 100. **Descrição/fonte:** composição em `src/indice.py`, calculada sobre cadastro e previsão validados localmente; não é diagnóstico de vazio assistencial.
- **Cálculo/unidade:** `b = z(demanda_por_10k) − z(fisios_por_10k) + 0,5×z(pct_idosos)`, com desvio populacional (`ddof=0`); série constante tem z=0. Índice=`100×(b−mínimo)/(máximo−mínimo)`, arredondado a uma casa. Quando b é constante, valor convencional 50. Unidade: pontos relativos à rodada, sem significado probabilístico.
- **Tempo/território:** três meses futuros + snapshots CNES/IBGE; comparação entre municípios presentes na mesma rodada. Alterar o conjunto ou seus extremos pode alterar o índice de um município sem mudar seus próprios dados.
- **Ausências:** o produtor operacional exige previsões completas para os três meses e atributos municipais válidos nos municípios incluídos. Sem previsão válida, não cria índice nem zero. Na AT-07, ausências SIA permanecem `NULL`, e zero CNES exige cobertura comprovada; a proveniência dos zeros do acervo legado continua sendo diagnóstico histórico separado.
- **Limites/não exibir:** pesos e composição não foram validados contra necessidade, filas, acesso ou desfechos independentes. Não usar “falta atendimento”, “vazio assistencial comprovado”, percentual de necessidade ou insuficiência. Não comparar pontos entre rodadas como uma escala absoluta. Uso assistencial/publicação sem ressalva está impedido; exibição experimental exige referências comprovadas e aviso explícito dos limites.
- **Atualização/Oracle:** o recálculo dos 399 índices exportados foi evidência histórica do lote 2. O fluxo AT-07 calculou 216 índices a partir das previsões da rodada em memória e do cadastro, preservando a chave interna. A API devolve valores armazenados sem repetir o cálculo. Vínculo completo por hashes de modelo/previsões/cadastro/coorte e identificador transacional comum entre arquivos e tabelas continuam pendentes; não presumir atomicidade global.

### `prioridade`

- **Exibição recomendada:** “Faixa do índice relativo da rodada”. **Fonte/cálculo/unidade:** `pd.cut` do índice arredondado, intervalos `(-0,1;33]`, `(33;66]`, `(66;100,1]`, rótulos internos `baixa`, `media`, `alta`. São categorias ordinais, não percentis e não grupos de mesmo tamanho.
- **Tempo/território:** mesmas referências do índice. Índice constante=50 gera `media` por convenção, sem demonstrar pressão intermediária real.
- **Ausências:** não criar faixa quando o índice não puder ser publicado validamente.
- **Limites/não exibir:** cortes não foram validados como prioridade assistencial, urgência, indicação de contratação ou distribuição de recursos. Não transmitir rótulo clínico a partir dessa categoria.
- **Atualização/Oracle:** recalcular junto do índice da mesma rodada; domínio válido não comprova coerência com o valor armazenado. Mudanças de rótulo/semântica precisam de revisão coordenada do produtor, persistência, API e consumidores.

## Pendências concretas nos consumidores

**Problemas históricos corrigidos no React, conferidos no código:** [MunDetail.tsx](../web/src/components/MunDetail.tsx) apresenta “Índice territorial (experimental)”, “Procedimentos aprovados”, “Previstos (3 meses)” e informa lacunas como não zero. [MapPanel.tsx](../web/src/components/MapPanel.tsx) usa o mesmo detalhe e identifica municípios sem índice. [App.tsx](../web/src/App.tsx) apresenta “Maiores índices (experimental)”, “Ranking (índice exp.)”, aviso de ausência de validade clínica e métricas acadêmicas separadas da rodada operacional. Os textos “falta atendimento aqui”, “Índice de vazio” e “Maiores vazios” pertencem ao diagnóstico anterior e não estão nesses componentes atuais. A referência histórica ao Streamlit não descreve a interface oficial FastAPI/React; não integra a reprodução AT-07.

**Limitações atuais comprovadas:** a API retorna HTTP 503 diante de inconsistências locais do painel/consumidores, mas não recalcula a fórmula do índice nem certifica uma rodada transacional única entre tabelas e `models/metricas.json`. Os metadados oficiais/empíricos continuam como não verificados, e a exibição CNES usa data de log de ingestão quando disponível, sem garantir competência estruturada visível para cada município. A ausência do sidecar completo permanece como lacuna de rastreabilidade; nenhuma dessas limitações deve ser confundida com erro de texto React já corrigido.

**Melhorias futuras:** integrar o manifesto por rodada e referências temporais mais estruturadas, além de validar utilidade assistencial com fontes independentes. Não são novos bloqueios à reprodução descritiva já informada; o produto continua experimental, sem autorizar conclusões clínicas. Esta revisão documental não alterou campos, componentes ou comportamento da aplicação.
