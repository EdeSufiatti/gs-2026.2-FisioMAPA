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

Navegação: [Projeto](#projeto-e-justificativa) · [Dados](#dados-e-limites-de-interpretação) · [Protótipo](#arquitetura-e-funcionalidades) · [IA e resultados](#ia-e-resultados) · [ODS](#ods-3-e-ods-10) · [Execução](#execução-essencial) · [Testes](#testes-e-evidências) · [Entrega](#histórico-e-situação-da-entrega) · [Documentação](#documentação-complementar).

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
<a id="8-dashboard-e-evidências-da-interface"></a>
<a id="81-utilidade-leitura-e-contrato-visual"></a>
<a id="82-evidências-da-dashboard"></a>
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

**Proveniência:** o [JSON de métricas](models/metricas.json) distingue a versão anteriormente registrada no Git, de 15/11/2026, da execução posterior de 16/11/2026 (`commit_codigo=669f84c`), associada à reprodução AT-07 nos registros históricos. Essa versão posterior é candidata à inclusão no futuro commit final, ainda não realizado. Somente `gerado_em` e `commit_codigo` diferem; os resultados científicos são iguais, sem que isso comprove identidade de treinamentos, pesos ou scalers. A [comparação documental e suas fontes](docs/RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas) explicam a recomendação e os limites.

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

<a id="83-publicação-e-demonstração"></a>
<a id="15-histórico-e-integração"></a>
<a id="162-referências-e-trabalho-coletivo"></a>
## Histórico e situação da entrega

**AT-07** identifica a reprodução independente de cadastro, carga e produtos EDA–Oracle–dashboard. Foi integrada: commit **`99089e8`**, [PR #5](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/5), merge **`987a2ae`**. O commit posterior **`2013bf6`** excluiu o roteiro AWS anterior; esse arquivo continua excluído e não é requisito de execução.

O fechamento documental de 17/11/2026 usou a branch `fix/gs-revisao-final`, HEAD `2013bf613e2a974f09a71674746ee3911ba57c22`. As revisões finais dos lotes A/B/C e o isolamento IBGE foram preparados após a integração da AT-07 para um commit final, ainda não realizado nesse fechamento.

Implementação e validação técnica não comprovam entrega acadêmica. O [acompanhamento](docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) distingue:

- Cinco integrantes identificados, intenção de competir declarada e requisitos acadêmicos transcritos em registros anteriores.
- Relatório PDF final, vídeo acessível de até cinco minutos, acesso da tutoria ao repositório, inscrição e prazo oficial ainda sem comprovação documental.
- Infraestrutura AWS existente, com publicação e homologação em nuvem não comprovadas; implantação é uma opção futura.

Não foi localizada cópia oficial local do enunciado. A conferência atual usa a [transcrição histórica de requisitos](docs/AUDITORIA_PIPELINE_GS_2026_2.md#8-conformidade-com-o-enunciado-fornecido); confirmar na plataforma o original, template e exigências de competição. A frase no README não comprova sua presença no vídeo ou a efetivação da inscrição.

<a id="fundamentação-legal-e-contribuição-para-o-sus"></a>
<a id="sumário"></a>
<a id="para-que-serve-e-o-que-não-afirma"></a>
<a id="hierarquia-visual-do-vazio-operacional"></a>
<a id="vocabulário-único"></a>
<a id="o-que-cada-área-mostra"></a>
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
