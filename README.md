# FIAP — Faculdade de Informática e Administração Paulista

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="Logotipo da FIAP" width="300"></a>
</p>

# FisioMAPA — PR

**Dados territoriais e avaliação de previsões para apoiar a gestão pública da fisioterapia no SUS do Paraná**

**Global Solution 2026.2 — CitizenTech · Tecnólogo em Inteligência Artificial · Turma 1TIAOA · Fase 7**

**Nome do grupo:** FisioMAPA

**Participação na Competição:** Sim

| Integrante | Registro acadêmico (RM) |
|---|---|
| Edemir Sufiatti | RM571375 |
| Carlos Magnus Costa Amaral | RM573978 |
| Georgia Mendes Rocha | RM573281 |
| Kaique Savi | RM562072 |
| Marina Leme Soares | RM570461 |

**Tutora:** Nicolly Cândida Rodrigues de Souza ·
**Coordenador do curso:** André Godoi Chiovato.

**Vídeo de apresentação:** [link a inserir após publicação e conferência].

**Repositório GitHub:** [EdeSufiatti/gs-2026.2-FisioMAPA](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA) — endereço de referência

## 1. Apresentação, problema e beneficiários

A gestão pública da fisioterapia no SUS precisa acompanhar a produção dos serviços ao longo do tempo e reconhecer diferenças entre territórios. Para gestores municipais e regionais, equipes de planejamento e profissionais de informação em saúde, um total estadual não esclarece quais municípios concentram registros, onde ocorreram mudanças e quais períodos permitem comparações. Registros administrativos distribuídos por municípios e competências precisam ser organizados, contextualizados e apresentados de forma interpretável para apoiar essa investigação.

O **FisioMAPA** é uma prova de conceito que reúne tratamento de dados, análise exploratória e avaliação de previsões para estudar a produção ambulatorial de fisioterapia no Paraná. A proposta é transformar séries administrativas em evidências consultáveis, identificando território, período, magnitude da mudança e disponibilidade dos registros. Essas informações permitem formular perguntas para equipes locais, selecionar casos para conferência e acompanhar sua evolução no planejamento público.

### Fundamentação legal e contribuição para o SUS

A [Lei nº 8.080/1990](https://www.planalto.gov.br/ccivil_03/leis/l8080.htm), que regulamenta o Sistema Único de Saúde (SUS), estabelece princípios e diretrizes como a integralidade da assistência, a utilização de informações epidemiológicas para orientar prioridades e a regionalização dos serviços de saúde. A [Política Nacional de Promoção da Saúde (PNPS)](https://bvsms.saude.gov.br/bvs/publicacoes/politica_nacional_promocao_saude.pdf) complementa esse referencial ao valorizar a equidade, a territorialidade e a produção de conhecimentos que subsidiem decisões em saúde.

Alinhado a essas diretrizes, o FisioMAPA é uma Prova de Conceito orientada a dados que utiliza registros públicos do SUS para analisar a produção ambulatorial de fisioterapia nos municípios do Paraná. Por meio de análises exploratórias, comparações territoriais e temporais e avaliação de métodos preditivos de Inteligência Artificial, o projeto identifica padrões de produção, variações entre períodos e diferenças entre municípios. Seus resultados oferecem informações estruturadas, rastreáveis e verificáveis, com potencial para subsidiar o monitoramento territorial, a investigação de mudanças na produção registrada e o planejamento dos serviços de fisioterapia no SUS.

**Pergunta orientadora:** Como a análise territorial e temporal dos registros de produção ambulatorial de fisioterapia, associada à avaliação de métodos de Inteligência Artificial, pode gerar evidências para subsidiar o monitoramento da produção registrada e o planejamento dos serviços de fisioterapia no SUS do Paraná?

A base acadêmica reúne **397 municípios, 14.292 registros e 36 competências mensais, de setembro/2023 a agosto/2026**. A variável analisada é a **quantidade de procedimentos ambulatoriais aprovados**: uma pessoa pode realizar vários procedimentos; esse volume não representa pacientes únicos, demanda reprimida ou necessidade clínica não atendida.

As realizações documentadas incluem:

- **Análise temporal e territorial:** comparação de períodos equivalentes, resultados municipais e das dez mesorregiões históricas do IBGE, com identificação de mudanças expressivas e concentração da produção. Os períodos, coortes e valores estão na seção 4.
- **Avaliação preditiva:** comparação entre média móvel, Ridge e LSTM, com teste retrospectivo e experimentos de backtesting. A média móvel apresentou os menores erros no teste principal; a seção 5 apresenta as métricas e os demais recortes.
- **Exploração acadêmica:** Painel de Confiabilidade Territorial no notebook LSTM, com disponibilidade histórica e evidências de avaliação por município. A interação ao reabrir o notebook ainda requer validação, conforme a seção 5.4.
- **Componentes operacionais:** arquitetura com Oracle, FastAPI e React, descrita na seção 7. A homologação local histórica de 15/11/2026 registra 19 verificações integradas aprovadas na seção 8.2; seus resultados não são automaticamente atribuídos à reprodução AT-07. A publicação AWS permanece futura (seção 8.3); PDF acadêmico, vídeo, integração Git deste lote e controles formais têm seus estados separados na seção 16.2. Validação técnica não equivale à conclusão da entrega acadêmica.

A trilha acadêmica combina Python, análise de qualidade, visualização e Machine Learning; a trilha operacional organiza a persistência e o acesso aos produtos pela aplicação. A contribuição demonstrada é a análise auditável dos registros e dos erros dos modelos. Seu uso pode apoiar monitoramento e investigação territorial; efeitos sobre acesso, tempo de espera ou trabalho das equipes dependem de avaliação própria.

Cidadãos e comunidades são o público que se pretende alcançar por meio de um planejamento mais bem informado. A evolução tecnológica contempla harmonização de fontes, avaliação preditiva e indicadores assistenciais, com requisitos e critérios apresentados na seção 14.

## Sumário

1. [Apresentação, problema e beneficiários](#1-apresentação-problema-e-beneficiários)
2. [Objetivos e contribuição para CitizenTech](#2-objetivos-e-contribuição-para-citizentech)
3. [Componentes implementados](#3-componentes-implementados)
4. [Resultados e aplicações para a gestão pública](#4-resultados-e-aplicações-para-a-gestão-pública)
5. [Machine Learning e Painel de Confiabilidade Territorial](#5-machine-learning-e-painel-de-confiabilidade-territorial)
6. [Fontes, qualidade e interpretação dos dados](#6-fontes-qualidade-e-interpretação-dos-dados)
7. [Arquitetura e pipeline](#7-arquitetura-e-pipeline)
8. [Dashboard e evidências da interface](#8-dashboard-e-evidências-da-interface)
9. [Execução da aplicação](#9-execução-da-aplicação)
10. [Reprodutibilidade dos notebooks](#10-reprodutibilidade-dos-notebooks)
11. [Estrutura do repositório](#11-estrutura-do-repositório)
12. [Testes e evidências](#12-testes-e-evidências)
13. [Limitações metodológicas](#13-limitações-metodológicas)
14. [Roteiro de evolução tecnológica](#14-roteiro-de-evolução-tecnológica)
15. [Histórico e integração](#15-histórico-e-integração)
16. [ODS e referências de entrega](#16-ods-e-referências-de-entrega)
17. [Licença](#17-licença)

## 2. Objetivos e contribuição para CitizenTech

O projeto aplica tecnologia a uma necessidade concreta da gestão pública: interpretar registros de saúde com contexto territorial, qualidade explícita e evidências verificáveis.

| Objetivo | Contribuição desenvolvida |
|---|---|
| Organizar dados relevantes ao problema | Painel acadêmico identificado por hash, camada de qualidade e arquitetura operacional com Oracle FIAP |
| Explorar padrões antes de decidir | EDA temporal, municipal e regional, com coortes comparáveis e resultados preservados |
| Avaliar a utilidade dos modelos | Comparação de média móvel, Ridge e LSTM, análise de erros, backtesting e sementes |
| Apoiar interpretação responsável | QD-01 por pergunta, encaminhamentos documentais e painéis acadêmicos de confiabilidade |
| Preparar uso e evolução | Contratos de dados, guia para gestores, documentação de execução e roteiro tecnológico |

A escolha de **Python/pandas/NumPy** atende ao tratamento e à análise; **Matplotlib** apresenta resultados estáticos da EDA; **scikit-learn e TensorFlow/Keras** permitem comparar referências simples e rede recorrente; **Plotly/ipywidgets** suportam exploração acadêmica; **Oracle/SQL, FastAPI e React** compõem a trilha operacional. A pertinência está no uso combinado dessas ferramentas, sem necessidade de implementar todas as tecnologias exemplificadas pelo enunciado.

No ecossistema proposto, equipes de informação conferem os registros, gestores e serviços contextualizam mudanças e fluxos, e pesquisadores avaliam métodos. A ampliação do impacto depende dessa colaboração, dos testes integrados da aplicação e da validação de utilidade com os usuários.

## 3. Componentes implementados

| Componente | Evidência existente | Estado documentado |
|---|---|---|
| Qualidade do CSV | [Script](scripts/qualidade_datasus_csv.py), [manifesto](data/qualidade_datasus/manifesto_qualidade.json) e testes | Distingue ausência/zero/positivo, valida identidade e acrescenta flags sem alterar os campos originais |
| EDA e QD-01 | [Notebook EDA](notebooks/01_crisp_dm_eda.ipynb) e [suficiencia_eda.py](scripts/auditoria/suficiencia_eda.py) | Análises temporais, municipais e das dez mesorregiões; oito PNG e tabela de 397 encaminhamentos preservados |
| Experimentação preditiva | [Notebook LSTM](notebooks/02_treinamento_lstm_auditoria.ipynb) | Treinamento e avaliações históricos de média móvel, Ridge e LSTM, com grupos e períodos identificados |
| Painéis acadêmicos | Seções 18 e 21 do notebook LSTM | Código e saídas preservadas; interação ao reabrir ainda exige validação |
| Fluxo operacional | [Pipeline](src/pipeline.py), [carga EDA](src/ingestao/carga_eda.py), [protocolo do notebook 02](src/modelo/protocolo_eda.py), [persistência](src/db/persistencia.py), [API](src/api/app.py) e [web/](web/) | Oracle carregado com a mesma série da EDA (hash verificado) e treino com o protocolo do notebook 02; funcionalidades e evidências locais da dashboard na seção 8 |
| Interpretação dos indicadores | [Contrato](docs/CONTRATO_DADOS_E_INTERPRETACAO.md) e [guia do gestor](docs/GUIA_INTERPRETACAO_GESTOR.md) | Definem unidades, períodos, denominadores e limites do índice experimental |

Implementação documentada, testes locais e homologação integrada são evidências distintas. O estado de cada uma está indicado nas seções 8 e 12.

## 4. Resultados e aplicações para a gestão pública

### 4.1 Síntese temporal e municipal

Os resultados abaixo foram conferidos no código, nas interpretações e nas saídas preservadas da EDA. Os totais descritivos centrais também foram reconferidos por leitura independente do CSV, sem executar o notebook. A fonte contém **36 competências, de setembro/2023 a agosto/2026**; o recorte analítico principal usa **35 meses, até julho/2026**, mantendo agosto em análise separada.

| Resultado efetivo | Período e denominador | Aplicação para o gestor |
|---|---|---|
| 397 municípios, 14.292 registros e 3.634 quantidades ausentes | Fonte integral, set/2023–ago/2026 | Distinguir presença da linha de disponibilidade do valor antes de comparar territórios |
| 130 municípios com todos os 35 meses observados | Set/2023–jul/2026 | Acompanhar evolução em um grupo fixo, evitando que entradas e saídas de municípios alterem a composição |
| Variação de **−2,81%**: 1.204.439 → 1.170.586 procedimentos | Fev–jul/2025 versus fev–jul/2026; mesmos 172 municípios com os 12 valores | Investigar uma mudança em períodos equivalentes, mantendo os 225 incompletos fora desse contraste |
| Os dez maiores concentram **61,75%** do volume | Coorte de 130 municípios; 35 meses; 4.183.507 de 6.774.636 procedimentos | Reconhecer o peso de poucos municípios nos agregados e investigar a concentração |
| Curitiba: **+128.997 procedimentos (+53,30%)** | Fev–jul/2025 versus 2026; 242.004 → 371.001 | Conferir as competências e solicitar contexto local para a elevação nos seis pares mensais |
| Almirante Tamandaré: **−28.037 (−79,24%)** | Mesmo contraste; 35.383 → 7.346 | Investigar a redução recorrente e os processos administrativos associados |
| 397 encaminhamentos documentais calculados | Um texto por município, com evidências, períodos e limites | Selecionar registros a conferir e organizar pedidos de esclarecimento |

A comparação dos seis pares mensais identifica **25 municípios com redução em todos os pares, 19 com elevação, 17 classificados por concentração de pelo menos metade do movimento em um mês, 110 com demais combinações, um sem diferença e 225 com comparação incompleta**. Essas categorias cobrem os 397 municípios e orientam conferência documental.

A camada de qualidade também sinaliza variações de pelo menos 50% em pares adjacentes observados, com base anterior positiva. Essa regra descritiva ajuda a localizar mudanças expressivas; não é um teste estatístico ou diagnóstico assistencial.

O monitoramento pode combinar a série mensal, a comparação entre períodos equivalentes e a contribuição de cada município. Variações entre pontas e recorrências em seis pares não demonstram, isoladamente, tendência estrutural, sazonalidade estável ou causalidade. Os gráficos, critérios e casos detalhados permanecem nas seções 3, 4 e 6 da [EDA](notebooks/01_crisp_dm_eda.ipynb).

### 4.2 Comparação regional: dez mesorregiões históricas do IBGE

A seção **4.6 da EDA** associa os 397 municípios a dez mesorregiões por meio do catálogo local [mesorregioes_pr_map.py](src/ingestao/mesorregioes_pr_map.py). A correspondência IBGE7–IBGE6 é unívoca no catálogo de 399 municípios; a junção conserva as 13.895 linhas do recorte de 35 meses. O notebook registra a conferência anterior das associações contra o IBGE em 14/11/2026. A correspondência e as somas locais foram conferidas sem nova consulta externa.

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

Os percentuais regionais não devem ser promediados para obter a variação do conjunto. Na Metropolitana de Curitiba, o aumento líquido de **61.220 procedimentos** coexistiu com aumento de 128.997 em Curitiba e saldo de −67.777 nos outros 29 municípios comparáveis. Isso direciona a investigação para a distribuição interna da mudança. No Norte Pioneiro, a queda de **27.614** refere-se a apenas 10 dos 46 municípios da fonte: a cobertura da comparação limita a extrapolação regional.

Na coorte histórica de 130 completos, a Metropolitana de Curitiba reúne **37,47% do volume**, com 27 municípios; Curitiba responde por **59,19% dessa parcela regional**. São denominadores diferentes dos usados na comparação anual.

A classificação é a de **mesorregiões históricas do IBGE**, distinta da divisão geográfica de 2017 e das **regiões/macrorregiões de saúde do SUS**. Flórida e Rio Bom pertencem ao catálogo do Norte Central, mas não ao CSV. A integração com a regionalização assistencial permanece proposta futura.

### 4.3 Da evidência ao encaminhamento

O gestor pode partir de um município ou mesorregião, conferir os meses disponíveis, localizar a mudança e verificar quais municípios contribuem para ela. Em seguida, pode solicitar à equipe local contexto sobre divulgação, registro e fluxos de atendimento e acompanhar a resposta em períodos posteriores.

A tabela municipal fornece esse ponto de partida com evidência e limitação específicas; não foi integrada automaticamente à API ou ao React. O [guia de interpretação](docs/GUIA_INTERPRETACAO_GESTOR.md) detalha os encaminhamentos. O benefício científico efetivo é a análise auditável; a utilidade no trabalho cotidiano deverá ser medida conforme a seção 16.

## 5. Machine Learning e Painel de Confiabilidade Territorial

### 5.1 Protocolo acadêmico e seleção municipal

O [notebook LSTM](notebooks/02_treinamento_lstm_auditoria.ipynb) usa os 35 meses até julho/2026. Cada janela reúne **três meses de entrada para prever três meses seguintes**, preservando as ausências.

A seleção é: **397 municípios históricos → 252 com maio–julho/2026 observados → 215 com fevereiro–julho completos → 197 com pelo menos oito janelas históricas completas até abril/2026**. Os 18 restantes com teste completo têm histórico abaixo desse mínimo e foram avaliados separadamente. A disponibilidade dos meses futuros usada na seleção torna esse protocolo retrospectivo.

| Etapa | Período-alvo e quantidade |
|---|---|
| Janelas históricas de seleção | 4.622, com último alvo até abril/2026 |
| Ajuste efetivo | 4.066 janelas, com alvos até janeiro/2026 |
| Validação | 187 janelas, alvos fevereiro–abril/2026 |
| Janelas intermediárias excluídas | 369, para evitar sobreposição dos períodos-alvo de ajuste e validação |
| Teste principal | Entrada fevereiro–abril; alvos maio–julho/2026; 197 municípios e 591 observações por modelo |

A transformação `log1p` e o StandardScaler final são ajustados às entradas do conjunto de ajuste. A validação informa o monitoramento da perda e o EarlyStopping; seus alvos não entram no cálculo dos gradientes. Janelas podem compartilhar observações, portanto a separação cronológica não implica independência estatística.

### 5.2 Resultados acadêmicos preservados

MAE e RMSE estão na escala original, em **procedimentos aprovados**; menor valor indica menor erro nesse conjunto. As tabelas reproduzem os valores conferidos nas saídas históricas, sem nova avaliação do experimento.

**Teste principal — 197 municípios, 591 observações, maio–julho/2026:**

| Modelo | MAE | RMSE |
|---|---:|---:|
| Média móvel | **212,60** | **603,81** |
| LSTM | 249,14 | 1.315,10 |
| Ridge | 328,64 | 1.649,72 |

A média móvel apresentou os menores erros agregados. O achado demonstra o valor de comparar a rede neural com referências simples antes de propor seu uso.

**Avaliação complementar separada — 18 municípios, 54 observações por modelo, maio–julho/2026:**

| Modelo | MAE | RMSE |
|---|---:|---:|
| Média móvel | **14,89** | **36,84** |
| Ridge | 16,26 | 37,88 |
| LSTM | 16,56 | 38,44 |

O complemento reutilizou os modelos e transformadores do experimento, sem novo ajuste naquele protocolo. A cobertura retrospectiva alcança 215 municípios em **dois grupos distintos**; os erros agregados entre grupos não são diretamente comparáveis, pois composição e volume diferem. Os 18 não foram incorporados automaticamente ao painel territorial ou ao sistema operacional.

Fontes de consulta: seções 13/19 e 22.5, outputs `01ccaa6f` e `fc5338af`; a seção 23 reúne tabelas estáticas.

### 5.3 Backtesting, erros e estabilidade

O notebook registra três rodadas de backtesting, com ajustes independentes de LSTM e Ridge em cada corte e referências avaliadas nas mesmas observações da respectiva rodada.

| Rodada | Período-alvo de teste | Municípios | Método com menor MAE |
|---|---|---:|---|
| 1 | Ago–out/2025 | 165 | Média móvel: 222,85 |
| 2 | Nov/2025–jan/2026 | 179 | Ridge: 233,31 |
| 3 | Fev–abr/2026 | 176 | Média móvel: 306,26 |

A classificação varia com o período e a coorte. As rodadas compartilham histórico e podem conter os mesmos municípios; não são amostras independentes. A seção 17 também registra sementes **7, 42 e 123**, explorando a variabilidade da LSTM sem convertê-la em intervalo de confiança.

As seções 14–15 examinam resíduos, extremos e influência de Curitiba, mantendo esse município no resultado principal. MAE municipal e RMSE ajudam a reconhecer diferenças de escala; um bom resultado agregado não garante erro aceitável em cada território.

### 5.4 Painéis acadêmicos de confiabilidade

| Implementação no notebook | Controles e informações efetivamente encontrados | Utilidade |
|---|---|---|
| Seção 18 — comparação de modelos | Seleção do teste final ou de uma das três rodadas; alternância MAE/RMSE; tabela e gráfico dos modelos; componente separado com horizonte 1, 2 ou 3 | Confrontar erros no mesmo período e observar diferenças por horizonte |
| Seção 21.6 — **Painel de Confiabilidade Territorial** | Seletor dos 397 municípios; meses disponíveis/ausentes e cobertura nos 35 meses; histórico; previsões retrospectivas, MAE/RMSE e menor MAE municipal quando existentes no teste principal | Distinguir disponibilidade histórica de evidência preditiva e selecionar casos para investigação |

O painel territorial consulta métricas dos **197 municípios principais**, não de todos os 397 selecionáveis. A avaliação complementar dos 18 permanece na seção 22. Completude percentual não equivale a elegibilidade: esta também exige continuidade das janelas; tampouco corresponde a confiança estatisticamente calibrada.

As seções 18.10/18.13 e 21.7 registram observações históricas de interação no ambiente original. Há cinco referências salvas de widgets sem estado completo correspondente, e a célula territorial `07bc882b` tem contador nulo. **A interação ao reabrir ainda requer validação.** As tabelas estáticas da seção 23 permitem consultar os resultados sem executar treinamento.

Esses componentes pertencem ao **notebook acadêmico**. A disponibilidade comprovada no React depende das evidências reservadas na seção 8; sua integração futura requer implementação e validação próprias. Não há índice arbitrário de confiança nem integração automática demonstrada.

### 5.5 Métricas acadêmicas e previsão operacional: dois usos do mesmo protocolo

Desde 15/11/2026, [models/metricas.json](models/metricas.json) é gerado por [treino_eda.py](src/modelo/treino_eda.py) a partir da série SIA lida do Oracle, que é idêntica ao CSV da EDA (seção 6.3). O arquivo tem duas seções, que não devem ser confundidas.

**Proveniência no estado pré-commit da AT-07:** esse arquivo é rastreado pelo Git. A versão do último commit registra `gerado_em=2026-11-15T20:14:07` e `commit_codigo=17da34f`; a modificação local registra `2026-11-16T20:34:24` e `669f84c` e permanece fora do staging. A evidência versionada [03_treino.json](assets/evidencias_alinhamento_eda/03_treino.json) identifica outra execução, de 15/11/2026 às 11:46:15, código `bcae97d`. As métricas e contagens abaixo coincidem nessas referências, mas suas identidades são distintas. O clone não inclui automaticamente o artefato local modificado.

**`academico` — reprodução do teste do notebook 02.** Mesmo protocolo: janelas de 3 meses de entrada e 3 de saída, 197 municípios elegíveis, ajuste com alvos até jan/2026, teste mai–jul/2026, `log1p` + StandardScaler, LSTM(16) com semente 42, média móvel e Ridge(α=1). Resultado em 591 observações (197 municípios × 3 meses):

| Modelo | MAE notebook 02 | MAE reproduzido | RMSE notebook 02 | RMSE reproduzido |
|---|---:|---:|---:|---:|
| Média móvel 3 meses | 212,60 | 212,60 | 603,81 | 603,81 |
| LSTM | 249,14 | 249,14 | 1.315,10 | 1.315,10 |
| Ridge | 328,64 | 328,64 | 1.649,72 | 1.649,72 |

Ambiente da reprodução: Windows 10 Pro 10.0.19045, Python 3.12.10, TensorFlow 2.21.0, scikit-learn 1.9.1; execução em 15/11/2026 às 11:46 (America/Sao_Paulo, UTC-3), commit de código `bcae97d`. Unidade: procedimentos aprovados, não pacientes. Esses números são teste retrospectivo, não desempenho medido da aplicação em produção.

**`operacional` — previsão publicada no Oracle.** Entrada mai–jul/2026 e previsão ago–out/2026, pois agosto/2026 está incompleto na fonte. São elegíveis os municípios com entrada completa e pelo menos 8 janelas completas até jul/2026: **216 com previsão e 181 sem previsão**. Os 181 não recebem previsão nem índice, porque nada é imputado. O modelo publicado é a **média móvel 3 meses**, que teve o menor MAE no teste acadêmico. As previsões de Ridge e LSTM também ficam gravadas em `REABMAP_PREDICAO`, para comparação. Por construção, a média móvel repete o mesmo valor nos três meses previstos.

As métricas operacionais antigas (carga de 10/11/2026 com 399 municípios: MAE 180,87 para média móvel, 200,46 para Ridge e 209,35 para LSTM) pertencem a outra série e a outro protocolo. Elas ficam apenas no histórico do Git e não descrevem a versão atual.

## 6. Fontes, qualidade e interpretação dos dados

### 6.1 Fontes e escopos

| Fonte | Uso no projeto | Referência local |
|---|---|---|
| IBGE Localidades e catálogo regional | Códigos, nomes e correspondências territoriais | [http_ibge.py](src/ingestao/http_ibge.py), [catálogo](src/ingestao/mesorregioes_pr_map.py) |
| IBGE SIDRA 6579 e 9514; Malhas | População, proporção de idosos e coordenadas na trilha operacional | [Ingestão IBGE](src/ingestao/http_ibge.py) |
| DATASUS SIA/SUS | Produção aprovada de fisioterapia, subgrupo SIGTAP 0302 | CSV acadêmico e [extrator operacional](src/ingestao/datasus_pr.py) |
| DATASUS CNES | Contagem cadastral de profissionais da família CBO 2236 | [cnes_contagem.py](src/ingestao/cnes_contagem.py) |

O CSV declara **mês de processamento e município de residência**, conforme proveniência registrada no manifesto; a reabertura do antecedente declarado permanece pendente. Processamento não é atendimento, e residência não localiza automaticamente a oferta. Dados CNES cadastrais também não demonstram disponibilidade efetiva para o SUS.

A EDA acadêmica usa produção em unidades absolutas. Referências municipais compatíveis de população, envelhecimento, vínculos SUS, jornada e capacidade não estão disponíveis como denominadores certificados para essas análises.

### 6.2 Integridade e preservação dos bytes

Arquivos de entrada versionados:

- [CSV acadêmico original](data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv).
- [CSV derivado de qualidade](data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv).
- [Manifesto de qualidade](data/qualidade_datasus/manifesto_qualidade.json).

A integridade da fonte confirma **14.292 registros, 397 municípios, 36 competências, 3.634 ausências e 197 elegíveis** ao experimento principal. O hash de referência é:

~~~text
376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1
~~~

Ausência é campo vazio, não zero: a fonte tem 10.658 valores positivos e nenhum zero numérico observado. Flórida e Rio Bom não constam do CSV. Agosto/2026 permanece na fonte e é examinado separadamente; sua adequação à modelagem não foi comprovada por volume baixo.

**Preservação no Git:** a exceção específica `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv -text !eol` em [.gitattributes](.gitattributes) impede conversões automáticas dessa fonte de **720.910 bytes, com quebras CRLF**. A política global dos demais arquivos permanece preservada. O CSV derivado continua em LF; manifesto, hashes esperados, scripts e notebooks não foram alterados.

Nos ensaios da correção, o blob e três checkouts vazios, com `core.autocrlf=false`, `true` e `input`, preservaram o hash acima e passaram nos validadores de qualidade e entrega dos notebooks, sem executar células. A igualdade tabular com a versão LF anterior foi comprovada. O [relatório da correção](docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md) registra o ensaio e os limites. **A regra de atributos e o CSV com os bytes originais foram incorporados à `main` pelo [PR #3](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/3), no commit `70d93f0`; o blob LF incompatível pertence ao histórico anterior à correção.** A validação dos arquivos não comprova execução integral da EDA ou reprodução do treinamento.

### 6.3 Diferenças entre CSV e Oracle

**Situação atual (15/11/2026): Oracle igual ao CSV da EDA.** A série `REABMAP_SIA_MENSAL` foi apagada e recarregada por [carga_eda.py](src/ingestao/carga_eda.py) a partir do próprio CSV acadêmico. A carga confere o hash SHA-256 `376126…13e1` antes de gravar. Antes da carga, um backup completo das tabelas `REABMAP_*` foi feito com [backup_reabmap.py](scripts/oracle/backup_reabmap.py), incluindo CSV por tabela, DDL e manifesto com hashes. O backup fica fora do Git.

| Verificação após a carga | Oracle | CSV EDA |
|---|---:|---:|
| Linhas | 14.292 | 14.292 |
| Municípios × competências | 397 × 36 | 397 × 36 |
| Valores observados | 10.658 | 10.658 |
| Soma observada (procedimentos aprovados) | 7.335.994 | 7.335.994 |
| Ausências | 3.634 `NULL` com `STATUS_DADO = 'sem_valor_exibido_tabnet'` | 3.634 campos vazios |
| Zeros | 0 | 0 |
| Igualdade par a par (município × mês) | 100% | — |

Para isso, o schema passou a aceitar `ATENDIMENTOS` nulo, com uma restrição que liga o valor ao `STATUS_DADO`. A migração está em [migrar_alinhamento_eda.py](src/db/migrar_alinhamento_eda.py) e [04_migrar_alinhamento_eda.sql](scripts/oracle/04_migrar_alinhamento_eda.sql). Uma ausência nunca é gravada nem exibida como zero. Flórida e Rio Bom continuam no cadastro de 399 municípios, mas não têm série: estão fora da extração TabNet. A dashboard mostra o escopo **397/399**. Os registros da execução estão em [assets/evidencias_alinhamento_eda/](assets/evidencias_alinhamento_eda/).

**O que havia antes (série do pipeline de microdados, substituída).** A série antiga tinha 14.364 linhas: 399 municípios e 3.910 zeros, sem nenhum `NULL`. Diante do CSV, ela apresentava:

- **1.546 pares com divergência numérica**, em 235 municípios, com o CSV sempre maior ou igual. A soma da diferença CSV−Oracle era de **18.679 procedimentos**, com mediana de 6 por par.
- **3.634 ausências do CSV gravadas como zero.**
- **72 registros exclusivos do Oracle** (Flórida e Rio Bom).

A maior concentração estava no Sudeste Paranaense: 7.516 procedimentos, com 36% dos pares divergentes. As causas prováveis são duas, e **nenhuma foi comprovada** por falta dos arquivos antecedentes:

- o extrator antigo lia só os arquivos `PAPR`, deixando de fora residentes do PR atendidos em outras UFs;
- ele filtrava `PA_CMP` igual ao mês do arquivo, descartando aprovações retroativas, que o TabNet soma pelo mês de processamento.

Essa série de microdados foi substituída. A recarga operacional está na seção 7.2.

## 7. Arquitetura e pipeline

### 7.1 Duas trilhas complementares

~~~mermaid
flowchart TD
    SQL["SQL Developer: 01_criar_tabelas.sql<br/>Schema na conta própria"] -.-> CM[("Oracle: REABMAP_MUNICIPIO")]
    A["IBGE + CNES"] --> B["Cadastro municipal<br/>Validação e carga inicial"]
    B --> CM
    K["DATASUS SIA/SUS<br/>CSV canônico da EDA"] --> V["SHA-256 e validação da série"]
    V --> S["Carga SIA/SUS"]
    CM -->|"Pré-requisito: 399 municípios"| S
    S --> C[("Oracle: REABMAP_SIA_MENSAL")]
    C --> D["Tratamento do painel"]
    CM --> D
    D --> E["Treinamento e previsões"]
    E --> MOD["Modelos e métricas locais"]
    E --> F[("Oracle: previsões")]
    CM --> G["Índice territorial experimental"]
    F --> G
    G --> H[("Oracle: índice")]
    C --> I["FastAPI"]
    CM --> I
    F --> I
    H --> I
    I --> J["Dashboard React/Vite"]
    K --> L["Validação de qualidade"]
    L --> M["EDA"]
    M --> N["Experimentação de Machine Learning"]
    N --> O["Resultados e painéis acadêmicos"]
~~~

A trilha operacional segue fontes públicas → ingestão → Oracle FIAP → tratamento → treinamento → previsões → índice → FastAPI → React. A trilha acadêmica utiliza CSV → qualidade → EDA → experimentação → resultados acadêmicos. **Desde 15/11/2026 as duas trilhas usam a mesma série SIA.** A carga operacional lê o CSV da EDA, com hash verificado, e o treino operacional aplica o protocolo do notebook 02, reproduzindo suas métricas (seções 5.5 e 6.3). IBGE e CNES continuam vindo da ingestão operacional.

### 7.2 Orquestração e produtos

A reprodução em conta própria segue o roteiro da [seção 9.2](#92-reprodução-independente-no-oracle-fiap-at-07): **schema manual no SQL Developer → cadastro municipal IBGE/CNES → carga SIA do CSV canônico → treinamento, previsões e índice → API e dashboard**. O cadastro municipal é pré-requisito das cargas seguintes. Os ambientes e os backups estão descritos na seção 9; não é necessário possuir uma `.venv` criada por integrantes do grupo.

O orquestrador [pipeline.py](src/pipeline.py) continua disponível: aplica a migração idempotente do alinhamento EDA, recarrega SIA e executa o treino com índice. Ele não carrega o cadastro municipal e pode tentar redirecionar para `.venv/Scripts/python.exe` se faltar TensorFlow. O roteiro AT-07 usa os módulos diretamente no ambiente escolhido pelo avaliador e a criação manual pelo SQL; criação automática de tabelas pelo Python não integra esse procedimento. A carga SIA e o treino escrevem no Oracle e produzem artefatos: não são verificações de instalação.

| Objeto Oracle | Papel |
|---|---|
| REABMAP_MUNICIPIO | Cadastro e atributos IBGE/CNES |
| REABMAP_SIA_MENSAL | Produção mensal armazenada |
| REABMAP_PREDICAO | Previsões operacionais |
| REABMAP_INDICE | Indicador experimental |
| REABMAP_INGESTAO_LOG | Logs das etapas |

Os recortes distinguem Sudoeste histórico, Paraná, processamento regional e cadastro Brasil; não demonstram série nacional de produção. Microdados DBC/DBF são processados em armazenamento temporário. O banco operacional é Oracle FIAP; a infraestrutura AWS não cria equivalência com um banco RDS.

A persistência das previsões e do índice ocorre em operações separadas, sem um identificador comum de execução. Os arquivos de modelos e métricas também não integram uma transação única. Essas características constituem limitações de rastreabilidade da arquitetura atual, documentadas na [auditoria da pipeline](docs/AUDITORIA_PIPELINE_GS_2026_2.md), que apresenta possibilidades de aprimoramento.

### 7.3 Índice comparativo experimental

O índice combina produção prevista para três meses por 10 mil habitantes, densidade cadastral de fisioterapeutas e proporção de idosos: `z(produção prevista/10 mil) − z(fisioterapeutas/10 mil) + 0,5 × z(idosos)`, com reescala min–max de 0 a 100 no conjunto da rodada. A coluna `indice_vazio` mantém nome legado por compatibilidade.

Esse indicador é relativo ao conjunto analisado e não foi validado como medida assistencial. Pesos, faixas e disponibilidade de denominadores exigem interpretação conforme o [contrato](docs/CONTRATO_DADOS_E_INTERPRETACAO.md); uma medida assistencial validada é proposta de pesquisa da seção 14.

## 8. Dashboard e evidências da interface

**Interface:** SPA React + Vite + Leaflet em `web/`, consumindo FastAPI em `src/api/`.

**Propósito da interface:** priorizar municípios para **investigação territorial** da produção ambulatorial de fisioterapia no SUS do Paraná. A pergunta que o painel responde é “**onde olhar primeiro?**” — não “falta atendimento aqui”. O índice e as faixas **não certificam falta de atendimento**, necessidade clínica nem carência assistencial validada.

O Painel de Confiabilidade Territorial pertence ao notebook acadêmico, conforme a seção 5.4. As seções abaixo documentam o que foi **verificado localmente em 15/11/2026**: a interface rodou contra o Oracle FIAP real depois da carga alinhada à EDA.

### 8.1 Utilidade, leitura e contrato visual

#### Para que serve (e o que não afirma)

| Serve para | Não serve para |
|---|---|
| Ordenar e filtrar municípios por **prioridade de investigação** (faixa do índice experimental ou ausência de índice) | Declarar “vazio de atendimento”, fila reprimida ou falta de fisioterapia no território |
| Destacar **vazio de registro**: série incompleta, células sem valor na fonte, competência parcial | Tratar lacuna TabNet (`-` / `null`) como zero de produção ou como prova de ausência de cuidado |
| Comparar produção observada e prevista **no mesmo conjunto** elegível | Equivaler procedimentos aprovados a pacientes, demanda ou necessidade |
| Apoiar seleção de casos para conferência com equipes locais | Substituir avaliação clínica, auditoria assistencial ou planejamento oficial do SUS |

#### Hierarquia visual do “vazio” operacional

A leitura recomendada do painel, nesta ordem:

1. **Sem índice / série incompleta** (marcadores cinza, filtro “sem índice”) — não há previsão válida; o município entra na fila de investigação por **vazio de registro**, não por carência medida.
2. **Faixa alta do índice experimental** (vermelho no mapa e no ranking) — ordenação relativa desta rodada; prioridade de investigação, não diagnóstico clínico.
3. **Queda ou lacuna na série** (barras “s/v”, mês incompleto, soma parcial) — disponibilidade e magnitude dos registros ao longo do tempo.
4. **Oferta e população no detalhe** (CNES, IBGE) — contexto do denominador; não prova necessidade.

Mapa e ranking existem para responder “onde olhar primeiro?”. KPIs, série e faixa de modelos sustentam a leitura; não deslocam essa prioridade.

#### Vocabulário único

| Usar | Evitar |
|---|---|
| **Prioridade de investigação** (alta / média / baixa / sem índice) | “Falta de atendimento”, “carência”, “necessidade assistencial” |
| **Vazio de registro** / **lacuna** / **sem valor na fonte** | Zero inventado; “não houve produção” quando a fonte não exibiu valor |
| **Procedimentos aprovados** (SIA/SUS, SIGTAP 0302) | “Atendimentos”, “pacientes”, “demanda” |
| **Índice territorial experimental** | “Índice de vazio” como medida clínica; “maiores vazios” como falha assistencial |

Vocabulário fixo da interface: "procedimentos aprovados", "índice territorial experimental", "lacuna/sem valor" (nunca zero) e "prioridade de investigação" / "vazio de registro" (nunca "falta de atendimento").

#### O que cada área mostra

| Área | O que a interface mostra | Regra de dados (API `GET /api/board`) |
|---|---|---|
| Faixa de leitura | Origem da série (SIA/SUS, SIGTAP 0302, residência, mês de processamento, idêntica à EDA), escopo 397/399 com Flórida e Rio Bom citados, número de lacunas, agosto/2026 incompleto e índice **experimental e não clínico**. | `meta.escopo`, `meta.competencia_incompleta = "2026-08"` e `meta.aviso_indice` |
| KPIs | Municípios no filtro; **procedimentos aprovados** de set/2023 a jul/2026, com o número de células sem valor fora da soma; fisioterapeutas CNES (CBO 2236) com data da ingestão; mediana e média do índice experimental, com quantos municípios têm índice; maiores índices. Cada KPI traz unidade, período e fonte (no texto e no *tooltip*). | `meta.indicadores.*` (`unidade`, `periodo`, `fonte`, `nota`). Agosto/2026 fica fora do total. |
| Filtros | Busca por nome (tecla `/`), mesorregião, faixa do índice e prioridade: alta, média, baixa ou **sem índice** (teclas 1–4). Os filtros atualizam KPIs, mapa, ranking e série ao mesmo tempo. | `municipios[].prioridade` vale `sem_indice` quando não há previsão válida |
| Mapa (Leaflet) | 397 marcadores coloridos pela faixa do índice; marcadores **cinza** para municípios sem índice; legenda com nota "relativo à rodada; não é classificação clínica"; *popup* no clique do marcador. | `indice_vazio = null` quando não há índice: nunca é imputado |
| Série temporal | Barras mensais de procedimentos aprovados (36 competências). Uma **lacuna** aparece como barra hachurada "s/v", nunca como zero. Um mês com soma parcial (algum município sem valor) aparece mais claro. **Ago/2026** usa estilo "incompleta". A previsão ago–out/2026 aparece em barras separadas. | `sia[].atendimentos = null` com `status_dado`, e `meta.disponibilidade_mes` |
| Observado × previsto | Compara mai–jul/2026 observado com ago–out/2026 previsto **no mesmo conjunto de municípios**, os que têm previsão. | `predicoes[]` (`previsto`, `previsto_baseline` = Ridge, `previsto_lstm`, `modelo_principal`) |
| Detalhe municipal | Índice (experimental), ou a explicação de por que não há índice; observado mai–jul (ou "incompleto"); previsto; quantas das 36 competências têm valor; oferta CNES, população IBGE e % de idosos (Censo 2022). Inclui o aviso de que procedimentos não equivalem a pacientes nem a demanda. | `demanda_obs_3m` só quando os 3 meses têm valor; `competencias_com_valor` e `competencias_sem_valor` |
| Faixa de modelos | Dois blocos separados. **Teste acadêmico (notebook 02)**: 197 municípios, 591 observações, MAE/RMSE de média móvel, LSTM e Ridge, com selo "publicado" no modelo em uso. **Previsão operacional**: modelo, meses, 216 com e 181 sem previsão, data do treino e commit. | `metricas.academico` e `metricas.operacional` |
| Estados de erro | Uma falha da API ou um bloqueio de qualidade (HTTP 503) mostra uma mensagem e o botão "Tentar de novo". Busca sem resultado mostra um aviso com "Limpar filtros". | A API bloqueia painel inconsistente: ausência sem status declarado, índice fora do painel, etc. |

Um município aparece **sem índice** quando não atende à elegibilidade operacional: entrada de três meses completa e pelo menos oito janelas históricas completas, conforme a seção 5.5 e [protocolo_eda.py](src/modelo/protocolo_eda.py). Uma lacuna na entrada ou histórico insuficiente impede a previsão; isso indica limitação dos registros para o protocolo, não prova de falta de atendimento. Pato Branco (código IBGE 4118501) não tem valor em julho/2026 no CSV acadêmico: fica sem previsão e sem índice. Não foi localizada evidência versionada da conferência anteriormente relatada no TabNet/FTP, nem da causa dessa ausência; não se pode atribuí-la a falta de envio de produção pelo município.

### 8.2 Evidências da dashboard

**Ambiente:**

- Sistema: Windows 10 Pro 10.0.19045.
- Ferramentas: Python 3.12.10, Node v24.13.1, npm 11.8.0, TensorFlow 2.21.0, scikit-learn 1.9.1, pandas 3.1.1, FastAPI 0.163.1, python-oracledb 26.1.0.
- Serviços: API FastAPI em `127.0.0.1:8000`, ligada ao Oracle FIAP; Vite dev em `127.0.0.1:5173`.
- Navegador dos testes: Chromium 159.0.8154.6 (Playwright, *headless*), janela 1600×1280. A figura 8.7 é o recorte do painel do mapa.
- Código: branch `feature/alinhamento-eda-oracle-dashboard`, commit `17da34f` **com alterações locais ainda não commitadas** (revisão visual da dashboard, detalhe municipal e reorganização das evidências em `assets/`).
- Data: 15/11/2026, 20:36 (America/Sao_Paulo, UTC-3).

**Testes integrados (API + UI):** [scripts/evidencias/capturar_dashboard.py](scripts/evidencias/capturar_dashboard.py). Resultado: **19 de 19 aprovados**. O resultado completo está em [resultados.json](assets/evidencias_dashboard/resultados.json).

| Id | Verificação | Resultado observado |
|---|---|---|
| API-01 | Série do contrato EDA | 14.292 linhas, 397 municípios na série, 399 no cadastro, fora: Flórida e Rio Bom |
| API-02 | Ausência = `null` declarado | 3.634 `null` com status; 0 zeros |
| API-03 | Soma igual à EDA | 7.335.994 |
| API-04 | Agosto/2026 incompleto | `competencia_incompleta = 2026-08`; 299 municípios com valor e 98 sem; 3 meses = mai–jul/2026 |
| API-05 | Unidade, período e fonte por indicador | 6 de 6 indicadores completos |
| API-06 | Métricas acadêmicas = notebook 02 | MM 212,60/603,81; LSTM 249,14/1.315,10; Ridge 328,64/1.649,72 |
| API-07 | Previsão sem imputação | 648 previsões = 216 municípios × 3 meses (ago–out/2026) |
| UI-01 | KPIs e faixa de leitura | Origem da série, ago/2026 e índice experimental presentes |
| UI-02 / UI-03 | Ranking e mapa | 60 linhas na primeira página (total 397); 397 marcadores |
| UI-04 | Filtro de mesorregião | Centro Ocidental Paranaense: 25 municípios (esperado 25) |
| UI-05 | Filtro "sem índice" | 181 municípios (esperado 181) |
| UI-06 | Lacunas visíveis | Altamira do Paraná: 22 barras "s/v" = 22 competências sem valor; detalhe "Sem índice" |
| UI-07 | Série + previsão **visível** | Cianorte: 3 barras previstas (ago–out/2026) visíveis na tela, com 73 px de altura cada, dentro da área da série e sem corte; 1 barra incompleta (ago/2026); faixa dos gráficos com 158 px |
| UI-08 | Acadêmico × operacional | Os dois blocos estão presentes, com o selo "publicado" |
| UI-12 | Clique no marcador | Cianorte: cartão com índice 96,1 (alta), 32.109 observados e previstos, 82 fisioterapeutas CNES e 83.579 habitantes |
| UI-09 | Busca sem resultado | Aviso “Nenhum município com nome zzzz-inexistente” e botão “Limpar filtros” |
| UI-10 | Erro 503 simulado | Mensagem de dados bloqueados e botão “Tentar de novo”; esta checagem não tem figura |
| UI-11 | Console do navegador | Sem erros |

O UI-07 passou a conferir a **visibilidade** das barras de previsão (altura mínima, posição dentro da área rolável da série e ausência de corte), e não só a presença delas na página.

**Capturas** (Oracle real, mesma execução, 20:36). O anúncio fica imediatamente acima da figura que ele descreve. Pastas de apoio: `assets/evidencias_dashboard/` e `assets/evidencias_alinhamento_eda/`.

**Figura 8.1 — Visão geral, sem filtro.** Faixa de leitura (série da EDA, 397 de 399, Flórida e Rio Bom, 3.634 lacunas, ago/2026 incompleto), KPIs (397 municípios, 7.248.172 procedimentos aprovados, 9.172 fisioterapeutas, mediana/média 55,5/55,9), mapa do Paraná, ranking a partir de São Jorge do Patrocínio (100,0) e série com a previsão ago–out/2026. A faixa de modelos marca a média móvel como publicada.

<p align="center">
  <img src="assets/evidencias_dashboard/01_visao_geral.png" alt="Figura 8.1 — Visão geral da dashboard, sem filtro" width="920" />
</p>

**Figura 8.2 — Mesorregião Centro Ocidental Paranaense.** O KPI de municípios passa a 25, o mapa concentra os marcadores nessa mesorregião, o ranking lista só esses municípios e o título da série passa a ser Centro Ocidental Paranaense.

<p align="center">
  <img src="assets/evidencias_dashboard/02_filtro_mesorregiao.png" alt="Figura 8.2 — Filtro da mesorregião Centro Ocidental Paranaense, 25 municípios" width="920" />
</p>

**Figura 8.3 — Só municípios sem índice.** 181 municípios, marcadores cinza, ranking com “s/i” e bloco observado × previsto vazio (nenhum município com previsão).

<p align="center">
  <img src="assets/evidencias_dashboard/03_filtro_sem_indice.png" alt="Figura 8.3 — Filtro só sem índice, 181 municípios e marcadores cinza" width="920" />
</p>

**Figura 8.4 — Altamira do Paraná, lacunas.** A série mostra as barras hachuradas “s/v” (lacuna, não zero) e agosto/2026 incompleto, sem barras de previsão. O detalhe à direita diz sem índice: 14 de 36 competências com valor e 22 lacunas.

<p align="center">
  <img src="assets/evidencias_dashboard/04_municipio_com_lacunas.png" alt="Figura 8.4 — Altamira do Paraná com barras s/v e detalhe sem índice" width="920" />
</p>

**Figura 8.5 — Cianorte, série e previsão.** Agosto/2026 aparece em destaque (competência incompleta) e ago–out/2026 em três barras tracejadas. O comparador marca Δ 0. O detalhe mostra índice 96,1 (alta) e 32.109 procedimentos observados e previstos.

<p align="center">
  <img src="assets/evidencias_dashboard/05_municipio_serie_previsao.png" alt="Figura 8.5 — Cianorte com agosto incompleto, previsão ago–out/2026 e delta zero" width="920" />
</p>

**Figura 8.6 — Busca sem resultado.** O campo de município contém “zzzz-inexistente”. O aviso diz que nenhum município tem esse nome e oferece “Limpar filtros”. Os KPIs ficam em traço, o mapa não tem marcador (“Nenhum município no filtro atual”) e o ranking fica vazio.

<p align="center">
  <img src="assets/evidencias_dashboard/06_busca_sem_resultado.png" alt="Figura 8.6 — Busca zzzz-inexistente, aviso e Limpar filtros" width="920" />
</p>

**Figura 8.7 — Clique no marcador de Cianorte.** O cartão aberto sobre o mapa mostra o índice territorial experimental 96,1 (alta), os procedimentos observados e previstos (32.109 no total; 10.703 em ago, set e out/2026), 82 fisioterapeutas CNES e 83.579 habitantes.

<p align="center">
  <img src="assets/evidencias_dashboard/07_mapa_clique.png" alt="Figura 8.7 — Cartão de Cianorte aberto no clique do marcador" width="920" />
</p>

**Testes automatizados históricos:** a [saída de pytest](assets/evidencias_dashboard/pytest.txt), identificada como `17da34f` com alterações locais e datada de 15/11/2026, 19:36:44 (America/Sao_Paulo), registra **448 aprovados, 6 ignorados e 717 subtestes aprovados**, sem falhas, em 73,07 s. O log termina em 100%, mas não registra comando, seleção de suítes, quantidade coletada ou versão Python; isoladamente, não comprova descoberta completa. A sessão integrada das 20:36 acima identifica seu próprio ambiente. O [build preservado](assets/evidencias_dashboard/build_web.txt) é das 19:37:59, sem erros. Esses registros precedem a captura integrada; a seção 12 distingue suas contagens e limitações.

**Alcance:** homologação **local** (Vite + Oracle FIAP). Não cobre móveis, acessibilidade formal, carga ou imagem de produção.

### 8.3 Publicação e demonstração

A demonstração desta entrega é a execução local da seção 9.3, com as evidências da seção 8.2. A hospedagem pública na AWS é implementação futura. O desenho já está no repositório: a API FastAPI e o SPA React sobem no mesmo container, o Oracle FIAP continua o único banco, e a recarga da série, o treino e o índice seguem a seção 9.2.

| Peça já no repositório | Papel na implementação futura |
|---|---|
| [infra/Dockerfile](infra/Dockerfile) | Imagem única. O estágio Node.js 22 gera o SPA; o estágio Python 3.12 instala [requirements-api.txt](requirements-api.txt), copia `src/` e `models/metricas.json` e serve a API com uvicorn na porta 8000. O build do front usa a mesma origem (`/api`), sem `VITE_API_URL`. |
| [.dockerignore](.dockerignore) | Deixa de fora da imagem `.env`, `.aws`, `.venv`, `notebooks/` e `web/node_modules`. |
| [AWS_COLOCAR.md](AWS_COLOCAR.md) | Roteiro: teste local com Docker, envio da imagem ao Amazon ECR, segredo `fisiomapa/oracle` no AWS Secrets Manager e serviço Amazon App Runner na porta 8000, em `us-east-1`, sem VPC, com saída para o Oracle FIAP na porta 1521. O caminho opcional publica só o SPA em S3 e CloudFront. O orçamento previsto é de 5 USD, sem NAT Gateway, RDS nem endpoint SageMaker. |
| [infra/cloudformation-apprunner.yml](infra/cloudformation-apprunner.yml) | Template do repositório ECR `fisiomapa` e do App Runner, com o segredo Oracle e o domínio `fisiomapa.gofisio.com.br`. |
| [infra/cloudformation.yml](infra/cloudformation.yml) | Template opcional do bucket S3 privado para um front separado da API. |
| [infra/DNS_fisiomapa.gofisio.com.br.md](infra/DNS_fisiomapa.gofisio.com.br.md) | Registros DNS do subdomínio depois que o App Runner existir. O health previsto é `https://fisiomapa.gofisio.com.br/api/health`. |
| [scripts/deploy_fisiomapa_aws.ps1](scripts/deploy_fisiomapa_aws.ps1) | Script que encadeia CloudFormation, build da imagem e publicação no ECR. Exige Docker, AWS CLI autenticado e o ARN do segredo Oracle. |
| [docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) | Condições de segurança, de segredo, de imagem e de conectividade com o Oracle a revisar antes de executar esse script. |


## 9. Execução da aplicação

<a id="iniciar-o-painel-fisiomapa"></a>

### 9.1 Preparação dos ambientes Python e Node.js

Use uma cópia do repositório, uma conta Oracle FIAP própria e diretórios de ambiente novos. Execute os comandos Python a partir da raiz; `python` deve apontar ao ambiente ativo da etapa. A API não exige TensorFlow. Cadastro CNES e treinamento têm dependências diferentes: não instale todos os requirements indiscriminadamente no mesmo ambiente.

| Ambiente | Referência Python | Instalação após ativação |
|---|---|---|
| Cadastro municipal e carga SIA | 3.12; API local observada em 3.12.10 | `python -m pip install -r requirements-api.txt "dbfread>=2.0.7" "pyreaddbc>=1.0"` |
| Treinamento operacional com LSTM | **3.12.10**, com TensorFlow **2.21.0**, conforme a reprodução operacional AT-07 informada | `python -m pip install -r requirements-notebooks-ml.txt -r requirements-api.txt "joblib>=1.4.0"` |
| API | 3.12; referência também do container | `python -m pip install -r requirements-api.txt` |

[requirements-api.txt](requirements-api.txt) inclui Oracle, dotenv, pandas e NumPy; os leitores CNES adicionais estão declarados em [requirements.txt](requirements.txt). O conjunto [requirements-notebooks-ml.txt](requirements-notebooks-ml.txt) fixa TensorFlow 2.21.0, scikit-learn 1.9.1, NumPy 2.4.6 e pandas 3.1.1. Seu cabeçalho registra o **ambiente acadêmico histórico Python 3.11.9**, mantido na seção 10.2. Para a tutoria, a referência operacional é **Python 3.12.10 + TensorFlow 2.21.0**, utilizado na reprodução AT-07 informada e também no [registro de 15/11](docs/AUDITORIA_PIPELINE_GS_2026_2.md#10-atualização-de-15112026--alinhamento-eda--oracle--dashboard). O comando reaproveita os pins ML existentes, acrescentando Oracle/`python-dotenv` pelos requisitos da API e `joblib` para os artefatos. Ele é o procedimento de preparação de um ambiente novo; não representa uma instalação limpa já validada na máquina do avaliador nem um lock completo. Interrompa se a instalação falhar; preserve os pins e registre a incompatibilidade. Nenhum arquivo de dependências foi alterado nesta revisão.

Crie os três ambientes separadamente. Exemplos no PowerShell, com Python 3.12 instalado e os destinos ainda inexistentes; confira a versão de correção **3.12.10**, pois o seletor `-3.12` sozinho não a garante:

~~~powershell
py -3.12 -m venv venv/at07-dados
py -3.12 -m venv venv/at07-ml
py -3.12 -m venv venv/at07-api
~~~

Ative apenas um por terminal e execute a instalação correspondente da tabela. Para trocar, use `deactivate` antes da outra ativação.

| Ambiente | Ativação no PowerShell | Ativação no Linux/macOS |
|---|---|---|
| Dados | `.\venv\at07-dados\Scripts\Activate.ps1` | `source venv/at07-dados/bin/activate` |
| ML | `.\venv\at07-ml\Scripts\Activate.ps1` | `source venv/at07-ml/bin/activate` |
| API | `.\venv\at07-api\Scripts\Activate.ps1` | `source venv/at07-api/bin/activate` |

No Linux/macOS, crie com `python3.12 -m venv venv/at07-dados`, `python3.12 -m venv venv/at07-ml` e `python3.12 -m venv venv/at07-api`. A portabilidade desses comandos não constitui validação funcional nesses sistemas. Confira `python --version` e `python -m pip --version` no ambiente ativo antes de instalar. Os ambientes locais de quem desenvolveu o projeto não são distribuídos. Para EDA e kernels acadêmicos históricos, use a seção 10, separadamente.

O frontend usa [web/package.json](web/package.json) e [web/package-lock.json](web/package-lock.json). Use **Node.js 22.12 ou superior compatível com o lock**; a restrição do Vite é `^20.19.0 || >=22.12.0`, e o container usa Node 22. A instalação é `npm ci` em `web/` (seção 9.3).

### 9.2 Reprodução independente no Oracle FIAP (AT-07)

Esta sequência documenta a reprodução funcional informada na AT-07, confrontada com o código e os registros existentes. Ela não depende das credenciais, tabelas ou ambientes de integrantes do grupo. Esta atualização documental não repete cargas, treinamento ou consultas Oracle.

#### 9.2.1 Criar o schema manualmente

No SQL Developer, crie uma conexão com o usuário e a senha Oracle FIAP do avaliador. Host, porta e serviço seguem [src/api/.env.example](src/api/.env.example). A conta precisa ter os privilégios e a quota necessários para criar seus próprios objetos. Abra [scripts/oracle/01_criar_tabelas.sql](scripts/oracle/01_criar_tabelas.sql) e execute o script completo, como script (F5).

O arquivo cria as cinco tabelas da seção 7.2, o índice explícito `IDX_REABMAP_SIA_MES` e a sequência `REABMAP_LOG_SEQ`; o Oracle também pode criar índices de suporte às chaves primárias. Os objetos pertencem ao usuário conectado. O SQL já inclui `ATENDIMENTOS` anulável, `STATUS_DADO` e as colunas de previsão do contrato EDA. Em uma conta inicialmente vazia, não é necessário aplicar a migração histórica `04_migrar_alinhamento_eda.sql`. Este roteiro adota a criação manual, mesmo que o comentário do SQL também cite o criador Python. O script é de primeira criação; se os objetos já existirem, confira-os antes de repetir, sem apagá-los.

Confira no SQL Developer, na mesma conexão:

~~~sql
SELECT object_name, object_type, status
FROM user_objects
WHERE object_name IN (
    'REABMAP_MUNICIPIO', 'REABMAP_SIA_MENSAL', 'REABMAP_PREDICAO',
    'REABMAP_INDICE', 'REABMAP_INGESTAO_LOG',
    'IDX_REABMAP_SIA_MES', 'REABMAP_LOG_SEQ'
)
ORDER BY object_type, object_name;
~~~

O resultado esperado tem sete objetos com status `VALID`.

#### 9.2.2 Configurar a conexão própria

Crie `src/api/.env` a partir de [src/api/.env.example](src/api/.env.example), sem sobrescrever um arquivo existente. O [.env.example](.env.example) da raiz é a referência dos parâmetros operacionais e aponta para esse arquivo de credenciais; não contém usuário ou senha Oracle.

~~~dotenv
ORACLE_HOST=oracle.fiap.com.br
ORACLE_PORT=1521
ORACLE_SERVICE=ORCL
ORACLE_USER=SEU_USUARIO_FIAP
ORACLE_PASSWORD=SUA_SENHA_FIAP
~~~

Substitua os dois marcadores apenas no arquivo local. [src/db/conexao.py](src/db/conexao.py) usa `oracledb` em modo thin, sem exigir Oracle Instant Client. API, cargas e treino leem a mesma configuração: variáveis já definidas no processo têm prioridade, depois `src/api/.env`, depois `.env` da raiz. Verifique se o terminal não herdou variáveis Oracle de outra conta. O carregamento acontece ao conectar; não publique os arquivos `.env` nem copie credenciais de integrantes do grupo.

#### 9.2.3 Cadastrar os 399 municípios antes da série SIA

No ambiente **dados**, valide primeiro:

~~~shell
python -m src.ingestao.cadastro_municipal
~~~

[cadastro_municipal.py](src/ingestao/cadastro_municipal.py) coleta IBGE/CNES para os 399 municípios do Paraná, independentemente do `RECORTE` da raiz, e associa as dez mesorregiões históricas. Sem `--gravar`, usa rede e processamento temporário CNES, mas não conecta ao Oracle. Não é validação offline. A rotina integra e valida códigos, atributos, duplicidades, fontes e cobertura.

Confira `municipios: 399`, `mesorregioes: 10`, `persistido: false`, as ausências e `completo_para_pipeline: true`. Preserve o resumo com as fontes, competência e diagnósticos de cada execução. Se a completude for `false`, interrompa e examine `ausencias_detalhadas`; o indicador é diagnóstico e não impede automaticamente uma gravação solicitada.

Após conferir o resumo e a conta de destino, faça a carga inicial:

~~~shell
python -m src.ingestao.cadastro_municipal --gravar
~~~

O resultado deve indicar `persistido: true` e `linhas_processadas: 399`. A rotina chama `gravar_municipios(..., criar_tabelas=False)`: exige a tabela manual, não cria objetos e faz `MERGE` pela chave IBGE. Em uma repetição, atualiza atributos existentes; não apaga SIA, previsões ou índice.

Na coleta real informada na AT-07, o IBGE ficou completo. O CNES `PFPR2609.dbc` (2026-09) continha 74 registros de profissionais em Uniflor (4128302), nenhum elegível CBO 2236. A cobertura comprovada permite contagem e taxa zero com população válida. Zero cadastral não demonstra inexistência de fisioterapeutas em atividade. Sem cobertura ou com dado efetivamente indisponível, preserve `NULL`; a regra completa está no [contrato de dados](docs/CONTRATO_DADOS_E_INTERPRETACAO.md#fisioterapeutas).

Validação e gravação são coletas distintas, e a rotina seleciona as referências mais recentes disponíveis. Não há opção de fixar a competência ou reutilizar um snapshot offline. Compare as fontes e os diagnósticos dos dois resumos; novas publicações podem alterar os atributos. A evidência municipal real desta documentação foi informada na finalização da AT-07; o teste de Uniflor no repositório é uma regressão simulada, não um log dessa coleta.

#### 9.2.4 Carregar a série SIA/SUS canônica

Ainda no ambiente **dados**, confira o CSV local sem acessar Oracle ou baixar microdados:

~~~shell
python -m src.ingestao.carga_eda
~~~

[carga_eda.py](src/ingestao/carga_eda.py) verifica os bytes do CSV versionado e seu SHA-256 antes de preparar a carga. O contrato da [seção 6.2](#62-integridade-e-preservação-dos-bytes) é **14.292 registros, 397 municípios, 36 competências (set/2023–ago/2026), 10.658 observados e 3.634 ausências**. Uma divergência de hash bloqueia a carga: não regrave ou converta o CSV para contornar a conferência.

Antes da gravação, preserve o estado das tabelas da própria conta:

~~~shell
python scripts/oracle/backup_reabmap.py
~~~

O backup gera CSVs, DDL e manifesto com hashes em um diretório novo `backups/oracle_<data_hora>/`, ignorado pelo Git. Confira `todas_ok: true` e `ddl_ok: true`; se falhar, interrompa. Somente após essa conferência, execute:

~~~shell
python -m src.ingestao.carga_eda --gravar
~~~

A carga exige os 399 municípios já cadastrados e **substitui integralmente SIA, previsões e índice existentes**, numa transação de recarga da série. Não é carga incremental. Depois confere contagens e relê os pares para comparar valor e status com o CSV.

Confira `persistido: true`, `validacao_pos_carga.igualdade_100pct: true` e os totais anteriores. As 3.634 ausências são `ATENDIMENTOS NULL` com `STATUS_DADO='sem_valor_exibido_tabnet'`, sem imputação artificial. **Flórida e Rio Bom permanecem no cadastro de 399, mas não aparecem na extração SIA de 397**; não criar linhas artificiais. Evidência preservada: [02_carga_sia.json](assets/evidencias_alinhamento_eda/02_carga_sia.json).

#### 9.2.5 Preservar artefatos e executar treinamento, previsões e índice

Antes de qualquer novo treinamento, copie os artefatos históricos para um destino novo, sem sobrescrever backups anteriores. O backup Oracle não inclui modelos. O comando portátil abaixo copia toda a pasta `models/`, incluindo, quando presentes, `metricas.json`, `modelo_baseline.joblib` e `modelo_lstm.keras`:

~~~shell
python -c "from datetime import datetime; import shutil; shutil.copytree('models', 'backups/models_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))"
~~~

Confira a cópia antes de continuar. Ative o ambiente **ML**, com TensorFlow instalado, e execute da raiz:

~~~shell
python -m src.modelo.treino_eda --gravar
~~~

[treino_eda.py](src/modelo/treino_eda.py) lê Oracle, confere a igualdade com o CSV, aplica o protocolo do notebook 02, gera previsões e calcula o índice territorial experimental. O comando grava métricas/modelos locais, substitui as previsões e o índice Oracle e registra logs. Mesmo sem `--gravar`, esse módulo lê Oracle e treina; não o use para testar a instalação. A rota documentada inclui LSTM e exige TensorFlow, independentemente do comentário antigo sobre fallback em `requirements.txt`.

A execução validada informada na AT-07 gerou **648 previsões (três meses para 216 municípios) e 216 índices**. [03_treino.json](assets/evidencias_alinhamento_eda/03_treino.json) registra esses mesmos totais na execução anterior de alinhamento EDA; a modificação local de `models/metricas.json`, fora do staging, resume a rodada de 16/11/2026 (proveniência na seção 5.5). São resultados de execuções identificadas, não garantias para futuras bases, competências, ambientes ou critérios de elegibilidade. O cadastro continua com 399 municípios; não completar previsões ou índices ausentes com zero.

As previsões representam **procedimentos ambulatoriais aprovados**, não pacientes, demanda reprimida ou necessidade clínica. O índice é relativo à rodada e experimental, sem classificação clínica validada (seções 5 e 7.3). Modelos, métricas, previsões e índice não formam uma transação única; preserve os backups e os resumos para identificar a rodada.

#### 9.2.6 Conferir os produtos na conta do avaliador

No SQL Developer, após as etapas anteriores:

~~~sql
SELECT COUNT(*) AS municipios, COUNT(DISTINCT mesorregiao) AS mesorregioes
FROM reabmap_municipio;

SELECT COUNT(*) AS linhas, COUNT(DISTINCT codigo_ibge) AS municipios,
       COUNT(DISTINCT ano_mes) AS competencias,
       COUNT(*) - COUNT(atendimentos) AS ausencias
FROM reabmap_sia_mensal;

SELECT COUNT(*) AS previsoes, COUNT(DISTINCT codigo_ibge) AS municipios
FROM reabmap_predicao;

SELECT COUNT(*) AS indices FROM reabmap_indice;
~~~

Na reprodução validada: cadastro **399/10**; SIA **14.292/397/36/3.634**; previsões **648/216**; índices **216**. Para novas rodadas, confronte previsões e índices com o resumo do treino e seus critérios de elegibilidade, preservando o contrato do CSV. Depois inicie os serviços da seção seguinte. Se o banco já estiver preparado, abrir a aplicação exige apenas essa próxima etapa.

### 9.3 Subir a API e o dashboard

No terminal da API, na raiz, ative o ambiente **API** preparado na seção 9.1:

~~~shell
python -m src.api.app
~~~

Em outro terminal, com Node/npm disponíveis:

~~~shell
cd web
npm ci
npm run dev
~~~

| Recurso | Endereço local esperado | Verificação |
|---|---|---|
| Aplicação | `http://127.0.0.1:5173` | Dashboard com filtros municipais/regionais, séries, previsões e índice |
| Board JSON | `http://127.0.0.1:8000/api/board` | HTTP 200, `meta.origem: oracle`, `meta.escopo.municipios_serie: 397`, `meta.escopo.municipios_cadastro_pr: 399` e lacunas preservadas |
| Health | `http://127.0.0.1:8000/api/health` | `{"ok":true,"produto":"FisioMAPA"}`; verifica o serviço, não o Oracle |

Abra esses endereços no navegador. O Vite encaminha `/api` à porta 8000; se 5173 estiver ocupada, confira a porta anunciada pelo servidor. HTTP 503 no board indica fonte indisponível ou dados bloqueados pela validação: confira a configuração da própria conta e os produtos da seção 9.2. Health positivo sozinho não valida banco e interface. O frontend atual depende da API/Oracle, sem fallback automático para snapshot.

Na execução validada, o painel usa cadastro 399/SIA 397, apresenta lacunas como ausentes e mantém municípios sem previsão ou índice identificados como tais. As evidências históricas da interface permanecem na seção 8.2; quantidades e métricas não são substituídas por esta atualização documental. Detalhes de uso em [web/README.md](web/README.md). [AWS_COLOCAR.md](AWS_COLOCAR.md) e as [pendências de infraestrutura](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) continuam referências de implantação futura.

## 10. Reprodutibilidade dos notebooks

### 10.1 Consulta preservada e níveis de reprodução

| Objetivo do avaliador | Procedimento e estado |
|---|---|
| Ler resultados acadêmicos | Abrir os notebooks sem executar células; EDA tem gráficos PNG e tabelas; LSTM tem tabelas estáticas na seção 23 |
| Validar estrutura e arquivos | Usar o ambiente EDA e os validadores locais abaixo; não inicia kernel nem treinamento |
| Executar a EDA novamente | Após validação dos arquivos e conferência do contrato de bytes da seção 6.2, em cópia separada |
| Executar o protocolo LSTM | Nova rodada de treinamento, com ambiente ML, autorização e registro de resultados próprios |
| Recuperar exatamente o ajuste histórico | Pesos/scalers identificados como pertencentes ao experimento não foram localizados; o joblib operacional não comprova esse vínculo |

A consulta dos resultados preservados não exige executar os notebooks. Código e semente não garantem métricas idênticas em hardware/bibliotecas diferentes. Restaurar interação dos widgets sem treino também exige os estados/variáveis necessários, cuja disponibilidade completa não foi comprovada.

### 10.2 Ambientes acadêmicos separados

| Ambiente | Python observado | Bibliotecas fixadas no arquivo específico |
|---|---|---|
| [EDA](requirements-notebooks-eda.txt) | **3.14.4** | pandas 3.0.2; NumPy 2.4.4; Matplotlib 3.10.9; IPython 9.13.0; nbformat 5.10.4; nbclient 0.10.4; ipykernel 7.2.0; jupyter-client 8.8.0 |
| [ML](requirements-notebooks-ml.txt) | **3.11.9** | NumPy 2.4.6; pandas 3.1.1; TensorFlow 2.21.0; scikit-learn 1.9.1; Plotly 7.1.0; ipywidgets 8.1.9; anywidget 0.11.0; nbformat 5.11.1; IPython 9.18.1; ipykernel 7.4.0; jupyter-client 8.10.0 |

Os requirements são registros de ambientes observados, não locks completos de dependências transitivas. O ML não teve instalação independente validada. Não combinar esses arquivos em um só ambiente nem alterar pins para contornar uma falha sem registrar a incompatibilidade.

### 10.3 Preparação futura dos ambientes e kernels

Na raiz de uma cópia de avaliação, verifique os intérpretes já disponíveis:

~~~powershell
py -0p
py -3.14 --version
py -3.11 --version
~~~

Os seletores não garantem a versão de correção: conferir **3.14.4** e **3.11.9**. Se `py` não estiver disponível, use o executável do Python correspondente já instalado. Os exemplos seguintes criam ambientes com nomes novos em `venv/`, diretório ignorado. Use cada sequência na mesma sessão PowerShell, a partir da raiz do projeto.

**EDA — criação, ativação, instalação e registro de kernel:**

~~~powershell
$fisiomapaEdaId = [guid]::NewGuid().ToString("N").Substring(0, 8)
$fisiomapaEdaEnv = "venv\fisiomapa-eda-$fisiomapaEdaId"
$fisiomapaEdaKernel = "fisiomapa-eda-$fisiomapaEdaId"
if (Test-Path $fisiomapaEdaEnv) { throw "Escolha um diretório novo." }
py -3.14 -m venv $fisiomapaEdaEnv
if ($LASTEXITCODE -ne 0) { throw "Falha ao criar o ambiente; interrompa a preparação." }
& "$fisiomapaEdaEnv\Scripts\Activate.ps1"
python --version
python -m pip install -r requirements-notebooks-eda.txt
if ($LASTEXITCODE -ne 0) { throw "Falha na instalação; preserve os requisitos e registre o erro." }
python -m ipykernel install --user --name $fisiomapaEdaKernel --display-name "FisioMAPA EDA $fisiomapaEdaId"
if ($LASTEXITCODE -ne 0) { throw "Falha ao registrar o kernel; interrompa a preparação." }
Write-Output $fisiomapaEdaKernel
~~~

**ML — em outro terminal, preparação separada, sem iniciar treinamento:**

~~~powershell
$fisiomapaMlId = [guid]::NewGuid().ToString("N").Substring(0, 8)
$fisiomapaMlEnv = "venv\fisiomapa-ml-$fisiomapaMlId"
$fisiomapaMlKernel = "fisiomapa-ml-$fisiomapaMlId"
if (Test-Path $fisiomapaMlEnv) { throw "Escolha um diretório novo." }
py -3.11 -m venv $fisiomapaMlEnv
if ($LASTEXITCODE -ne 0) { throw "Falha ao criar o ambiente; interrompa a preparação." }
& "$fisiomapaMlEnv\Scripts\Activate.ps1"
python --version
python -m pip install -r requirements-notebooks-ml.txt
if ($LASTEXITCODE -ne 0) { throw "Falha na instalação; preserve os requisitos e registre o erro." }
python -m ipykernel install --user --name $fisiomapaMlKernel --display-name "FisioMAPA ML $fisiomapaMlId"
if ($LASTEXITCODE -ne 0) { throw "Falha ao registrar o kernel; interrompa a preparação." }
Write-Output $fisiomapaMlKernel
~~~

Use nomes de kernel ainda inexistentes; o sufixo diferencia-os dos kernels históricos. Se a ativação não for permitida, chame diretamente `Scripts/python.exe` do novo ambiente. Não sobrescreva ambientes consolidados nem remova versões fixadas automaticamente.

Os requirements acadêmicos não incluem a interface JupyterLab/Notebook. Abra os arquivos na IDE com suporte Jupyter ou num frontend Jupyter já disponível e selecione o kernel recém-registrado. Os nomes históricos `python3` (EDA) e `fisiomapa-ml` não acompanham o clone. Salve a seleção e eventuais novas execuções apenas em cópias, preservando os notebooks originais.

### 10.4 Arquivos de entrada e validação

A partir da raiz, os arquivos científicos são:

~~~text
data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv
data/qualidade_datasus/manifesto_qualidade.json
notebooks/01_crisp_dm_eda.ipynb
notebooks/02_treinamento_lstm_auditoria.ipynb
~~~

A EDA também lê o [script de qualidade](scripts/qualidade_datasus_csv.py), importa [suficiencia_eda.py](scripts/auditoria/suficiencia_eda.py) e inspeciona o catálogo regional e fontes textuais de metadados. A carga procura a raiz entre o diretório atual e seus ancestrais, permitindo raiz ou `notebooks/`. Todos esses caminhos estão no Git atual.

No ambiente EDA:

~~~powershell
Get-FileHash -Algorithm SHA256 data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py
~~~

O primeiro validador confere a fonte e os critérios de qualidade sem gravar; o segundo confere estrutura dos notebooks e os hashes de fonte, derivado e script contra o manifesto, sem executar células. **Se o hash divergir da referência da seção 6.2, interromper, sem converter dados ou desabilitar a guarda.** A correção de representação foi validada em checkout isolado antes de sua integração à `main` no PR #3, mantendo essas verificações estritas.

### 10.5 Abertura, ordem de execução e resultados históricos

1. Para leitura imediata, abrir os dois notebooks sem executar. Consultar na EDA as seções 4.6 e 6; na LSTM, as seções 19, 22.5/22.8 e 23.
2. Para futura execução da EDA, conferir o contrato de bytes da seção 6.2 e obter validação bem-sucedida. Salvar uma cópia com nome novo, por exemplo em `logs/notebooks-copias/`, mantendo o diretório de trabalho na raiz ou em uma subpasta do projeto.
3. Selecionar nessa cópia o kernel EDA criado; executar as **15 células Python em ordem**, desde carga/qualidade até verificação final. Conferir erros, períodos, coortes e figuras e salvar a nova evidência separadamente.
4. A LSTM tem **33 células Python**; a execução integral inclui treinamento, backtesting e outras avaliações. A leitura dos resultados preservados não exige executá-las. Uma nova rodada deve percorrer o protocolo em ordem, com planejamento e autorização próprios.
5. Não executar células de treino apenas para restaurar um widget. O estado incompleto exige investigação própria; a recuperação da interação não foi demonstrada.

O runner histórico `scripts/auditoria/reproduzir_eda.py` regrava o notebook original e saídas de auditoria; não é o procedimento padrão de execução em cópia. Outros scripts históricos dependem de exports/backups ignorados ou fazem Oracle/rede quando invocados. O [relatório da consolidação documental](docs/RELATORIO_DOC_01.md) registra a distinção entre instruções futuras e verificações realizadas.

## 11. Estrutura do repositório

~~~text
FisioMAPA/
├── README.md                         # Apresentação e instruções do projeto
├── AWS_COLOCAR.md                   # Referência de implantação
├── .env.example
├── config/                         # Critérios de entrega por componente
├── data/
│   ├── eda/                        # CSV acadêmico
│   └── qualidade_datasus/          # Derivado e manifesto
├── assets/
│   ├── evidencias_dashboard/       # Capturas e resultados da interface
│   └── evidencias_alinhamento_eda/ # Registros de migração, carga e treino
├── docs/                           # Auditorias, contratos e guias
├── infra/                          # Docker e infraestrutura
├── models/                         # Métricas e artefato operacional
├── notebooks/                      # EDA e experimento LSTM
├── scripts/
│   ├── auditoria/
│   └── oracle/                     # Administração; fora do setup de leitura
├── src/
│   ├── api/
│   ├── db/
│   ├── ingestao/
│   ├── modelo/
│   ├── tratamento/
│   ├── indice.py
│   └── pipeline.py
├── tests/
├── web/                            # React/Vite/Leaflet
├── requirements.txt
├── requirements-api.txt
├── requirements-notebooks-eda.txt
└── requirements-notebooks-ml.txt
~~~

A árvore resume os caminhos relevantes. `logs/` e `data/auditoria_20261114_lote*/` contêm evidências locais ignoradas; referências históricas a essas pastas não garantem sua presença no clone. Há resumos versionáveis em documentos e nas evidências da auditoria recente. Credenciais, microdados, runtimes e backups não devem ser distribuídos automaticamente.

## 12. Testes e evidências

**Validação mais recente da AT-07 (16/11/2026), informada pela responsável:** suíte completa executada no ambiente `FisioMAPA_AT07_venv`, com `python -m pytest tests/ -q --tb=short`: **535 testes aprovados, 715 subtestes aprovados, quatro avisos de compatibilidade com pandas, nenhuma falha e duração de 35,47 segundos**. A saída correspondente não foi localizada nas evidências disponíveis; este registro preserva o resultado comunicado, sem declarar conferência independente do log ou nova execução nesta revisão. Quantidades coletadas e ignoradas não foram informadas e não são inferidas desses totais.

Os registros históricos abaixo são separados dessa validação atual informada. Testes coletados, aprovados, ignorados, subtestes e verificações integradas têm significados distintos; seus totais não são somados nem utilizados para explicar divergências sem evidência.

| Registro histórico | Data, ambiente e escopo comprovados ou declarados | Coleta e resultados |
|---|---|---|
| [Saída de pytest da dashboard](assets/evidencias_dashboard/pytest.txt) | 15/11/2026, 19:36:44 (America/Sao_Paulo), `17da34f` com alterações locais. Execução encerrada em 100%; comando, seleção de suítes e ambiente Python não registrados no log | Quantidade coletada não explicitada; **448 aprovados, 6 ignorados, 717 subtestes aprovados**, 4 avisos, 73,07 s. Não comprova isoladamente o escopo da suíte completa |
| Declaração anterior deste README; a [auditoria de alinhamento, seção 10](docs/AUDITORIA_PIPELINE_GS_2026_2.md#10-atualização-de-15112026--alinhamento-eda--oracle--dashboard) também relata 458/6 | Este README declarava, em 15/11/2026, bateria completa na raiz com `python -m pytest -q`, Python 3.12.10, sem Oracle real; horário não registrado | O README declarava **464 coletados, 458 aprovados, 6 ignorados**, nenhuma falha, 47,02 s. A saída correspondente não foi localizada; escopo completo e contagens não foram reconfirmados. A auditoria não registra todos esses metadados |
| Referência a 422 testes e 710 subtestes de auditoria anterior | Registro referido pela responsável nesta revisão; data, ambiente e escopo completo/parcial não comprovados nas evidências consultadas | **422 testes e 710 subtestes**, sem saída localizada para distinguir coletados, aprovados e ignorados. Não equivale aos 717 subtestes do log acima |

Os resultados 448/6 e 458/6 ficam separados. As evidências disponíveis não permitem confirmar se são duas execuções distintas, ainda que ambos os registros apontem 15/11/2026; tampouco permitem presumir que uma contagem esteja errada. Os subtestes não são somados aos testes aprovados. A homologação API/UI da seção 8.2, às 20:36:16, é outra evidência: **19 verificações, 19 aprovadas e nenhuma falha**, em Windows 10, Python 3.12.10 e Node 24.13.1, conforme [resultados.json](assets/evidencias_dashboard/resultados.json). A menção histórica a 18/18 na auditoria é preservada naquele documento; o JSON comprova 19/19 para a sessão identificada. Nenhum desses totais é atribuído automaticamente à reprodução independente AT-07.

A **auditoria de pipeline de 14/11/2026** registrou **180 testes locais aprovados em dez suítes**, sem Oracle, rede, treinamento ou execução dos notebooks. Foi uma execução dirigida, não uma descoberta completa da suíte; o [fechamento](docs/evidencias_auditoria_gs_2026_2/fechamento.json) identifica a base `93b4e22` e America/Bahia, mas não documenta a versão Python. Esse total permanece como registro histórico, separado das demais execuções.

| Suíte | Testes aprovados naquela execução |
|---|---:|
| Qualidade do CSV | 14 |
| Suficiência EDA | 8 |
| Validação do painel | 40 |
| Cadastro do painel | 11 |
| Histórico do painel | 11 |
| Limites do painel | 35 |
| Adaptador de tratamento | 9 |
| Leitura do painel com conexões falsas | 7 |
| Índice auditável | 32 |
| Integração da persistência com conexões falsas | 13 |
| **Total** | **180** |

Os comandos, as saídas e os limites dessa execução de 14/11 constam no índice documental da seção 12.1. Contagens de testes de outros lotes não são somadas àquele total histórico.

| Tipo de evidência | O que sustenta |
|---|---|
| Verificação estática | Sintaxe, estrutura, caminhos, hashes e conteúdo documental; não demonstra interação |
| Testes locais/unitários | Contratos de software e casos controlados, com banco falso quando necessário |
| Avaliação acadêmica dos modelos | Erros retrospectivos nas coortes e períodos descritos na seção 5 |
| Homologação integrada | Comportamento da aplicação, API/React e banco: evidência histórica local de 15/11/2026 na seção 8.2 (19 verificações aprovadas). Publicação ainda pendente |

A verificação estática anterior abrangeu 75 arquivos Python e 48 células Python dos notebooks, sem executá-los. A EDA preserva 58 outputs e oito PNG; a LSTM, 92 outputs. Os relatórios documentais do índice registram a conferência das referências, sem renovar as métricas.

Para uma futura conferência dirigida, no ambiente EDA, comandos existentes incluem:

~~~powershell
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
python -B -X utf8 -m unittest discover -s tests -p test_suficiencia_eda.py -v
~~~

Esses dois comandos conferem a qualidade do CSV e a suficiência da EDA. A qualidade espera os bytes CRLF do arquivo versionado. Parte dos testes históricos lê evidências locais que não acompanham o clone.

### 12.1 Rastreabilidade documental e evidências de auditoria

Este índice reúne os documentos e as evidências versionados no projeto. Datas, versões e resultados pertencem aos respectivos registros; auditorias históricas e verificações locais não substituem resultados científicos nem homologação integrada.

| Arquivo ou documento | Finalidade | Evidência ou informação disponível |
|---|---|---|
| [Auditoria da pipeline](docs/AUDITORIA_PIPELINE_GS_2026_2.md) | Diagnóstico técnico de 14/11/2026 | Contratos entre etapas, persistência separada, reprodução e limites da auditoria. |
| [Auditoria consolidada dos dados](docs/AUDITORIA_CONSOLIDADA_DADOS.md) | Histórico dos lotes de dados e avaliação acadêmica | Coortes, QD-01, diferenças CSV/Oracle, resultados preservados e pendências de cada fechamento. |
| [Auditoria de Machine Learning — Bloco 3B](docs/AUDITORIA_ML_BLOCO3B.md) | Histórico metodológico da trilha operacional | Separação temporal, normalização, identidade dos modelos e distinção entre avaliação e previsão; não substitui o experimento acadêmico. |
| [Auditoria do índice — Bloco 3C](docs/AUDITORIA_INDICE_BLOCO3C.md) | Histórico da validação do indicador experimental | Fórmula, denominadores, ausências e limites de interpretação; não certifica necessidade assistencial. |
| [Relatório DOC-01](docs/RELATORIO_DOC_01.md) | Histórico da consolidação documental | Conferências de resultados e reprodução que fundamentaram o README candidato daquela etapa. |
| [Relatório DOC-02](docs/RELATORIO_DOC_02.md) | Histórico da promoção do README | Substituição controlada do documento principal, verificações locais e referências históricas preservadas. |
| [Relatório DOC-03](docs/RELATORIO_DOC_03.md) | Histórico da revisão editorial | Organização da apresentação, preservação técnica e reservas da dashboard. |
| [Contrato de dados e interpretação](docs/CONTRATO_DADOS_E_INTERPRETACAO.md) | Definições e proposta de rastreabilidade | Unidades, períodos, denominadores, índice relativo e contrato mínimo de linhagem; não comprova vínculo dos modelos legados. |
| [Guia de interpretação para o gestor](docs/GUIA_INTERPRETACAO_GESTOR.md) | Orientação de leitura e investigação | Encaminhamentos documentais e distinções entre produção, disponibilidade de dados e necessidade clínica. |
| [Registro de melhorias](docs/REGISTRO_MELHORIAS_GEORGIA.md) | Histórico de implementação e validação | Decisões, alterações e testes registrados nos respectivos lotes, sem renovar os resultados. |
| [Acompanhamento da entrega](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Registro administrativo histórico | Preserva pendências de cada etapa e a correção CSV integrada à main; os estados técnicos posteriores e os controles ainda sem comprovação estão separados na seção 16.2. |
| [Manifesto de qualidade](data/qualidade_datasus/manifesto_qualidade.json) | Identidade e regras da camada CSV | Hashes de fonte, derivado e script; contagens, critérios de qualidade e seleção dos 197 municípios. |
| [verificacoes.json](docs/evidencias_auditoria_gs_2026_2/verificacoes.json) | Verificações locais da auditoria de 14/11 | Comandos/resultados de testes, sintaxe, hashes e diagnóstico CRLF/LF daquela versão; sem Oracle, rede ou treinamento. |
| [fechamento.json](docs/evidencias_auditoria_gs_2026_2/fechamento.json) | Fechamento histórico da auditoria | Total de 180 testes, preservação de arquivos e índice, hashes de artefatos na data do registro. |
| [reproducao_links.json](docs/evidencias_auditoria_gs_2026_2/reproducao_links.json) | Inventário histórico de dependências e links | Distingue caminhos presentes no Git e evidências apenas locais; registra o impedimento de bytes existente naquele momento. |
| [Validação estrutural dos notebooks](docs/evidencias_auditoria_gs_2026_2/notebooks/validacao.json) | Verificação local sem executar células | Estrutura, sintaxe, outputs, hashes do manifesto e limitações dos widgets; não certifica interação ou novo desempenho. |
| [Relatório da correção do CSV](docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md) | Integridade e reprodução do arquivo acadêmico | Regra de atributos, hashes, igualdade tabular e ensaios de checkout; correção incorporada à main pelo PR #3. |
| [Consolidação e higiene DOC-05](docs/RELATORIO_DOC_05.md) | Histórico da revisão editorial e preparação do conjunto de arquivos | Inventário de higiene, atribuições históricas preservadas e estado das worktrees antes do PR #3, com atualização posterior da integração. |

O relatório da correção do CSV e a consolidação DOC-05 estão versionados na `main` desde a integração do PR #3, no commit `70d93f0`. Arquivos ignorados em `logs/` não são destinos deste índice.

## 13. Limitações metodológicas

- **Semântica e cobertura:** produção administrativa não mede pessoas ou necessidade clínica. O CSV e a série `REABMAP_SIA_MENSAL` no Oracle cobrem 397 municípios; o cadastro contém 399, incluindo Flórida e Rio Bom, ausentes da extração SIA. As 3.634 lacunas do TabNet podem ser zeros ou dados não informados, e a fonte não permite distinguir; permanecem `NULL`. As causas da divergência da antiga série de microdados não foram comprovadas (seção 6.3).
- **Coortes e comparação:** os grupos de 130, 172 e 197 respondem a perguntas diferentes. Completude favorece registros contínuos; resultados de uma coorte não representam automaticamente toda a região ou o estado.
- **Tempo e denominadores:** processamento difere de atendimento; agosto/2026 é analisado separadamente. Não há denominadores acadêmicos harmonizados para taxas populacionais/oferta.
- **Predição:** teste principal de três meses, janelas sobrepostas, sensibilidade a escalas e erro municipal; backtesting e três sementes são explorações, sem garantia de generalização ou intervalos calibrados.
- **Reprodução e integração:** a correção CRLF/LF foi incorporada à `main` no commit `70d93f0`; permanecem as limitações de pesos/scalers históricos não identificados, widgets sem estado completo e ausência de rodada comum persistida. Previsões e índice ainda são gravados em transações separadas, mas na mesma execução. Os pesos LSTM operacionais não são versionados. A dashboard tem homologação local (seção 8.2); a implantação não foi atestada.
- **Previsão operacional:** 216 de 397 municípios recebem previsão. Exigir séries completas favorece municípios com registro contínuo. A média móvel publicada é constante no horizonte, e o índice é relativo à rodada.

Esses limites definem o alcance das evidências. A próxima seção organiza como investigá-los e ampliar a utilidade do projeto.

## 14. Roteiro de evolução tecnológica

As propostas de [EVOLUCOES_FUTURAS_DADOS.md](docs/EVOLUCOES_FUTURAS_DADOS.md) e do contrato de rastreabilidade estão organizadas por tema, sem ordenação de prioridade ou cronograma. Os estados abaixo distinguem recursos existentes de investigação e implementação futuras; os efeitos propostos ainda precisam ser avaliados.

### 14.1 Qualidade, integração e rastreabilidade dos dados

| Proposta | Aplicação esperada | Necessidades técnicas | Critério de validação | Estado |
|---|---|---|---|---|
| Versionamento de fontes, manifesto e ID de rodada | Identificar as fontes e os modelos de cada produto e impedir combinações inconsistentes | Hashes, parâmetros, versões, coortes, previsões e métricas vinculadas | Conferência de linhagem e testes de falhas, publicação e consumo em ambiente isolado | Verificador puro opt-in existente; integração e publicação conjunta pendentes |
| Monitoramento de revisões DATASUS | Distinguir revisão de fonte de erro local e conservar histórico auditável | Arquivo, versão, hash, competências, escolhas PAPR, campos, plano anterior/proposto e política de revisão; conciliação PA_CMP/PA_MVM | Detectar alterações sob o mesmo nome, reproduzir diferenças e testar falhas transacionais em ambiente isolado | Guardas locais existentes; monitoramento durável futuro, sem saneamento do histórico Oracle |

### 14.2 Avaliação e modelos preditivos

| Proposta | Aplicação esperada | Necessidades técnicas | Critério de validação | Estado |
|---|---|---|---|---|
| Novos modelos com referências simples | Examinar a estabilidade do desempenho relativo em diferentes períodos | Séries versionadas, múltiplas origens, baselines pertinentes e protocolo congelado | Backtesting com mesmos alvos e horizontes, scaler restrito ao ajuste e métricas por território; evitar seleção no teste final | Evolução futura; os experimentos preservados não incluem esses novos treinos |
| Faixas de incerteza preditiva | Comunicar a dispersão das previsões | Resíduos fora da amostra em várias origens e método de intervalos adequado | Cobertura e largura por horizonte, escala e município, sem calibrar no teste final | Investigação futura; MAE/RMSE existentes não são intervalos |
| Critérios para sinalizar ou suprimir previsões frágeis | Explicar a restrição de uso e o motivo de uma previsão indisponível | Qualidade de entrada, erros retrospectivos, intervalos validados e critérios definidos previamente | Reportar erro e cobertura também dos casos suprimidos, estabilidade e aprovação de uso | Investigação futura; sem limiar arbitrário implementado |
| Monitoramento de degradação preditiva | Identificar mudanças de desempenho após a chegada dos alvos | Previsões congeladas, observações posteriores, revisões e baseline na mesma janela | Erro e cobertura por origem, com política de alerta testada e distinção entre revisão do registro e degradação | Evolução futura; não implica retreinamento ou troca automática de modelo |

### 14.3 Inteligência territorial e análise espacial

| Proposta | Aplicação esperada | Necessidades técnicas | Critério de validação | Estado |
|---|---|---|---|---|
| Fluxos residência–atendimento | Investigar a circulação entre municípios e sua relação com a distribuição dos registros | Origem, destino, competência e referência de aprovação/processamento compatíveis; agregação e sigilo | Conciliar margens municipais e totais da mesma fonte, sem dupla contagem | Estudo futuro; fluxo registrado não demonstra motivo, qualidade ou barreira de acesso |
| Regiões e macrorregiões de saúde | Acrescentar um recorte coerente com a organização assistencial | Catálogo oficial versionado município–região/macrorregião SUS, com vigência | Correspondência única, cobertura, preservação dos totais e períodos comparáveis | Proposta futura; as mesorregiões históricas atuais mantêm sua identificação |
| Moran e LISA | Examinar associações espaciais que orientem investigação | Indicadores comparáveis, tratamento de ausências, malhas e matriz de vizinhança versionadas | Permutações, sensibilidade à vizinhança, estabilidade temporal e múltiplas comparações | Investigação futura, condicionada à compatibilização das fontes; associação não demonstra causa |

### 14.4 Indicadores assistenciais e avaliação de impacto

| Proposta | Aplicação esperada | Necessidades técnicas | Critério de validação | Estado |
|---|---|---|---|---|
| População e envelhecimento compatíveis | Contextualizar volumes por porte e composição municipal | População e estrutura etária por ano, metadados IBGE e correspondência territorial | Cobertura, unicidade, referência temporal, fórmulas e confronto oficial; distinguir estimativa de observação | Proposta dependente de harmonização |
| CNES, SUS e estabelecimentos | Qualificar a descrição cadastral de profissionais, vínculos e oferta | Competência, IDs, CBO, estabelecimento, vínculo SUS, jornada, deduplicação e proteção de identificadores | Reconciliar pessoas, vínculos e estabelecimentos separadamente; testar cobertura e casos sem ID | Dados e método adicionais necessários; cadastro não comprova disponibilidade real, e ausência permanece distinta de zero |
| Filas, espera, capacidade e necessidade | Investigar necessidades não representadas pela produção | Filas deduplicadas, entradas/saídas, tempos de espera, critérios clínicos, capacidade e governança | Auditar cobertura e definição de caso com gestores e confrontar medidas independentes | Investigação futura com fontes externas; filas registradas podem omitir necessidades não manifestadas |
| Indicadores padronizados por população | Comparar volumes considerando porte e, quando viável, composição etária | Numeradores por residência, população, anos e coortes compatíveis; dados e método adicionais para idade | Fórmulas, denominadores e intervalos reproduzíveis; estabilidade em municípios pequenos | Proposta condicionada à harmonização; taxa de procedimentos não mede cobertura de pessoas ou necessidade |
| Validação com gestores | Avaliar compreensão e utilidade no trabalho de investigação | Participantes autorizados, entrevistas, tarefas, exemplos reais e critérios prévios | Identificar município/período, distinguir ausência/zero e produção/necessidade e justificar encaminhamentos | Estudo futuro; concordância ou amostra de conveniência não demonstram eficácia assistencial |
| Mensuração de tempo economizado | Estimar eventual mudança de tempo e qualidade do trabalho | Tarefas equivalentes com/sem ferramenta, tempos, acertos e experiência dos participantes | Protocolo prévio, ordem controlada e análise conjunta de tempo e qualidade, considerando aprendizagem | Mensuração futura; economia de tempo ainda não observada |
| Inconsistências e encaminhamentos úteis | Avaliar a utilidade dos casos selecionados para conferência | Registro da evidência, revisão independente, resposta, duplicidades, falsos alertas e desfecho documental | Definições prévias, dupla revisão e denominadores explícitos, sem contar o mesmo caso novamente | Mensuração futura; quantidade de alertas não mede qualidade ou efeito clínico |
| Índice assistencial com evidência independente | Investigar uma medida defensável de priorização | Necessidade, filas, espera e capacidade independentes da produção prevista, governança e critérios pactuados | Validade de construto e externa, sensibilidade de pesos/cortes, estabilidade, equidade e revisão especializada | Pesquisa futura; o índice relativo atual não constitui essa medida validada |

### 14.5 Evolução das funcionalidades e da aplicação

O Painel de Confiabilidade Territorial já possui implementação no notebook acadêmico, com as condições de consulta e interação descritas na seção 5.4. Sua inclusão na aplicação é uma proposta futura: requer contrato de dados, identificação dos grupos e períodos, protocolo de avaliação e implementação própria. A validação deverá conferir consistência com os resultados acadêmicos, tratamento visual de ausências e erros e testes integrados entre API e interface. Essa proposta não preenche as reservas da seção 8 nem demonstra disponibilidade atual no React.

#### Implantação e disponibilização em nuvem

O projeto possui uma estratégia documentada de hospedagem na AWS, com Amazon App Runner para disponibilizar a aplicação React e a API FastAPI, mantendo o Oracle FIAP como banco de dados. O planejamento contempla Docker, Amazon ECR, AWS Secrets Manager e a alternativa de hospedar o frontend com S3 e CloudFront.

A publicação e a homologação em ambiente AWS ainda precisam ser comprovadas. A existência dos arquivos de infraestrutura não representa implantação concluída. A execução da estratégia depende da verificação das condições técnicas, de integração e de segurança indicadas nos documentos:

- [Planejamento de implantação AWS](AWS_COLOCAR.md).
- [Pendências de segurança e integração AWS](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md).

## 15. Histórico e integração

Os marcos abaixo são registros do desenvolvimento; não são apresentados como releases ou tags publicadas.

| Marco documentado | Data | Registro |
|---|---|---|
| 0.1.0 | 09/11/2026 | Repositório inicial |
| 0.2.0 | 10/11/2026 | Integração inicial IBGE/DATASUS/CNES e Oracle |
| 0.2.1 | 10/11/2026 | Ajustes de documentação, recortes e janelas temporais |
| 0.2.2 | 10/11/2026 | Treino a partir do Oracle e comparação com média móvel, configuração 3+3 |
| 0.2.3 | 10/11/2026 | Registro de carga estadual de 12 meses e métricas históricas |
| Integração da auditoria | 14/11/2026 | Merge **93b4e22**, confirmado no Git local; dados acadêmicos, notebooks, qualidade, correções e documentação |
| Auditoria de pipeline | 14/11/2026 | 180 testes locais e diagnóstico de contratos, reprodução e documentação, sem operações reais |
| Consolidação documental | 14/11/2026 | Organização dos resultados acadêmicos, aplicações para a gestão e procedimentos de reprodução, com relatório de referência |
| Alinhamento EDA, Oracle e dashboard | 15/11/2026 | Previsões a partir do CSV canônico da EDA (397 municípios, 36 competências), protocolo 3+3, média móvel publicada, 648 previsões (216 municípios × 3 meses) em Oracle `REABMAP_PREDICAO` e homologação local na seção 8.2 |

O [registro da integração de 11/11](docs/INTEGRACAO_MAIN_2026-11-11.md) complementa os documentos históricos do índice da seção 12.1. Evidências em `data/auditoria_20261114_lote*/` e `logs/` são locais e não acompanham necessariamente o clone.

## 16. ODS e referências de entrega

### 16.1 Contribuição social e mensuração proposta

| ODS | Contribuição pretendida | Como medir, em estudo futuro |
|---|---|---|
| **ODS 3 — Saúde e bem-estar, meta 3.8** | Apoiar investigação e planejamento com leitura responsável da produção de reabilitação | Tarefas com gestores: tempo e acerto ao localizar município/período, interpretar ausências e justificar encaminhamentos; comparar com procedimento habitual |
| **ODS 10 — Redução das desigualdades** | Tornar visíveis diferenças territoriais e limites dos registros | Cobertura das análises por território, proporção de casos investigados e compreensão dos limites; não equiparar baixa produção a pior acesso |

O protocolo deverá definir participantes, amostra, tarefas equivalentes, denominadores e critérios antes da medição. Impacto em acesso ou tempo de espera exigiria dados externos e acompanhamento; **não foi medido neste projeto**.

### 16.2 Referências e trabalho coletivo

Os critérios de interpretação e o contrato de dados estão no [contrato de dados e interpretação](docs/CONTRATO_DADOS_E_INTERPRETACAO.md) e no [guia do gestor](docs/GUIA_INTERPRETACAO_GESTOR.md). A documentação funcional e as evidências da dashboard constam da seção 8; a homologação local está na seção 8.2, e a publicação permanece pendente, conforme a seção 8.3.

**Estado da entrega no fechamento documental AT-07 (16/11/2026):**

| Dimensão | Estado e evidência disponível |
|---|---|
| Implementação técnica | Cadastro, carga canônica, treinamento, previsões, índice, API e React implementados; roteiro na seção 9. Não estão pendentes de implementação nesta entrega |
| Validação local | Homologação histórica de 19/19 verificações na seção 8.2 e validação automatizada AT-07 de 535 testes/715 subtestes comunicada pela responsável, com os limites de proveniência da seção 12 |
| Reprodução independente AT-07 | Cargas, treinamento, validação Oracle e dashboard executados, conforme informação da responsável; resultados e procedimento na seção 9.2 |
| Integração Git da AT-07 | Branch `feat/at07-carga-municipal` com alterações preparadas para revisão; commit e integração deste lote ainda pendentes. Os PRs históricos citados abaixo pertencem a integrações anteriores |
| AWS | Infraestrutura e roteiro existentes; publicação e homologação em nuvem não comprovadas. É uma opção de implantação, não requisito universal inferido do enunciado |
| Relatório acadêmico final em PDF | Sem artefato/link final validado nas evidências consultadas. O acompanhamento registra PDF único com capa, seções, código legível e links; validação técnica não comprova sua conclusão |
| Vídeo de apresentação | Link de abertura ainda reservado; produção/publicação e acesso não comprovados. O acompanhamento transcreve o limite de cinco minutos |
| Controles formais | Cinco integrantes com nomes/RMs constam da abertura. Correspondência com a capa do PDF, acesso privado da tutoria, confronto com o template, links finais e prazo na plataforma ainda precisam de conferência registrada |

Os requisitos formais acima são os transcritos no [acompanhamento](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) e na [auditoria, seção 8](docs/AUDITORIA_PIPELINE_GS_2026_2.md#8-conformidade-com-o-enunciado-fornecido). Não foi identificada uma cópia oficial local do enunciado; esses registros não substituem sua conferência na plataforma. O acompanhamento conserva pendências históricas, como nomes/RMs e homologação da dashboard, superadas pelas evidências posteriores deste README; não devem ser reabertas automaticamente. **A entrega acadêmica não está declarada concluída.**

O [contrato técnico interno](config/contrato.md) também é histórico: as cláusulas sobre ausência de CSV, LSTM opcional/MAE-MAPE e recortes 37/399 não descrevem a rota AT-07. A reprodução atual está na seção 9.2: CSV canônico versionado, treino com TensorFlow, MAE/RMSE e API com série de 397 municípios e cadastro de 399. O arquivo histórico foi preservado.

A integração histórica está referenciada no [PR #1](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/1), com merge local 93b4e22 confirmado. Relatórios e acompanhamento da entrega estão reunidos no índice da seção 12.1.

A documentação adota as orientações do enunciado CitizenTech da Global Solution 2026.2 e referencia o [template FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI).

**Segurança e privacidade:** utilizar agregados autorizados e proteger credenciais; não versionar `.env` efetivo, identificadores individuais ou exportações internas sem necessidade e autorização. Dados agregados e testes locais não equivalem a auditoria completa de segurança.

**Créditos:** template FIAP (CC-BY), de autoria do coordenador do curso identificado na abertura. Fontes públicas: IBGE, DATASUS SIA/SUS e CNES.

## 17. Licença

Este material é disponibilizado sob a licença [Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/), em coerência com os créditos do template FIAP indicados acima.
