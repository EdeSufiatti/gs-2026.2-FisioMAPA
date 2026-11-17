# FisioMAPA — PR

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="Logotipo da FIAP" width="300"></a>
</p>

**Dados territoriais e avaliação de previsões para apoiar a gestão pública da fisioterapia no SUS do Paraná**

**FIAP · Global Solution 2026.2 — CitizenTech · Tecnólogo em Inteligência Artificial · Turma 1TIAOA · Fase 7**

**Grupo:** FisioMAPA · **Participação declarada na competição:** Sim — **QUERO CONCORRER**.
A intenção já constava do README; inscrição e presença da expressão no vídeo ainda precisam de comprovação.

| Integrante | Registro acadêmico |
|---|---|
| Edemir Sufiatti | RM571375 |
| Carlos Magnus Costa Amaral | RM573978 |
| Georgia Mendes Rocha | RM573281 |
| Kaique Savi | RM562072 |
| Marina Leme Soares | RM570461 |

**Tutora:** Nicolly Cândida Rodrigues de Souza · **Coordenador:** André Godoi Chiovato.
**Repositório de referência:** [EdeSufiatti/gs-2026.2-FisioMAPA](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA).
**Vídeo e relatório PDF:** artefatos finais ou links acessíveis ainda não comprovados.

Navegação: [Projeto](#projeto-e-justificativa) · [Dados](#dados-e-limites-de-interpretação) · [Protótipo](#arquitetura-e-funcionalidades) · [Dashboard](#dashboard-e-evidências-da-interface) · [IA e resultados](#ia-e-resultados) · [ODS](#ods-3-e-ods-10) · [Execução](#execução-essencial) · [Testes](#testes-e-evidências) · [Entrega](#histórico-e-situação-da-entrega) · [Documentação](#documentação-complementar).

<a id="1-apresentação-problema-e-beneficiários"></a>
<a id="2-objetivos-e-contribuição-para-citizentech"></a>
## Projeto e justificativa

A gestão da fisioterapia no Sistema Único de Saúde (SUS) precisa acompanhar a produção dos serviços no tempo e reconhecer diferenças entre territórios. Totais estaduais isolados não mostram quais municípios concentram registros, quais períodos permitem comparação ou onde uma mudança precisa de conferência.

O FisioMAPA é uma prova de conceito que organiza registros públicos de produção ambulatorial, análise exploratória e avaliação preditiva para gestores municipais e regionais e equipes de informação em saúde. Permite consultar município, período, volume e disponibilidade dos dados, formular perguntas para as equipes locais e acompanhar sua evolução. Cidadãos e comunidades são beneficiários potenciais de um planejamento mais informado; esse efeito ainda não foi medido.

**Pergunta orientadora:** como a análise territorial e temporal da produção registrada, associada à comparação de métodos de Inteligência Artificial (IA), pode gerar evidências para o monitoramento e o planejamento da fisioterapia no SUS do Paraná?

A fundamentação institucional registrada inclui a [Lei nº 8.080/1990](https://www.planalto.gov.br/ccivil_03/leis/l8080.htm), pela integralidade, regionalização e utilização de informações epidemiológicas para orientar prioridades, e a [Política Nacional de Promoção da Saúde (PNPS)](https://bvsms.saude.gov.br/bvs/publicacoes/politica_nacional_promocao_saude.pdf), pela equidade e territorialidade. O projeto aplica esse referencial à organização de informações para planejamento; seu impacto assistencial ainda não foi medido.

<a id="6-fontes-qualidade-e-interpretação-dos-dados"></a>
<a id="61-fontes-e-escopos"></a>
<a id="62-integridade-e-preservação-dos-bytes"></a>
<a id="63-diferenças-entre-csv-e-oracle"></a>
<a id="13-limitações-metodológicas"></a>
## Dados e limites de interpretação

A fonte acadêmica é o [CSV canônico do Sistema de Informações Ambulatoriais (SIA/SUS), disponibilizado pelo DATASUS](data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv): **14.292 registros, 397 municípios e 36 competências mensais, de setembro/2023 a agosto/2026**. A unidade é município de residência × mês de processamento × quantidade aprovada de procedimentos de fisioterapia do subgrupo 0302 da tabela de procedimentos do SUS (SIGTAP), conforme a proveniência declarada no [manifesto](data/qualidade_datasus/manifesto_qualidade.json).

| Recorte | Quantidade e significado |
|---|---|
| Cadastro territorial do Paraná | 399 municípios; Flórida e Rio Bom não aparecem no CSV SIA |
| Valores na fonte SIA | 10.658 positivos, 3.634 ausentes e nenhum zero numérico observado |
| Análise principal | 35 meses, até julho/2026; agosto é examinado separadamente |
| Previsão operacional registrada | 216 municípios, 648 previsões para agosto–outubro/2026; 181 dos 397 ficam sem previsão |

**Limites essenciais:** produção registrada não equivale à demanda assistencial; procedimentos não são pacientes únicos; dados agregados não revelam necessidades clínicas individuais. Ausência não é zero observado. O índice territorial é experimental, e previsões não constituem recomendações clínicas.

Presença de linhas municipais não comprova completude oficial de uma competência. A completude de agosto/2026 não foi demonstrada; sua exclusão da análise principal é cautelar. O código não certifica incorporação automática de todas as revisões posteriores do DATASUS. População, envelhecimento e cadastro de profissionais exigem compatibilidade temporal e territorial antes de sustentar taxas assistenciais.

Fontes adicionais: IBGE para cadastro, população, envelhecimento e coordenadas; Cadastro Nacional de Estabelecimentos de Saúde (CNES) para contagens cadastrais de profissionais. Mesorregiões históricas do IBGE são distintas das regiões de saúde do SUS. [Metodologia e resultados detalhados](docs/RESULTADOS_E_METODOLOGIA.md) e [contrato de interpretação](docs/CONTRATO_DADOS_E_INTERPRETACAO.md).

<a id="3-componentes-implementados"></a>
<a id="7-arquitetura-e-pipeline"></a>
<a id="71-duas-trilhas-complementares"></a>
<a id="72-orquestração-e-produtos"></a>
<a id="73-índice-comparativo-experimental"></a>
<a id="11-estrutura-do-repositório"></a>
## Arquitetura e funcionalidades

A trilha acadêmica reúne Python, pandas/NumPy, Matplotlib, scikit-learn, TensorFlow/Keras, Plotly e ipywidgets. A trilha operacional usa **Oracle → FastAPI → React/TypeScript com Vite**. A carga canônica identifica o CSV por hash e preserva ausências no Oracle; a API consulta o banco, sem importar o CSV a cada requisição.

O protótipo implementa:

- Filtros por município e mesorregião histórica, busca e comparação territorial.
- Série mensal com distinção visual entre lacunas e valores observados.
- Previsões e índice relativo, com indicação dos municípios sem esses produtos.
- Detalhamento municipal e gráficos de histórico, previsão e comparação.
- Erros HTTP estruturados e aviso de atualização malsucedida, preservando dados e filtros já carregados.
- Controle de concorrência para evitar que uma resposta antiga substitua a atualização mais recente.

A análise exploratória (EDA) e a avaliação de suficiência por pergunta permanecem nos notebooks; a tabela de 397 encaminhamentos e o painel acadêmico de confiabilidade não foram integrados automaticamente ao React. O índice combina produção prevista, cadastro profissional e proporção de idosos, é relativo à rodada e não mede necessidade clínica ou prioridade de contratação.

[Arquitetura, uso e reprodução](docs/EXECUCAO_E_REPRODUCAO.md) · [Capturas históricas da interface](assets/evidencias_dashboard/resultados.json) · [Guia de interpretação para gestores](docs/GUIA_INTERPRETACAO_GESTOR.md).

<a id="8-dashboard-e-evidências-da-interface"></a>
## Dashboard e evidências da interface

**Interface:** SPA React + Vite + Leaflet em `web/`, consumindo FastAPI em `src/api/`.

**Propósito da interface:** priorizar municípios para **investigação territorial** da produção ambulatorial de fisioterapia no SUS do Paraná. A pergunta que o painel responde é “**onde olhar primeiro?**” — não “falta atendimento aqui”. O índice e as faixas **não certificam falta de atendimento**, necessidade clínica nem carência assistencial validada.

Os rótulos históricos “incompleto” e `competencia_incompleta` representam a exclusão cautelar de agosto/2026 pelo protocolo e pela interface. Não certificam a completude oficial da publicação DATASUS.

O Painel de Confiabilidade Territorial pertence ao notebook acadêmico, conforme os [resultados e limites dos painéis acadêmicos](docs/RESULTADOS_E_METODOLOGIA.md). As evidências desta seção documentam o que foi **verificado localmente em 15/11/2026**: a interface rodou contra o Oracle FIAP real depois da carga alinhada à EDA. Os números e as capturas descrevem o acervo daquela execução; filtros e novas cargas podem alterar os totais.

<a id="81-utilidade-leitura-e-contrato-visual"></a>
### Utilidade, leitura e contrato visual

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
4. **Cadastro profissional e população no detalhe** (CNES, IBGE) — contexto cadastral e dos denominadores; não comprova oferta efetiva ou necessidade.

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
| Ranking | Lista os municípios do filtro com índice, faixa relativa ou indicação "s/i" quando não há índice; a paginação permite percorrer o conjunto. Na homologação de 15/11, a primeira página tinha 60 linhas de um total de 397. Serve para selecionar casos de investigação, sem classificar necessidade clínica. | Mesmos municípios e filtros do mapa; os valores seguem `municipios[].indice_vazio` e `municipios[].prioridade`. |
| Série temporal | Barras mensais de procedimentos aprovados (36 competências). Uma **lacuna** aparece como barra hachurada "s/v", nunca como zero. Um mês com soma parcial (algum município sem valor) aparece mais claro. **Ago/2026** usa estilo "incompleta". A previsão ago–out/2026 aparece em barras separadas. | `sia[].atendimentos = null` com `status_dado`, e `meta.disponibilidade_mes` |
| Observado × previsto | Compara mai–jul/2026 observado com ago–out/2026 previsto **no mesmo conjunto de municípios**, os que têm previsão. | `predicoes[]` (`previsto`, `previsto_baseline` = Ridge, `previsto_lstm`, `modelo_principal`) |
| Detalhe municipal | Índice (experimental), ou a explicação de por que não há índice; observado mai–jul (ou "incompleto"); previsto; quantas das 36 competências têm valor; contagem cadastral CNES, população IBGE e % de idosos (Censo 2022). Inclui o aviso de que procedimentos não equivalem a pacientes nem a demanda. | `demanda_obs_3m` só quando os 3 meses têm valor; `competencias_com_valor` e `competencias_sem_valor` |
| Faixa de modelos | Dois blocos separados. **Teste acadêmico (notebook 02)**: 197 municípios, 591 observações, MAE/RMSE de média móvel, LSTM e Ridge, com selo "publicado" no modelo em uso. **Previsão operacional**: modelo, meses, 216 com e 181 sem previsão, data do treino e commit. | `metricas.academico` e `metricas.operacional` |
| Estados de erro | Falha inicial da API ou bloqueio de qualidade apresenta mensagem segura e "Tentar de novo". Se uma atualização falha após uma leitura válida, os dados anteriores e os filtros continuam visíveis, acompanhados de um aviso; nova tentativa bem-sucedida remove o aviso. Busca sem resultado mostra "Limpar filtros". | Inconsistência ou fonte indisponível gera HTTP 503; falha interna inesperada gera HTTP 500. Respostas antigas de atualizações concorrentes não substituem o resultado mais recente nem reabrem um erro já superado. |

Um município aparece **sem índice** quando não atende à elegibilidade operacional: entrada de três meses completa e pelo menos oito janelas históricas completas, conforme a [metodologia](docs/RESULTADOS_E_METODOLOGIA.md) e [protocolo_eda.py](src/modelo/protocolo_eda.py). Uma lacuna na entrada ou histórico insuficiente impede a previsão; isso indica limitação dos registros para o protocolo, não prova de falta de atendimento. Pato Branco (código IBGE 4118501) não tem valor em julho/2026 no CSV acadêmico: fica sem previsão e sem índice. Não foi localizada evidência versionada da conferência anteriormente relatada no TabNet/FTP, nem da causa dessa ausência; não se pode atribuí-la a falta de envio de produção pelo município.

<a id="82-evidências-da-dashboard"></a>
### Homologação histórica de 15/11/2026

**Ambiente:**

- Sistema: Windows 10 Pro 10.0.19045.
- Ferramentas: Python 3.12.10, Node v24.13.1, npm 11.8.0, TensorFlow 2.21.0, scikit-learn 1.9.1, pandas 3.1.1, FastAPI 0.163.1, python-oracledb 26.1.0.
- Serviços: API FastAPI em `127.0.0.1:8000`, ligada ao Oracle FIAP; Vite dev em `127.0.0.1:5173`.
- Navegador dos testes: Chromium 159.0.8154.6 (Playwright, *headless*), janela 1600×1280. A figura 8.7 é o recorte do painel do mapa.
- Código: branch `feature/alinhamento-eda-oracle-dashboard`, commit `17da34f` **com alterações locais ainda não commitadas** (revisão visual da dashboard, detalhe municipal e reorganização das evidências em `assets/`).
- Data: 15/11/2026, 20:36 (America/Sao_Paulo, UTC-3).

**Testes integrados históricos (API + UI):** [scripts/evidencias/capturar_dashboard.py](scripts/evidencias/capturar_dashboard.py). Resultado: **19 de 19 aprovados**. O resultado completo está em [resultados.json](assets/evidencias_dashboard/resultados.json). A API consultava Oracle real; o cenário UI-10 simulou uma resposta HTTP 503 para conferir a reação da interface.

| Id | Verificação | Resultado observado |
|---|---|---|
| API-01 | Série do contrato EDA | 14.292 linhas, 397 municípios na série, 399 no cadastro, fora: Flórida e Rio Bom |
| API-02 | Ausência = `null` declarado | 3.634 `null` com status; 0 zeros |
| API-03 | Soma igual à EDA | 7.335.994 |
| API-04 | Agosto/2026 isolado pelo protocolo | `competencia_incompleta = 2026-08`; 299 municípios com valor e 98 sem; 3 meses = mai–jul/2026 |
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

**Sete capturas originais** (integração com Oracle real, mesma execução histórica de 15/11/2026, às 20:36). Cada descrição e sua interpretação antecedem a imagem correspondente. Pastas de apoio: `assets/evidencias_dashboard/` e `assets/evidencias_alinhamento_eda/`.

**Figura 8.1 — Visão geral, sem filtro.** Faixa de leitura (série da EDA, 397 de 399, Flórida e Rio Bom, 3.634 lacunas, ago/2026 marcado cautelarmente como incompleto), KPIs (397 municípios, 7.248.172 procedimentos aprovados, soma municipal de 9.172 identificadores profissionais cadastrados, mediana/média do índice 55,5/55,9), mapa do Paraná, ranking a partir de São Jorge do Patrocínio (100,0) e série com a previsão ago–out/2026. A faixa de modelos marca a média móvel como publicada.

**Interpretação:** A visão geral demonstra a integração entre os componentes. A faixa conta 3.634 lacunas nos 36 meses; o KPI exclui agosto e indica 3.536 lacunas em 13.895 células dos 35 meses. Os denominadores são distintos, e a soma cadastral CNES não é um total estadual de pessoas únicas.

<p align="center">
  <img src="assets/evidencias_dashboard/01_visao_geral.png" alt="Figura 8.1 — Visão geral da dashboard, sem filtro" width="920" />
</p>

**Figura 8.2 — Mesorregião Centro Ocidental Paranaense.** O KPI de municípios passa a 25, o mapa concentra os marcadores nessa mesorregião, o ranking lista só esses municípios e o título da série passa a ser Centro Ocidental Paranaense.

**Interpretação:** O mesmo recorte territorial é aplicado aos componentes, permitindo comparar valores dentro de um conjunto coerente. A mesorregião é uma classificação histórica do IBGE, distinta das regiões de saúde do SUS.

<p align="center">
  <img src="assets/evidencias_dashboard/02_filtro_mesorregiao.png" alt="Figura 8.2 — Filtro da mesorregião Centro Ocidental Paranaense, 25 municípios" width="920" />
</p>

**Figura 8.3 — Só municípios sem índice.** 181 municípios, marcadores cinza, ranking com “s/i” e bloco observado × previsto vazio (nenhum município com previsão).

**Interpretação:** A falta de previsão e índice explicita a elegibilidade limitada pelos registros disponíveis; os marcadores cinza não demonstram maior ou menor necessidade clínica.

<p align="center">
  <img src="assets/evidencias_dashboard/03_filtro_sem_indice.png" alt="Figura 8.3 — Filtro só sem índice, 181 municípios e marcadores cinza" width="920" />
</p>

**Figura 8.4 — Altamira do Paraná, lacunas.** A série mostra as barras hachuradas “s/v” (lacuna, não zero) e agosto/2026 isolado pelo protocolo, sem barras de previsão. O detalhe à direita diz sem índice: 14 de 36 competências com valor e 22 lacunas.

**Interpretação:** As hachuras preservam a ausência informacional. Não permitem concluir que houve zero produção ou ausência de cuidado naquele período.

<p align="center">
  <img src="assets/evidencias_dashboard/04_municipio_com_lacunas.png" alt="Figura 8.4 — Altamira do Paraná com barras s/v e detalhe sem índice" width="920" />
</p>

**Figura 8.5 — Cianorte, série e previsão.** Agosto/2026 aparece em destaque com o rótulo cautelar de competência incompleta e ago–out/2026 em três barras tracejadas. O comparador marca Δ 0. O detalhe mostra índice 96,1 (alta) e 32.109 procedimentos observados e previstos.

**Interpretação:** O delta zero decorre da média móvel de três meses aplicada ao mesmo conjunto observado e repetida nos três horizontes. Não significa erro preditivo zero nem garantia de estabilidade futura.

<p align="center">
  <img src="assets/evidencias_dashboard/05_municipio_serie_previsao.png" alt="Figura 8.5 — Cianorte com agosto isolado pelo protocolo, previsão ago–out/2026 e delta zero" width="920" />
</p>

**Figura 8.6 — Busca sem resultado.** O campo de município contém “zzzz-inexistente”. O aviso diz que nenhum município tem esse nome e oferece “Limpar filtros”. Os KPIs ficam em traço, o mapa não tem marcador (“Nenhum município no filtro atual”) e o ranking fica vazio.

**Interpretação:** O estado vazio decorre da busca aplicada, sem indicar indisponibilidade da API ou ausência de dados em toda a base.

<p align="center">
  <img src="assets/evidencias_dashboard/06_busca_sem_resultado.png" alt="Figura 8.6 — Busca zzzz-inexistente, aviso e Limpar filtros" width="920" />
</p>

**Figura 8.7 — Clique no marcador de Cianorte.** O cartão aberto sobre o mapa mostra o índice territorial experimental 96,1 (alta), os procedimentos observados e previstos (32.109 no total; 10.703 em ago, set e out/2026), 82 fisioterapeutas CNES e 83.579 habitantes.

**Interpretação:** A faixa alta é relativa à rodada e orienta investigação. O contexto cadastral e populacional do cartão não transforma o índice em diagnóstico assistencial.

<p align="center">
  <img src="assets/evidencias_dashboard/07_mapa_clique.png" alt="Figura 8.7 — Cartão de Cianorte aberto no clique do marcador" width="920" />
</p>

**Testes automatizados históricos:** a [saída de pytest](assets/evidencias_dashboard/pytest.txt), identificada como `17da34f` com alterações locais e datada de 15/11/2026, 19:36:44 (America/Sao_Paulo), registra **448 aprovados, 6 ignorados e 717 subtestes aprovados**, sem falhas, em 73,07 s. O log termina em 100%, mas não registra comando, seleção de suítes, quantidade coletada ou versão Python; isoladamente, não comprova descoberta completa. A sessão integrada das 20:36 acima identifica seu próprio ambiente. O [build preservado](assets/evidencias_dashboard/build_web.txt) é das 19:37:59, sem erros. Esses registros precedem a captura integrada; o [guia de testes](docs/TESTES_E_EVIDENCIAS.md) distingue suas contagens e limitações.

**Alcance:** homologação **local** (Vite + Oracle FIAP). Não cobre móveis, acessibilidade formal, carga ou imagem de produção.

A validação posterior de **17/11/2026** registrou 577 testes Python e 715 subtestes aprovados, contabilizados separadamente, com fontes externas substituídas, além de [nove cenários Edge/CDP com respostas API simuladas](docs/TESTES_E_EVIDENCIAS.md#frontend-no-edgecdp). Ela não repete nem substitui os 19 testes desta homologação histórica com Oracle real; os resultados não são somados.

<a id="83-publicação-e-demonstração"></a>
### Demonstração local e condições de publicação

A demonstração documentada é a [execução local](#execução-essencial), com API e produtos Oracle preparados na conta do avaliador, conforme o [roteiro completo](docs/EXECUCAO_E_REPRODUCAO.md#32-reprodução-independente-no-oracle-fiap-at-07). O endpoint `/api/health` confirma o serviço, não a conexão com o banco; o frontend depende da API/Oracle, sem fallback automático para snapshot. As evidências de 15/11 acima comprovam uma homologação local, sem atestar disponibilidade atual de uma instância pública.

A hospedagem pública na AWS permanece futura, sem publicação ou homologação comprovadas. No desenho existente, a API FastAPI e o SPA React usam o mesmo container e o Oracle FIAP permanece o banco externo à hospedagem da aplicação:

| Peça já no repositório | Papel na implementação futura |
|---|---|
| [infra/Dockerfile](infra/Dockerfile) | Imagem única. O estágio Node.js 22 gera o SPA; o estágio Python 3.12 instala [requirements-api.txt](requirements-api.txt), copia `src/` e `models/metricas.json` e serve a API com uvicorn na porta 8000. O build do front usa a mesma origem (`/api`), sem `VITE_API_URL`. |
| [.dockerignore](.dockerignore) | Deixa de fora da imagem `.env`, `.aws`, `.venv`, `notebooks/` e `web/node_modules`. |
| [infra/cloudformation-apprunner.yml](infra/cloudformation-apprunner.yml) | Template do repositório ECR `fisiomapa` e do App Runner, com o segredo Oracle e o domínio `fisiomapa.gofisio.com.br`. |
| [infra/cloudformation.yml](infra/cloudformation.yml) | Template opcional do bucket S3 privado para um front separado da API. |
| [infra/DNS_fisiomapa.gofisio.com.br.md](infra/DNS_fisiomapa.gofisio.com.br.md) | Registros DNS do subdomínio depois que o App Runner existir. O health previsto é `https://fisiomapa.gofisio.com.br/api/health`. |
| [scripts/deploy_fisiomapa_aws.ps1](scripts/deploy_fisiomapa_aws.ps1) | Script que encadeia CloudFormation, build da imagem e publicação no ECR. Exige Docker, AWS CLI autenticado e o ARN do segredo Oracle. |
| [docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) | Condições de segurança, de segredo, de imagem e de conectividade com o Oracle a revisar antes de executar esse script. |


A imagem documentada pode ser construída e iniciada pelos comandos já registrados em `infra/Dockerfile`:

~~~shell
docker build -f infra/Dockerfile -t fisiomapa-api .
docker run -p 8000:8000 --env-file src/api/.env fisiomapa-api
~~~

Esses comandos são instruções futuras, exigem Docker, acesso às imagens/dependências e credenciais próprias, e não foram executados nesta revisão. Os templates e o script não comprovam deploy funcional, orçamento executado ou conectividade AWS–Oracle. O roteiro anterior foi excluído do Git no commit `2013bf6`; use os arquivos existentes e o registro histórico de pendências antes de qualquer implantação autorizada.

<a id="4-resultados-e-aplicações-para-a-gestão-pública"></a>
<a id="41-síntese-temporal-e-municipal"></a>
<a id="42-comparação-regional-dez-mesorregiões-históricas-do-ibge"></a>
<a id="43-da-evidência-ao-encaminhamento"></a>
<a id="5-machine-learning-e-painel-de-confiabilidade-territorial"></a>
<a id="51-protocolo-acadêmico-e-seleção-municipal"></a>
<a id="52-resultados-acadêmicos-preservados"></a>
<a id="53-backtesting-erros-e-estabilidade"></a>
<a id="54-painéis-acadêmicos-de-confiabilidade"></a>
<a id="55-métricas-acadêmicas-e-previsão-operacional-dois-usos-do-mesmo-protocolo"></a>
## IA e resultados

Foram avaliadas uma rede neural recorrente **LSTM** (Long Short-Term Memory), regressão **Ridge** e **média móvel**. A comparação acadêmica usa três meses de entrada para prever os três seguintes e separação temporal entre ajuste, validação e teste. Ridge e LSTM usam transformação `log1p` e normalização das entradas ajustada no conjunto de ajuste.

O teste principal reúne **197 municípios e 591 observações, de maio a julho/2026**. As métricas são erro absoluto médio (MAE) e raiz do erro quadrático médio (RMSE), em procedimentos aprovados; valores menores indicam menor erro nesse recorte.

| Método | MAE | RMSE |
|---|---:|---:|
| Média móvel | **212,60** | **603,81** |
| LSTM | 249,14 | 1.315,10 |
| Ridge | 328,64 | 1.649,72 |

A **média móvel venceu pelo menor MAE e foi selecionada como previsão operacional**; é uma referência estatística simples, sem rede neural. A LSTM foi implementada e avaliada, mas não venceu. Ridge permanece como previsão auxiliar no fluxo registrado. A contribuição acadêmica é comparar complexidade e erro nas mesmas observações, explicitar limites e manter uma referência simples.

O experimento retrospectivo e a publicação operacional são etapas distintas: a rodada operacional usa maio–julho/2026 para projetar agosto–outubro/2026 em **216 municípios elegíveis**, enquanto o teste acadêmico mede os alvos históricos de maio–julho em 197. Não há fallback automático operacional para Ridge quando TensorFlow está ausente.

Entre os resultados descritivos, a comparação de fevereiro–julho/2025 com os mesmos meses de 2026 em **172 municípios completos** registra **−2,81%** (1.204.439 → 1.170.586 procedimentos). Na coorte de **130 municípios com os 35 meses observados**, os dez maiores concentram **61,75%** do volume. Períodos, denominadores, regiões, backtesting e limites estão em [Resultados e metodologia](docs/RESULTADOS_E_METODOLOGIA.md).

**Proveniência:** o [JSON de métricas](models/metricas.json) distingue a versão anteriormente registrada no Git, de 15/11/2026, da execução posterior de 16/11/2026 (`commit_codigo=669f84c`), associada à reprodução AT-07 nos registros históricos. Essa versão posterior foi incorporada à consolidação `1a49dd2`, integrada à `main` pelo [PR #6](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/6), com os metadados originais preservados. Somente `gerado_em` e `commit_codigo` diferem; os resultados científicos são iguais, sem que isso comprove identidade de treinamentos, pesos ou scalers. A [comparação documental e suas fontes](docs/RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas) explicam a recomendação e os limites.

<a id="16-ods-e-referências-de-entrega"></a>
<a id="161-contribuição-social-e-mensuração-proposta"></a>
## ODS 3 e ODS 10

| Objetivo de Desenvolvimento Sustentável | O que foi desenvolvido e observado | Aplicação potencial e avaliação necessária |
|---|---|---|
| **ODS 3 — Saúde e Bem-Estar** | Consulta de produção de fisioterapia em 397 municípios, 36 competências, séries e previsões em 216 municípios | Apoiar monitoramento e investigação para planejamento; medir compreensão, acerto e tempo em tarefas com gestores |
| **ODS 10 — Redução das Desigualdades** | Comparações municipais e em dez mesorregiões históricas, com coortes e lacunas explícitas | Investigar diferenças territoriais; acompanhar cobertura da análise e utilidade dos encaminhamentos sem equiparar baixa produção a pior acesso |

Não foram medidos impacto clínico, redução de desigualdades, melhoria assistencial ou redução de espera. Essas hipóteses exigem dados independentes e avaliação com usuários. Os critérios propostos estão no [roteiro metodológico](docs/RESULTADOS_E_METODOLOGIA.md#roteiro-de-evolução) e no [acompanhamento acadêmico](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md).

<a id="9-execução-da-aplicação"></a>
<a id="91-preparação-dos-ambientes-python-e-nodejs"></a>
<a id="92-reprodução-independente-no-oracle-fiap-at-07"></a>
<a id="921-criar-o-schema-manualmente"></a>
<a id="922-configurar-a-conexão-própria"></a>
<a id="923-cadastrar-os-399-municípios-antes-da-série-sia"></a>
<a id="924-carregar-a-série-siasus-canônica"></a>
<a id="925-preservar-artefatos-e-executar-treinamento-previsões-e-índice"></a>
<a id="926-conferir-os-produtos-na-conta-do-avaliador"></a>
<a id="93-subir-a-api-e-o-dashboard"></a>
<a id="10-reprodutibilidade-dos-notebooks"></a>
<a id="101-consulta-preservada-e-níveis-de-reprodução"></a>
<a id="102-ambientes-acadêmicos-separados"></a>
<a id="103-preparação-futura-dos-ambientes-e-kernels"></a>
<a id="104-arquivos-de-entrada-e-validação"></a>
<a id="105-abertura-ordem-de-execução-e-resultados-históricos"></a>
<a id="iniciar-o-painel-fisiomapa"></a>
## Execução essencial

Os comandos abaixo são instruções para uma execução futura pelo avaliador; não foram executados nesta revisão documental. Para servir dados reais, é necessária conta Oracle própria com schema e produtos preparados. Ambientes históricos não acompanham o clone.

Na raiz, com Python 3.12 disponível, crie um ambiente novo para a API e ative-o no PowerShell:

~~~powershell
py -3.12 -m venv venv/at07-api
.\venv\at07-api\Scripts\Activate.ps1
python -m pip install -r requirements-api.txt
python -m src.api.app
~~~

A configuração usa variáveis de conexão próprias (`ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_HOST`, `ORACLE_PORT`, `ORACLE_SERVICE`), conforme os [pré-requisitos Oracle](docs/EXECUCAO_E_REPRODUCAO.md). Não publique credenciais. A API não requer TensorFlow; cadastro, treinamento e notebooks têm ambientes próprios.

Em outro terminal, com Node compatível — referência do container: Node 22; mínimo recomendado 22.12 —, inicie o frontend:

~~~shell
cd web
npm ci
npm run dev
~~~

Aplicação: `http://127.0.0.1:5173`; API: `http://127.0.0.1:8000/api/board`.
O endpoint `/api/health` verifica o serviço e não a conexão com o banco.
O frontend depende da API/Oracle e não possui fallback automático para snapshot.

Cadastro municipal, carga canônica, treinamento, inicialização e notebooks são procedimentos separados. A [reprodução completa](docs/EXECUCAO_E_REPRODUCAO.md) explica dependências, schema manual, efeitos de gravação, preservação de artefatos e consulta dos notebooks. `python -m src.pipeline` executa operações persistentes e treinamento; não é o comando de inicialização da API.

<a id="12-testes-e-evidências"></a>
<a id="121-rastreabilidade-documental-e-evidências-de-auditoria"></a>
## Testes e evidências

A validação técnica local foi concluída em **17/11/2026**, após isolar as duas chamadas IBGE dos testes. Os resultados abaixo pertencem a execuções registradas; não foram repetidos nesta etapa documental.

| Verificação | Resultado comprovado | Escopo |
|---|---|---|
| Python completo | **577 testes aprovados e 715 subtestes aprovados**, separados; zero falhas, erros, skips ou warnings; saída 0; **43,95 s** | Unidade e integração simulada, incluindo contratos FastAPI em memória, sem Oracle/IBGE reais |
| Cliente HTTP Node | **32 testes aprovados**, saída 0 | Cliente TypeScript real com `fetch` simulado; avisos experimentais Node preservados |
| TypeScript e Vite | Verificações e build aprovados | Compilação e geração do frontend |
| Edge/CDP | **Nove cenários aprovados** (1–8 e 8b) | Build real servido localmente com respostas API simuladas, sem Oracle real |

A [evidência Python final](assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) contém ambiente, comando, saída integral, código real e hashes. A [primeira validação consolidada](docs/VALIDACAO_CONSOLIDADA_BC_2026-11-17.txt) foi **inconclusiva** por não executar a suíte completa; permanece histórica e comprova as verificações anteriores de Node, TypeScript, Vite, ASGI e Edge.

O registro de 16/11 com 535 testes e 715 subtestes é histórico. Seleções parciais e subtestes não são somados aos 577 testes atuais. [Comandos, ambientes, isolamento e limites de cobertura](docs/TESTES_E_EVIDENCIAS.md).

<a id="15-histórico-e-integração"></a>
<a id="162-referências-e-trabalho-coletivo"></a>
## Histórico e situação da entrega

**AT-07** identifica a reprodução independente de cadastro, carga e produtos EDA–Oracle–dashboard. Foi integrada: commit **`99089e8`**, [PR #5](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/5), merge **`987a2ae`**. O commit posterior **`2013bf6`** excluiu o roteiro AWS anterior; esse arquivo continua excluído e não é requisito de execução.

O fechamento documental inicial de 17/11/2026 usou a branch `fix/gs-revisao-final`, a partir de `2013bf613e2a974f09a71674746ee3911ba57c22`. As revisões finais dos lotes A/B/C, o isolamento IBGE e a versão de métricas de 16/11 foram consolidados no commit `1a49dd2f8dff5da7bc01382ca6dd24b97bbb2e83`, posteriormente integrado à `main` pelo [PR #6](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/6), merge `1ae4f068614c389fee26646bde500ec5d343546c`.

Implementação e validação técnica não comprovam entrega acadêmica. O [acompanhamento](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) distingue:

- Cinco integrantes identificados, intenção de competir declarada e requisitos acadêmicos transcritos em registros anteriores.
- Relatório PDF final, vídeo acessível de até cinco minutos, acesso da tutoria ao repositório, inscrição e prazo oficial ainda sem comprovação documental.
- Infraestrutura AWS existente, com publicação e homologação em nuvem não comprovadas; implantação é uma opção futura.

Não foi localizada cópia oficial local do enunciado. A conferência atual usa a [transcrição histórica de requisitos](docs/AUDITORIA_PIPELINE_GS_2026_2.md#8-conformidade-com-o-enunciado-fornecido); confirmar na plataforma o original, template e exigências de competição. A frase no README não comprova sua presença no vídeo ou a efetivação da inscrição.

<a id="fundamentação-legal-e-contribuição-para-o-sus"></a>
<a id="sumário"></a>
<a id="14-roteiro-de-evolução-tecnológica"></a>
<a id="141-qualidade-integração-e-rastreabilidade-dos-dados"></a>
<a id="142-avaliação-e-modelos-preditivos"></a>
<a id="143-inteligência-territorial-e-análise-espacial"></a>
<a id="144-indicadores-assistenciais-e-avaliação-de-impacto"></a>
<a id="145-evolução-das-funcionalidades-e-da-aplicação"></a>
<a id="implantação-e-disponibilização-em-nuvem"></a>
## Documentação complementar

| Documento | Conteúdo |
|---|---|
| [Resultados e metodologia](docs/RESULTADOS_E_METODOLOGIA.md) | Coortes, fontes, experimentos, proveniência das métricas, limitações e roteiro científico |
| [Execução e reprodução](docs/EXECUCAO_E_REPRODUCAO.md) | Arquitetura, interface, ambientes, Oracle, API/React, notebooks e organização de arquivos |
| [Testes e evidências](docs/TESTES_E_EVIDENCIAS.md) | Resultados atuais e históricos, comandos e limites da validação |
| [Contrato de dados e interpretação](docs/CONTRATO_DADOS_E_INTERPRETACAO.md) | Significado, fórmulas, unidades e condições de exposição dos indicadores |
| [Guia do gestor](docs/GUIA_INTERPRETACAO_GESTOR.md) | Perguntas, comparações e encaminhamentos para investigação |
| [Acompanhamento acadêmico](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Requisitos, entregáveis externos, confirmações e pendências |
| [Auditoria da pipeline](docs/AUDITORIA_PIPELINE_GS_2026_2.md) | Diagnóstico e marcos históricos, preservados |
| [Auditoria de dados](docs/AUDITORIA_CONSOLIDADA_DADOS.md) | Conciliações e reservas históricas |
| [Pendências AWS registradas](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) | Registro histórico de segurança e integração, sem declaração de deploy |

Os detalhes antes reunidos no README foram distribuídos pelos três primeiros documentos. Relatórios, logs e evidências mantêm seus resultados e datas originais. As âncoras antigas foram mantidas para compatibilidade com referências existentes.

<a id="17-licença"></a>
## Referências e licença

Fontes institucionais e técnicas registradas: [Lei nº 8.080/1990](https://www.planalto.gov.br/ccivil_03/leis/l8080.htm), [PNPS](https://bvsms.saude.gov.br/bvs/publicacoes/politica_nacional_promocao_saude.pdf) e seu [referencial na Portaria de Consolidação nº 2/2017, Anexo I](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2017/prc0002_03_10_2017.html); IBGE, DATASUS SIA/SUS e CNES, com fontes e referências acadêmicas detalhadas nos notebooks e no [guia metodológico](docs/RESULTADOS_E_METODOLOGIA.md).

Créditos ao template [FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI), de autoria do coordenador identificado na abertura. Material disponibilizado sob [Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Use agregados autorizados e proteja credenciais e identificadores individuais. Testes locais e dados agregados não constituem auditoria completa de segurança.
