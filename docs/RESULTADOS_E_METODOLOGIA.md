# Resultados e metodologia — FisioMAPA

Este documento reúne os resultados científicos e os detalhes metodológicos extraídos do README na revisão documental de 17/11/2026. As fontes são os arquivos e as saídas preservadas do projeto; não houve nova execução de notebooks, treinamento, ingestão ou consulta Oracle nesta revisão. O [README](../README.md) apresenta o projeto, e o [guia de execução](EXECUCAO_E_REPRODUCAO.md) concentra os procedimentos operacionais.

## Fontes, unidade de observação e qualidade

| Fonte | Uso no projeto | Referência local |
|---|---|---|
| IBGE Localidades e catálogo regional | Códigos, nomes e correspondências territoriais | [Ingestão IBGE](../src/ingestao/http_ibge.py) e [catálogo regional](../src/ingestao/mesorregioes_pr_map.py) |
| IBGE SIDRA, agregados 6579 e 9514; Malhas | População, proporção de idosos e coordenadas na trilha operacional | [Ingestão IBGE](../src/ingestao/http_ibge.py) |
| Sistema de Informações Ambulatoriais do SUS — SIA/DATASUS | Quantidade aprovada de procedimentos de fisioterapia, subgrupo SIGTAP 0302 | [CSV acadêmico](../data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv) e [extrator de microdados](../src/ingestao/datasus_pr.py) |
| Cadastro Nacional de Estabelecimentos de Saúde — CNES/DATASUS | Contagem cadastral de identificadores profissionais da família CBO 2236 | [Processador CNES](../src/ingestao/cnes_contagem.py) |

A unidade da série acadêmica é município de residência × mês de processamento × quantidade aprovada de procedimentos. Essa referência temporal e territorial é declarada no [manifesto de qualidade](../data/qualidade_datasus/manifesto_qualidade.json), cuja fonte antecedente informada é `sia_cnv_qbpr172611177_12_157_238.csv`. O antecedente não foi reaberto pela camada de qualidade; a declaração não substitui sua verificação independente. Mês de processamento difere de mês de atendimento, e residência não localiza automaticamente a oferta do serviço.

A base contém **397 municípios, 14.292 registros e 36 competências, de setembro/2023 a agosto/2026**: 10.658 quantidades positivas, 3.634 campos ausentes e nenhum zero numérico observado. Flórida e Rio Bom constam do catálogo de 399 municípios do Paraná, mas não do CSV; não foram criadas linhas artificiais. Ausência de município e ausência de valor em uma linha existente são situações distintas.

Um procedimento aprovado não identifica uma pessoa única; uma pessoa pode contribuir com vários procedimentos. Produção registrada não mede demanda assistencial, fila ou necessidade clínica individual. Campos vazios permanecem ausentes: a fonte não permite concluir se representam zero de produção ou informação não exibida. Os dados CNES descrevem cadastro e não comprovam disponibilidade efetiva para o SUS, jornada, capacidade ou acesso.

### Integridade dos arquivos

Os arquivos de referência são o [CSV canônico](../data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv), o [derivado de qualidade](../data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv) e seu [manifesto](../data/qualidade_datasus/manifesto_qualidade.json). O SHA-256 da fonte é:

~~~text
376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1
~~~

A exceção específica `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv -text !eol` em [.gitattributes](../.gitattributes) preserva os **720.910 bytes com quebras CRLF** da fonte; o derivado permanece em LF. A correção foi integrada pelo [PR #3](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/3), commit `70d93f0`. O relatório histórico da correção (registro histórico disponível no Git) registra igualdade tabular com a versão LF anterior e preservação do hash em três checkouts com configurações diferentes de `core.autocrlf`. Esses ensaios não equivalem à execução integral dos notebooks ou à reprodução do treinamento.

### Competências, ausências e comparabilidade

O recorte analítico principal usa **35 meses, até julho/2026**. Agosto permanece preservado e é examinado separadamente. O código e o JSON de métricas usam o identificador `competencia_incompleta_excluida`, mas a camada de qualidade registra que **a completude oficial de agosto/2026 não foi demonstrada**. A exclusão é uma decisão cautelar do protocolo, com adequação à modelagem sob investigação; volume baixo ou cobertura de linhas não comprovam uma competência oficialmente incompleta.

Em julho/2026, 306 municípios têm valor disponível, somando 209.335; em agosto, são 299, somando 87.822. A queda descritiva dessas somas, 58,05%, mistura grupos diferentes. Nos 260 municípios observados nos dois meses, as somas são 205.741 e 87.498, redução de 57,47%; 46 aparecem somente em julho e 39 somente em agosto. No grupo comum, 79 apresentam redução de pelo menos 50%. Esses resultados orientam conferência, sem demonstrar queda da necessidade assistencial ou causa da mudança.

A camada de qualidade compara apenas meses adjacentes do mesmo município com ambos os valores disponíveis. O percentual requer base anterior positiva; não se atravessam lacunas em busca de um valor anterior. A variação de pelo menos 50% é uma convenção descritiva, não um teste de significância ou diagnóstico de erro. Os critérios completos estão na [documentação da qualidade](qualidade_datasus_csv.md).

O planejamento temporal da ingestão identifica lacunas e exige escolhas explícitas diante de arquivos ambíguos; não certifica completude oficial ou atualidade da listagem. Guardas de revisão e persistência não incorporam automaticamente todas as revisões posteriores do DATASUS. O monitoramento durável de fontes, versões e diferenças continua como evolução futura; uma nova execução exige verificação de origem, período e política de revisão.

## Resultados descritivos e aplicações para a gestão

Os resultados abaixo foram conferidos anteriormente no código, nas interpretações e nas saídas preservadas da [análise exploratória de dados — EDA](../notebooks/01_crisp_dm_eda.ipynb). Os totais centrais também foram reconferidos por leitura independente do CSV naquela revisão; essa conferência não foi repetida nesta etapa documental.

### Coortes e resultados municipais

| Resultado efetivo | Período e denominador | Aplicação para investigação |
|---|---|---|
| 397 municípios, 14.292 registros e 3.634 ausências | Fonte integral, set/2023–ago/2026 | Distinguir presença da linha de disponibilidade do valor |
| 130 municípios com todos os 35 meses observados | Set/2023–jul/2026 | Acompanhar um grupo fixo, sem mudanças de composição |
| **−2,81%**: 1.204.439 → 1.170.586 procedimentos | Fev–jul/2025 versus fev–jul/2026; mesmos 172 municípios com os 12 valores | Investigar mudança em períodos equivalentes; 225 municípios ficam fora desse contraste |
| Dez maiores concentram **61,75%** do volume | Coorte de 130 municípios, 35 meses: 4.183.507 de 6.774.636 procedimentos | Investigar a concentração dos registros |
| Curitiba: **+128.997 (+53,30%)** | Mesmo contraste anual: 242.004 → 371.001 | Conferir competências e contexto local; elevação nos seis pares mensais |
| Almirante Tamandaré: **−28.037 (−79,24%)** | Mesmo contraste anual: 35.383 → 7.346 | Conferir a redução recorrente e os processos administrativos associados |
| 397 encaminhamentos documentais | Um texto por município, com evidência, período e limitação | Organizar casos para esclarecimento e acompanhamento |

A comparação dos seis pares mensais classifica os 397 municípios em 25 com redução em todos os pares, 19 com elevação, 17 com concentração de pelo menos metade do movimento em um mês, 110 com outras combinações, um sem diferença e 225 com comparação incompleta. São categorias de conferência documental.

A **avaliação de qualidade e suficiência dos dados por pergunta (QD-01)** distingue “Apto para análise descritiva”, “Interpretar com cautela” e “Não conclusivo”. O identificador é mantido para localizar as tabelas do notebook; não representa um escore clínico ou de confiança estatística.

| Pergunta | Coorte e condição |
|---|---|
| História integral de 35 meses | 130 completos; 267 com histórico parcial, sob cautela |
| Contraste fev–jul/2025 versus fev–jul/2026 | 172 com os 12 valores; 225 sem comparação completa |
| Teste preditivo retrospectivo | 197 no teste principal; 18 complementares; 182 sem teste completo |
| Taxas assistenciais com denominadores compatíveis | Não conclusivas para os 397 municípios no recorte acadêmico |

Os grupos respondem a perguntas diferentes. Exigir completude favorece municípios com registro contínuo; uma soma de períodos disponíveis pode reunir meses distintos em cada município. Nem variação entre pontas nem recorrência em seis pares demonstram tendência estrutural, sazonalidade estável ou causalidade. A tabela de suficiência e os 397 encaminhamentos estão implementados na EDA, sem integração automática ao React.

### Dez mesorregiões históricas do IBGE

A seção 4.6 da EDA associa os 397 municípios às dez mesorregiões por meio do [catálogo local](../src/ingestao/mesorregioes_pr_map.py). A correspondência IBGE7–IBGE6 é unívoca no catálogo de 399 municípios; a junção conserva as 13.895 linhas dos 35 meses. O notebook registra conferência anterior das associações contra o IBGE em 14/11/2026. Não houve nova consulta externa nesta revisão.

| Mesorregião | Municípios na fonte / catálogo | Comparáveis em fev–jul, 2025/2026 | Variação da soma na coorte comparável |
|---|---:|---:|---:|
| Centro Ocidental Paranaense | 25 / 25 | 13 | −1,55% |
| Centro Oriental Paranaense | 14 / 14 | 7 | −11,75% |
| Centro-Sul Paranaense | 29 / 29 | 18 | −39,47% |
| Metropolitana de Curitiba | 37 / 37 | 30 | +13,97% |
| Noroeste Paranaense | 61 / 61 | 16 | −13,92% |
| Norte Central Paranaense | 77 / 79 | 29 | −5,92% |
| Norte Pioneiro Paranaense | 46 / 46 | 10 | −52,56% |
| Oeste Paranaense | 50 / 50 | 23 | +1,84% |
| Sudeste Paranaense | 21 / 21 | 10 | −18,54% |
| Sudoeste Paranaense | 37 / 37 | 16 | −11,80% |
| **Total** | **397 / 399** | **172** | **−2,81% sobre as somas totais** |

Os percentuais regionais não devem ser promediados para obter a variação total. Na Metropolitana de Curitiba, o aumento líquido de 61.220 procedimentos reúne +128.997 em Curitiba e −67.777 nos outros 29 municípios comparáveis. No Norte Pioneiro, a queda de 27.614 refere-se a apenas dez dos 46 municípios da fonte; a cobertura limita extrapolações.

Na coorte histórica de 130 completos, a Metropolitana de Curitiba reúne 37,47% do volume, com 27 municípios; Curitiba responde por 59,19% dessa parcela regional. São denominadores diferentes dos usados no contraste anual. Flórida e Rio Bom pertencem ao catálogo do Norte Central, mas não ao CSV.

Essa classificação usa **mesorregiões históricas**, distintas da divisão geográfica do IBGE de 2017 e das regiões/macrorregiões de saúde do SUS. A integração com a regionalização assistencial permanece futura.

### Da evidência ao encaminhamento

O gestor pode consultar município ou mesorregião, conferir os meses disponíveis e localizar quais territórios contribuem para uma mudança. O encaminhamento proposto é solicitar contexto às equipes locais sobre divulgação, registros e fluxos e acompanhar a resposta em períodos posteriores. Os gráficos e os casos estão nas seções 3, 4 e 6 da EDA e no [guia de interpretação](GUIA_INTERPRETACAO_GESTOR.md).

A contribuição demonstrada é organizar uma análise auditável. Utilidade no trabalho, redução de tempo, melhoria assistencial e redução de desigualdades exigem avaliação própria; não foram medidas pelos totais descritivos.

## Participação da IA e avaliação preditiva

### Modelos e protocolo acadêmico

Foram comparadas uma rede neural recorrente **LSTM (Long Short-Term Memory)**, regressão **Ridge** e **média móvel**. A LSTM foi implementada e avaliada; a média móvel é uma referência estatística simples, sem rede neural. O mérito acadêmico da comparação é verificar o erro de abordagens com complexidades diferentes nas mesmas observações.

O [notebook de treinamento](../notebooks/02_treinamento_lstm_auditoria.ipynb) usa os 35 meses até julho/2026, preservando ausências. Cada janela reúne **três meses de entrada para estimar os três seguintes**. A seleção registrada é: 397 históricos → 252 com maio–julho/2026 observados → 215 com fevereiro–julho completos → 197 com pelo menos oito janelas completas até abril/2026. Os 18 restantes têm teste completo, mas histórico abaixo desse mínimo, e são avaliados separadamente. A seleção usa disponibilidade de meses futuros no teste, caracterizando um protocolo retrospectivo.

| Etapa | Período-alvo e quantidade |
|---|---|
| Janelas históricas de seleção | 4.622, último alvo até abril/2026 |
| Ajuste efetivo | 4.066 janelas, alvos até janeiro/2026 |
| Validação | 187 janelas, alvos fevereiro–abril/2026 |
| Janelas intermediárias excluídas | 369, evitando sobreposição dos períodos-alvo de ajuste e validação |
| Teste principal | Entrada fevereiro–abril; alvos maio–julho/2026; 197 municípios e 591 observações por modelo |

A transformação `log1p` e o StandardScaler final são ajustados às entradas do conjunto de ajuste. A LSTM usa 16 unidades, Dense(3), Adam com taxa 0,001, perda MSE, até 50 épocas, batch 32 e semente 42; EarlyStopping monitora `val_loss`, com paciência sete e restauração dos melhores pesos. A validação não participa dos gradientes. A Ridge usa α=1 e entradas normalizadas; a média móvel calcula a média aritmética dos três valores de entrada na escala original e repete esse valor no horizonte. Janelas compartilham observações; separação temporal não implica independência estatística.

O [protocolo operacional alinhado](../src/modelo/protocolo_eda.py) registra os cortes e as transformações; a [rotina de treinamento](../src/modelo/treino_eda.py) compara o teste acadêmico e escolhe o menor MAE. No caminho padrão com LSTM habilitada, TensorFlow é importado diretamente: **não há fallback automático operacional para Ridge quando TensorFlow estiver ausente**. A avaliação sem LSTM é uma opção explícita do código, não comprovação de equivalência com o experimento completo.

### Resultados preservados

MAE é o erro absoluto médio; RMSE é a raiz do erro quadrático médio. Ambos estão na escala original, em procedimentos aprovados por observação municipal mensal, e menor valor indica menor erro nesse recorte. RMSE dá maior peso aos erros grandes. Nenhuma das métricas é acurácia, limite garantido do erro municipal ou intervalo preditivo.

**Teste principal — 197 municípios, 591 observações por modelo, maio–julho/2026:**

| Modelo | MAE | RMSE |
|---|---:|---:|
| Média móvel | **212,60** | **603,81** |
| LSTM | 249,14 | 1.315,10 |
| Ridge | 328,64 | 1.649,72 |

A média móvel teve os menores erros agregados; a LSTM não venceu essa comparação. As métricas são confirmadas nas saídas preservadas do notebook, em [models/metricas.json](../models/metricas.json) e na [evidência de treinamento](../assets/evidencias_alinhamento_eda/03_treino.json), com as distinções de proveniência abaixo.

**Avaliação complementar — 18 municípios, 54 observações por modelo, maio–julho/2026:**

| Modelo | MAE | RMSE |
|---|---:|---:|
| Média móvel | **14,89** | **36,84** |
| Ridge | 16,26 | 37,88 |
| LSTM | 16,56 | 38,44 |

O complemento reutilizou modelos e transformadores do experimento, sem novo ajuste naquele protocolo. A cobertura retrospectiva alcança 215 municípios em **dois grupos distintos**; não se combinam seus erros nem se presume comparabilidade direta de composição e volume. Os 18 não foram incorporados automaticamente ao painel territorial ou à seleção operacional. Fontes no notebook: seções 13/19 e 22.5, outputs `01ccaa6f` e `fc5338af`; seção 23 com tabelas estáticas.

### Backtesting, erros e estabilidade

O notebook registra três rodadas de backtesting, com ajustes independentes de LSTM e Ridge em cada corte e referências avaliadas nas mesmas observações da respectiva rodada.

| Rodada | Período-alvo de teste | Municípios | Método com menor MAE |
|---|---|---:|---|
| 1 | Ago–out/2025 | 165 | Média móvel: 222,85 |
| 2 | Nov/2025–jan/2026 | 179 | Ridge: 233,31 |
| 3 | Fev–abr/2026 | 176 | Média móvel: 306,26 |

A classificação varia com período e coorte. As rodadas compartilham histórico e podem conter os mesmos municípios; não são amostras independentes. A seção 17 explora sementes 7, 42 e 123 para a LSTM, sem convertê-las em intervalo de confiança. As seções 14–15 examinam resíduos, extremos e influência de Curitiba, mantendo esse município no resultado principal. Um erro agregado menor não garante desempenho aceitável em cada território; um trimestre de teste não garante desempenho futuro.

### Painéis acadêmicos de confiabilidade

| Componente no notebook | Controles e informações preservados | Utilidade |
|---|---|---|
| Seção 18 — comparação de modelos | Teste final ou uma das três rodadas, MAE/RMSE, tabela e gráfico; componente separado por horizonte 1, 2 ou 3 | Comparar modelos no mesmo período e por horizonte |
| Seção 21.6 — Painel de Confiabilidade Territorial | Seletor de 397 municípios, meses disponíveis/ausentes nos 35 meses, histórico, previsões retrospectivas, MAE/RMSE e menor MAE municipal quando há teste principal | Distinguir disponibilidade histórica de avaliação preditiva e selecionar casos para investigação |

O painel territorial consulta métricas dos **197 municípios principais**, não dos 397 selecionáveis. O complemento de 18 permanece na seção 22. Completude percentual não equivale a elegibilidade, pois esta exige continuidade de janelas; tampouco representa confiança estatisticamente calibrada.

As seções 18.10/18.13 e 21.7 registram interação no ambiente original. Há cinco referências de widgets sem estado completo correspondente, e a célula territorial `07bc882b` tem contador nulo. **A interação ao reabrir ainda requer validação.** As tabelas estáticas da seção 23 permitem consultar resultados sem executar treinamento. Esses componentes são do notebook acadêmico; integração no React exige contrato, implementação e validação próprios.

<a id="proveniência-das-métricas"></a>
## Proveniência das métricas e previsão operacional

O arquivo [models/metricas.json](../models/metricas.json) é rastreado. A comparação documental de 17/11/2026 entre a versão anteriormente registrada no Git, consultada no commit `2013bf613e2a974f09a71674746ee3911ba57c22`, e a versão posterior de 16/11 identificou diferenças somente em `gerado_em` e `commit_codigo`. Todo o restante do JSON, incluindo os resultados científicos, é igual. Essa igualdade não comprova identidade de treinamentos, pesos ou scalers.

A associação da versão de 16/11 à reprodução AT-07 já estava documentada no commit `99089e802b9b351317f8ede4b60fc73dd50e9f8d`: o `README.md` daquele commit, linhas 235 e 671, identifica os mesmos metadados e associa o arquivo à rodada de 16/11, com 648 previsões e 216 índices; `docs/CONTRATO_DADOS_E_INTERPRETACAO.md`, linha 9 naquele commit, registra a execução informada pela responsável. Essas fontes podem ser consultadas no histórico local com `git show 99089e8:README.md` e `git show 99089e8:docs/CONTRATO_DADOS_E_INTERPRETACAO.md`.

**Decisão de incorporação:** recomenda-se a versão posterior de 16/11 como candidata à inclusão no futuro commit final, ainda não realizado nesta revisão, preservando integralmente seu conteúdo, inclusive `gerado_em=2026-11-16T20:34:24` e `commit_codigo=669f84c`. A decisão usa a proveniência documental da reprodução informada; não foi localizado log bruto específico de 16/11 nem manifesto completo que ligue pesos, scalers e tabelas a essa execução. A evidência de 15/11 abaixo permanece uma execução distinta. O código registrado identifica a base de código declarada, não um identificador exclusivo de treinamento, e não deve ser substituído pelo HEAD do futuro commit final.

| Fonte | Data/hora declarada | Código declarado | Natureza |
|---|---|---|---|
| Versão anteriormente registrada no Git | 15/11/2026, 20:14:07 | `17da34f` | Métricas históricas, consultadas por `git show 2013bf6:models/metricas.json` |
| Versão posterior associada à reprodução AT-07 | 16/11/2026, 20:34:24 | `669f84c` | Candidata à inclusão no futuro commit final; incorporação ainda não realizada nesta revisão |
| [03_treino.json](../assets/evidencias_alinhamento_eda/03_treino.json) | 15/11/2026, 11:46:15 | `bcae97d` | Evidência versionada de outra execução de treinamento/alinhamento |

O SHA-256 do arquivo local preservado nesta revisão é `762f35bb7d674f6fe570106f4e8b5b46a7d820672b39826fe41a313954770711`. As duas primeiras datas não trazem fuso no JSON; a evidência da reprodução de 15/11 identifica America/Sao_Paulo, UTC−3. Ela registra Windows 10 Pro 10.0.19045, Python 3.12.10, TensorFlow 2.21.0 e scikit-learn 1.9.1. Esse ambiente e esses resultados pertencem à execução identificada, não aos testes consolidados de 17/11.

As seções do JSON têm funções diferentes:

| Seção | Interpretação |
|---|---|
| `academico` | Reprodução retrospectiva do teste do notebook 02: mesmos 197 municípios, 591 alvos de mai–jul/2026 e métricas da tabela principal |
| `operacional` | Nova rodada, entrada mai–jul/2026, horizonte ago–out/2026 e elegibilidade própria de 216 municípios |
| `indice` | Composição territorial experimental sobre os 216 municípios com previsão válida |

A comparação `comparacao_eda` registra diferenças zero nos MAEs e RMSEs reproduzidos dos três métodos. **Igualdade numérica, protocolo e contagens não comprovam identidade de treinamentos, pesos ou scalers.** O teste retrospectivo e o ajuste operacional são rodadas distintas. O formato atual informa metodologia, datas, código, coortes e diagnósticos, mas não constitui um manifesto completo por ajuste com hashes de todos os artefatos e tabelas.

### Modelo disponibilizado na aplicação

A rodada operacional exige entrada mai–jul/2026 completa e pelo menos oito janelas históricas completas até jul/2026. O resultado registrado é **216 municípios com previsão e 181 sem previsão entre os 397 da série**. Flórida e Rio Bom são dois outros municípios do cadastro, fora da série. Não há imputação de previsão ou índice para os inelegíveis.

O modelo publicado é a **média móvel de três meses**, selecionada pelo menor MAE no teste acadêmico. Ela gera 648 previsões, ago–out/2026, repetindo por construção o mesmo valor nos três meses de cada município. Ridge é armazenada em `previsto_baseline`, e LSTM em `previsto_lstm` quando presente; o campo `previsto` recebe o modelo selecionado. A implementação está em [treino_eda.py](../src/modelo/treino_eda.py). MAE e RMSE de mai–jul não medem o erro dessas previsões operacionais de ago–out, que não foi avaliado nesta reprodução. Agosto observado não é usado como alvo comparável automaticamente.

O adaptador salva scaler/Ridge em `.joblib`, LSTM em `.keras` quando há modelo e métricas em JSON. Esses artefatos de treinamento não são os resultados acadêmicos, e sua existência isolada não identifica a previsão exibida pela API. O vínculo entre pesos, scalers e cada execução operacional não foi comprovado por um manifesto completo de hashes e identidades de ajuste. Arquivos, previsões e índice são persistidos em operações separadas, sem transação global nem identificador comum de rodada. O [contrato de interpretação](CONTRATO_DADOS_E_INTERPRETACAO.md) descreve a proposta de manifesto e suas limitações.

As métricas antigas da carga de 10/11/2026 — 399 municípios, MAE 180,87 da média móvel, 200,46 da Ridge e 209,35 da LSTM — pertencem a outra série e outro protocolo, preservados no histórico Git. Não descrevem o JSON atual nem demonstram evolução de desempenho entre coortes diferentes.

## Alinhamento entre CSV e Oracle: evidências e limites

A [carga canônica](../src/ingestao/carga_eda.py) verifica o hash do CSV antes de gravar a série. As evidências de 15/11/2026 em [assets/evidencias_alinhamento_eda](../assets/evidencias_alinhamento_eda/) registram substituição da antiga série Oracle pela fonte da EDA e igualdade par a par. O [backup operacional](../scripts/oracle/backup_reabmap.py) foi documentado antes da carga, com CSVs por tabela, DDL e manifesto; esses backups ficam fora do Git. Nenhuma carga, exclusão ou consulta ao banco foi executada nesta revisão documental.

| Verificação registrada após a carga | Oracle | CSV EDA |
|---|---:|---:|
| Linhas | 14.292 | 14.292 |
| Municípios × competências | 397 × 36 | 397 × 36 |
| Valores observados | 10.658 | 10.658 |
| Soma observada | 7.335.994 | 7.335.994 |
| Ausências | 3.634 `NULL`, `STATUS_DADO='sem_valor_exibido_tabnet'` | 3.634 campos vazios |
| Zeros | 0 | 0 |
| Igualdade por município × mês | 100% | — |

O schema passou a aceitar `ATENDIMENTOS` nulo, com restrição associando valor e `STATUS_DADO`; a [migração Python](../src/db/migrar_alinhamento_eda.py) e o [SQL](../scripts/oracle/04_migrar_alinhamento_eda.sql) documentam esse contrato. O painel diferencia os 397 municípios com série dos 399 do cadastro. As evidências de carga e treinamento de 15/11 não são logs da reprodução independente posteriormente informada pela responsável.

Na antiga série de microdados, substituída, havia 14.364 linhas, 399 municípios, 3.910 zeros e nenhum `NULL`. A conciliação histórica identificou 1.546 pares com divergência numérica em 235 municípios, com diferença CSV−Oracle de 18.679 procedimentos e mediana seis por par; 3.634 ausências do CSV haviam sido armazenadas como zero, e 72 registros eram exclusivos Oracle. O Sudeste Paranaense concentrava 7.516 procedimentos da diferença e 36% dos pares divergentes.

Foram registradas hipóteses sobre o recorte por arquivos PAPR/UF, residência versus local de atendimento e seleção de `PA_CMP` em relação ao processamento. **As causas individuais não foram comprovadas**, pois faltam os arquivos antecedentes e parâmetros suficientes. A substituição pela fonte canônica concilia a série atual, sem explicar retroativamente cada diferença ou alterar os backups históricos. O relatório consolidado de dados (registro histórico disponível no Git) preserva a investigação daquela etapa.

## Índice territorial experimental e limitações

O índice operacional combina `z(produção prevista em três meses/10 mil habitantes) − z(fisioterapeutas CNES/10 mil habitantes) + 0,5 × z(proporção de idosos)`, com padronização de desvio populacional e reescala min–max de 0 a 100 no conjunto da rodada. Se o resultado bruto for constante, o valor convencional é 50. As faixas internas `baixa`, `media` e `alta` usam cortes 33 e 66, não quantis ou grupos de mesmo tamanho. A fórmula está em [src/indice.py](../src/indice.py); as fichas completas estão no [contrato](CONTRATO_DADOS_E_INTERPRETACAO.md#índice-experimental-e-faixas).

A chave `indice_vazio` é preservada por compatibilidade. O produto é uma ordenação relativa exploratória: mudar a coorte ou seus extremos pode alterar a pontuação sem alterar os dados próprios de um município. Não é percentual de necessidade, diagnóstico de vazio assistencial, urgência clínica ou critério validado de contratação e distribuição de recursos. A API lê os valores armazenados, sem refazer a fórmula para certificar cada rodada.

Os limites centrais são:

- **Semântica:** procedimentos não são pessoas; produção não equivale a demanda; dados agregados não demonstram necessidades clínicas individuais. Lacunas permanecem ausentes e previsões não são recomendações clínicas.
- **Cobertura e seleção:** cadastro de 399, série de 397 e coortes de 130, 172, 197 e 216 têm denominadores e finalidades diferentes. Continuidade favorece elegibilidade, sem representar automaticamente todo o Paraná.
- **Tempo e denominadores:** processamento difere de atendimento; agosto está sob investigação. Não há denominadores acadêmicos harmonizados de população, envelhecimento, oferta SUS, jornada ou capacidade que autorizem taxas assistenciais.
- **Predição:** um trimestre de teste, janelas sobrepostas, sensibilidade a escala, erro municipal e explorações de backtesting/sementes limitam generalização. MAE/RMSE não são intervalos calibrados.
- **Rastreabilidade e reprodução:** identidades de ajustes históricos, widgets incompletos e ausência de vínculo transacional comum permanecem limitações. A homologação local da aplicação e os testes simulados não comprovam implantação em nuvem ou validade assistencial.

<a id="roteiro-de-evolução"></a>
## Roteiro de evolução

As propostas abaixo preservam o conteúdo do roteiro anterior e de Evoluções futuras dos dados (registro histórico disponível no Git). Elas não têm prioridade ou cronograma novos nesta revisão. Benefícios esperados são hipóteses a avaliar; os estados distinguem implementação existente de investigação futura.

### Qualidade, integração e rastreabilidade

| Proposta | Finalidade | Necessidades e validação | Estado |
|---|---|---|---|
| Fontes versionadas, manifesto e ID de rodada | Vincular dados, modelos, previsões, índice e consumidor | Hashes, parâmetros, coortes e identidade de ajuste; conferir linhagem e falhas de publicação/consumo em ambiente isolado | Verificador puro opt-in existente; integração e publicação conjunta pendentes |
| Monitoramento de revisões DATASUS | Distinguir revisão da fonte de erro local e preservar histórico | Arquivo/versão/hash, competências, escolhas PAPR, campos, plano anterior/proposto e política; conciliar PA_CMP/PA_MVM e testar alterações sob o mesmo nome e falhas transacionais | Guardas locais existentes; monitoramento durável futuro, sem saneamento automático do legado |

### Avaliação e modelos preditivos

| Proposta | Finalidade | Necessidades e validação | Estado |
|---|---|---|---|
| Novos modelos com referências simples | Examinar estabilidade do desempenho relativo | Séries versionadas, múltiplas origens, baselines pertinentes e protocolo congelado; mesmos alvos/horizontes, scaler apenas no ajuste e métricas por território | Evolução futura; sem novos treinos nesta revisão ou seleção no teste final |
| Faixas de incerteza | Comunicar dispersão preditiva | Resíduos fora da amostra e método adequado; cobertura e largura por horizonte, escala e município, sem calibrar no teste final | Investigação futura; MAE/RMSE não são intervalos |
| Sinalização ou supressão de previsões frágeis | Explicar restrições e motivos da indisponibilidade | Qualidade, erros retrospectivos, intervalos e critérios prévios; reportar erro e cobertura também nos casos suprimidos | Investigação futura; sem limiar arbitrário implementado |
| Monitoramento de degradação | Acompanhar erro quando os alvos forem publicados | Previsões congeladas, observações/revisões posteriores e baseline na mesma janela; política de alerta e métricas por origem | Evolução futura; não implica retreinamento ou troca automática |

### Inteligência territorial e análise espacial

| Proposta | Finalidade | Necessidades e validação | Estado |
|---|---|---|---|
| Fluxos residência–atendimento | Investigar circulação e distribuição de registros | Origem, destino, competência e referência de processamento compatíveis; agregação, sigilo e conciliação de margens sem dupla contagem | Estudo futuro; fluxo não demonstra motivo, qualidade ou barreira de acesso |
| Regiões/macrorregiões de saúde | Acrescentar regionalização assistencial | Catálogo oficial versionado, com vigência; junção única, cobertura e totais preservados | Proposta futura; não renomeia as mesorregiões históricas |
| Moran e LISA | Examinar associações espaciais | Indicadores comparáveis, ausências, malhas e vizinhança versionadas; permutações, múltiplas comparações e sensibilidade espacial/temporal | Investigação futura; associação não demonstra causa |

### Indicadores assistenciais e avaliação de impacto

| Proposta | Finalidade | Necessidades e validação | Estado |
|---|---|---|---|
| População e envelhecimento compatíveis | Contextualizar porte e composição municipal | Referências anuais, metadados e correspondência territorial; cobertura, fórmulas e confronto oficial | Harmonização pendente; estimativa não é observação |
| CNES, SUS e estabelecimentos | Qualificar profissionais, vínculos e oferta | Competência, IDs, CBO, estabelecimento, vínculo SUS e jornada; deduplicação, proteção e conciliação separada de pessoas/vínculos/estabelecimentos | Dados e método adicionais necessários; cadastro não comprova disponibilidade |
| Filas, espera, capacidade e necessidade | Investigar necessidades não representadas pela produção | Filas deduplicadas, entradas/saídas, tempos, critérios clínicos e governança; cobertura e definição de caso com gestores | Investigação futura; filas podem omitir necessidades não manifestadas |
| Indicadores por população | Comparar volumes considerando porte e, se viável, idade | Numeradores, anos e coortes compatíveis; fórmulas e intervalos reproduzíveis e estabilidade em municípios pequenos | Condicionado à harmonização; taxa de procedimentos não mede cobertura de pessoas |
| Validação com gestores | Avaliar compreensão e utilidade | Participantes autorizados, entrevistas, tarefas, exemplos e critérios prévios; distinguir ausência/zero e produção/necessidade e justificar encaminhamentos | Estudo futuro; concordância não demonstra eficácia assistencial |
| Tempo economizado | Medir eventual mudança no trabalho | Tarefas equivalentes com/sem ferramenta, tempos, acertos e experiência; ordem controlada e análise conjunta de tempo/qualidade | Mensuração futura; aprendizagem pode confundir o efeito |
| Inconsistências e encaminhamentos úteis | Avaliar a qualidade dos casos selecionados | Evidência, revisão independente, resposta, duplicidade, falsos alertas e desfecho; definições e denominadores prévios | Mensuração futura; quantidade de alertas não demonstra efeito clínico |
| Índice assistencial com evidência independente | Investigar medida defensável de priorização | Necessidade, filas, espera e capacidade independentes; validade de construto/externa, sensibilidade dos pesos/cortes, equidade e revisão especializada | Pesquisa futura; o índice relativo atual não é essa medida validada |

### Funcionalidades e disponibilização

O Painel de Confiabilidade Territorial está implementado no notebook, com as reservas de interação descritas acima. Sua inclusão na aplicação permanece futura: requer contrato de dados, grupos/períodos identificados, protocolo de avaliação, implementação própria e validação integrada API/interface, incluindo ausências e erros. Essa proposta não comprova disponibilidade atual no React.

Para implantação em nuvem, o [Dockerfile existente](../infra/Dockerfile) e o [registro histórico de pendências de segurança e integração AWS](PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) são referências locais. A publicação e a homologação AWS continuam sem comprovação; arquivos de infraestrutura não certificam uma implantação. O Oracle FIAP permanece um serviço distinto da hospedagem da aplicação. Nenhum procedimento de implantação foi executado nesta revisão.
