# Execução e reprodução — FisioMAPA

Complemento operacional do [README](../README.md), reorganizado em 17/11/2026 a partir das antigas seções 7–11. Preserva detalhes técnicos e atribui cada resultado à sua execução. Esta revisão documental não executou os comandos operacionais aqui apresentados, serviços, testes, instalações, cargas ou treinamento e não acessou credenciais.

**AT-07** identifica a reprodução independente de cadastro e produtos EDA–Oracle–dashboard. Ela já foi integrada pelo commit `99089e8`, PR #5 e merge `987a2ae`; as correções finais B/C e o isolamento IBGE pertencem ao estado local posterior. Os passos abaixo são instruções para uma futura reprodução em conta própria, não prova de que um ambiente histórico acompanha o clone.

- [Arquitetura e pipeline](#1-arquitetura-e-pipeline)
- [Interface e capturas históricas](#2-dashboard-e-evidências-da-interface)
- [Ambientes e execução da aplicação](#3-execução-da-aplicação)
- [Notebooks](#4-reprodutibilidade-dos-notebooks)
- [Estrutura de arquivos](#5-estrutura-do-repositório)
- [Resultados de testes e seus comandos](TESTES_E_EVIDENCIAS.md)

## 1. Arquitetura e pipeline

### 1.1 Duas trilhas complementares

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

A trilha operacional segue fontes públicas → ingestão → Oracle FIAP → tratamento → treinamento → previsões → índice → FastAPI → React. A trilha acadêmica utiliza CSV → qualidade → EDA → experimentação → resultados acadêmicos. **Desde 15/11/2026 as duas trilhas usam a mesma série SIA.** A carga operacional lê o CSV da EDA, com hash verificado, e o treino operacional aplica o protocolo do notebook 02, reproduzindo suas métricas (ver [resultados, metodologia e proveniência](RESULTADOS_E_METODOLOGIA.md)). IBGE e CNES continuam vindo da ingestão operacional.

### 1.2 Orquestração e produtos

A reprodução em conta própria segue o roteiro da [seção 3.2](#32-reprodução-independente-no-oracle-fiap-at-07): **schema manual no SQL Developer → cadastro municipal IBGE/CNES → carga SIA do CSV canônico → treinamento, previsões e índice → API e dashboard**. O cadastro municipal é pré-requisito das cargas seguintes. Os ambientes e os backups estão descritos na seção 3; não é necessário possuir uma `.venv` criada por integrantes do grupo.

O orquestrador [pipeline.py](../src/pipeline.py) continua disponível: aplica a migração idempotente do alinhamento EDA, recarrega SIA e executa o treino com índice. Ele não carrega o cadastro municipal e pode tentar redirecionar para `.venv/Scripts/python.exe` se faltar TensorFlow, apenas quando esse executável existe. Esse comportamento legado não fornece ambiente com o clone nem implementa fallback para Ridge. O roteiro AT-07 usa os módulos diretamente no ambiente escolhido pelo avaliador e a criação manual pelo SQL; criação automática de tabelas pelo Python não integra esse procedimento. A carga SIA e o treino escrevem no Oracle e produzem artefatos: não são verificações de instalação.

| Objeto Oracle | Papel |
|---|---|
| REABMAP_MUNICIPIO | Cadastro e atributos IBGE/CNES |
| REABMAP_SIA_MENSAL | Produção mensal armazenada |
| REABMAP_PREDICAO | Previsões operacionais |
| REABMAP_INDICE | Indicador experimental |
| REABMAP_INGESTAO_LOG | Logs das etapas |

Os recortes distinguem Sudoeste histórico, Paraná, processamento regional e cadastro Brasil; não demonstram série nacional de produção. Microdados DBC/DBF são processados em armazenamento temporário. O banco operacional é Oracle FIAP; a infraestrutura AWS não cria equivalência com um banco RDS.

A persistência das previsões e do índice ocorre em operações separadas, sem um identificador comum de execução. Os arquivos de modelos e métricas também não integram uma transação única. Essas características constituem limitações de rastreabilidade da arquitetura atual, documentadas na [auditoria da pipeline](AUDITORIA_PIPELINE_GS_2026_2.md), que apresenta possibilidades de aprimoramento.

### 1.3 Índice comparativo experimental

O índice combina produção prevista para três meses por 10 mil habitantes, densidade cadastral de fisioterapeutas e proporção de idosos: `z(produção prevista/10 mil) − z(fisioterapeutas/10 mil) + 0,5 × z(idosos)`, com reescala min–max de 0 a 100 no conjunto da rodada. A coluna `indice_vazio` mantém nome legado por compatibilidade.

Esse indicador é relativo ao conjunto analisado e não foi validado como medida assistencial. Pesos, faixas e disponibilidade de denominadores exigem interpretação conforme o [contrato](CONTRATO_DADOS_E_INTERPRETACAO.md); uma medida assistencial validada é proposta de pesquisa do [roteiro de evolução](RESULTADOS_E_METODOLOGIA.md#roteiro-de-evolução).

## 2. Dashboard e evidências da interface

**Interface:** SPA React + Vite + Leaflet em `web/`, consumindo FastAPI em `src/api/`.

**Propósito da interface:** priorizar municípios para **investigação territorial** da produção ambulatorial de fisioterapia no SUS do Paraná. A pergunta que o painel responde é “**onde olhar primeiro?**” — não “falta atendimento aqui”. O índice e as faixas **não certificam falta de atendimento**, necessidade clínica nem carência assistencial validada.

Os rótulos históricos “incompleto” e `competencia_incompleta` representam a exclusão cautelar de agosto/2026 pelo protocolo e pela interface. Não certificam a completude oficial da publicação DATASUS.

O Painel de Confiabilidade Territorial pertence ao notebook acadêmico, conforme os [resultados e limites dos painéis acadêmicos](RESULTADOS_E_METODOLOGIA.md). As seções abaixo documentam o que foi **verificado localmente em 15/11/2026**: a interface rodou contra o Oracle FIAP real depois da carga alinhada à EDA.

### 2.1 Utilidade, leitura e contrato visual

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

Um município aparece **sem índice** quando não atende à elegibilidade operacional: entrada de três meses completa e pelo menos oito janelas históricas completas, conforme a [metodologia](RESULTADOS_E_METODOLOGIA.md) e [protocolo_eda.py](../src/modelo/protocolo_eda.py). Uma lacuna na entrada ou histórico insuficiente impede a previsão; isso indica limitação dos registros para o protocolo, não prova de falta de atendimento. Pato Branco (código IBGE 4118501) não tem valor em julho/2026 no CSV acadêmico: fica sem previsão e sem índice. Não foi localizada evidência versionada da conferência anteriormente relatada no TabNet/FTP, nem da causa dessa ausência; não se pode atribuí-la a falta de envio de produção pelo município.

### 2.2 Evidências da dashboard

**Ambiente:**

- Sistema: Windows 10 Pro 10.0.19045.
- Ferramentas: Python 3.12.10, Node v24.13.1, npm 11.8.0, TensorFlow 2.21.0, scikit-learn 1.9.1, pandas 3.1.1, FastAPI 0.163.1, python-oracledb 26.1.0.
- Serviços: API FastAPI em `127.0.0.1:8000`, ligada ao Oracle FIAP; Vite dev em `127.0.0.1:5173`.
- Navegador dos testes: Chromium 159.0.8154.6 (Playwright, *headless*), janela 1600×1280. A figura 8.7 é o recorte do painel do mapa.
- Código: branch `feature/alinhamento-eda-oracle-dashboard`, commit `17da34f` **com alterações locais ainda não commitadas** (revisão visual da dashboard, detalhe municipal e reorganização das evidências em `assets/`).
- Data: 15/11/2026, 20:36 (America/Sao_Paulo, UTC-3).

**Testes integrados (API + UI):** [scripts/evidencias/capturar_dashboard.py](../scripts/evidencias/capturar_dashboard.py). Resultado: **19 de 19 aprovados**. O resultado completo está em [resultados.json](../assets/evidencias_dashboard/resultados.json).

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

**Capturas** (Oracle real, mesma execução, 20:36). O anúncio fica imediatamente acima da figura que ele descreve. Pastas de apoio: `assets/evidencias_dashboard/` e `assets/evidencias_alinhamento_eda/`.

**Figura 8.1 — Visão geral, sem filtro.** Faixa de leitura (série da EDA, 397 de 399, Flórida e Rio Bom, 3.634 lacunas, ago/2026 incompleto), KPIs (397 municípios, 7.248.172 procedimentos aprovados, 9.172 fisioterapeutas, mediana/média 55,5/55,9), mapa do Paraná, ranking a partir de São Jorge do Patrocínio (100,0) e série com a previsão ago–out/2026. A faixa de modelos marca a média móvel como publicada.

<p align="center">
  <img src="../assets/evidencias_dashboard/01_visao_geral.png" alt="Figura 8.1 — Visão geral da dashboard, sem filtro" width="920" />
</p>

**Figura 8.2 — Mesorregião Centro Ocidental Paranaense.** O KPI de municípios passa a 25, o mapa concentra os marcadores nessa mesorregião, o ranking lista só esses municípios e o título da série passa a ser Centro Ocidental Paranaense.

<p align="center">
  <img src="../assets/evidencias_dashboard/02_filtro_mesorregiao.png" alt="Figura 8.2 — Filtro da mesorregião Centro Ocidental Paranaense, 25 municípios" width="920" />
</p>

**Figura 8.3 — Só municípios sem índice.** 181 municípios, marcadores cinza, ranking com “s/i” e bloco observado × previsto vazio (nenhum município com previsão).

<p align="center">
  <img src="../assets/evidencias_dashboard/03_filtro_sem_indice.png" alt="Figura 8.3 — Filtro só sem índice, 181 municípios e marcadores cinza" width="920" />
</p>

**Figura 8.4 — Altamira do Paraná, lacunas.** A série mostra as barras hachuradas “s/v” (lacuna, não zero) e agosto/2026 incompleto, sem barras de previsão. O detalhe à direita diz sem índice: 14 de 36 competências com valor e 22 lacunas.

<p align="center">
  <img src="../assets/evidencias_dashboard/04_municipio_com_lacunas.png" alt="Figura 8.4 — Altamira do Paraná com barras s/v e detalhe sem índice" width="920" />
</p>

**Figura 8.5 — Cianorte, série e previsão.** Agosto/2026 aparece em destaque (competência incompleta) e ago–out/2026 em três barras tracejadas. O comparador marca Δ 0. O detalhe mostra índice 96,1 (alta) e 32.109 procedimentos observados e previstos.

<p align="center">
  <img src="../assets/evidencias_dashboard/05_municipio_serie_previsao.png" alt="Figura 8.5 — Cianorte com agosto incompleto, previsão ago–out/2026 e delta zero" width="920" />
</p>

**Figura 8.6 — Busca sem resultado.** O campo de município contém “zzzz-inexistente”. O aviso diz que nenhum município tem esse nome e oferece “Limpar filtros”. Os KPIs ficam em traço, o mapa não tem marcador (“Nenhum município no filtro atual”) e o ranking fica vazio.

<p align="center">
  <img src="../assets/evidencias_dashboard/06_busca_sem_resultado.png" alt="Figura 8.6 — Busca zzzz-inexistente, aviso e Limpar filtros" width="920" />
</p>

**Figura 8.7 — Clique no marcador de Cianorte.** O cartão aberto sobre o mapa mostra o índice territorial experimental 96,1 (alta), os procedimentos observados e previstos (32.109 no total; 10.703 em ago, set e out/2026), 82 fisioterapeutas CNES e 83.579 habitantes.

<p align="center">
  <img src="../assets/evidencias_dashboard/07_mapa_clique.png" alt="Figura 8.7 — Cartão de Cianorte aberto no clique do marcador" width="920" />
</p>

**Testes automatizados históricos:** a [saída de pytest](../assets/evidencias_dashboard/pytest.txt), identificada como `17da34f` com alterações locais e datada de 15/11/2026, 19:36:44 (America/Sao_Paulo), registra **448 aprovados, 6 ignorados e 717 subtestes aprovados**, sem falhas, em 73,07 s. O log termina em 100%, mas não registra comando, seleção de suítes, quantidade coletada ou versão Python; isoladamente, não comprova descoberta completa. A sessão integrada das 20:36 acima identifica seu próprio ambiente. O [build preservado](../assets/evidencias_dashboard/build_web.txt) é das 19:37:59, sem erros. Esses registros precedem a captura integrada; o [guia de testes](TESTES_E_EVIDENCIAS.md) distingue suas contagens e limitações.

**Alcance:** homologação **local** (Vite + Oracle FIAP). Não cobre móveis, acessibilidade formal, carga ou imagem de produção.

A validação posterior de 17/11/2026 acrescenta [nove cenários Edge/CDP com respostas simuladas](TESTES_E_EVIDENCIAS.md#frontend-no-edgecdp); ela não repete nem substitui esta homologação histórica com Oracle.

### 2.3 Publicação e demonstração

A demonstração desta entrega é a execução local da seção 3.3, com as evidências da seção 2.2. A hospedagem pública na AWS é implementação futura. O desenho já está no repositório: a API FastAPI e o SPA React sobem no mesmo container, o Oracle FIAP continua o único banco, e a recarga da série, o treino e o índice seguem a seção 3.2.

| Peça já no repositório | Papel na implementação futura |
|---|---|
| [infra/Dockerfile](../infra/Dockerfile) | Imagem única. O estágio Node.js 22 gera o SPA; o estágio Python 3.12 instala [requirements-api.txt](../requirements-api.txt), copia `src/` e `models/metricas.json` e serve a API com uvicorn na porta 8000. O build do front usa a mesma origem (`/api`), sem `VITE_API_URL`. |
| [.dockerignore](../.dockerignore) | Deixa de fora da imagem `.env`, `.aws`, `.venv`, `notebooks/` e `web/node_modules`. |
| [infra/cloudformation-apprunner.yml](../infra/cloudformation-apprunner.yml) | Template do repositório ECR `fisiomapa` e do App Runner, com o segredo Oracle e o domínio `fisiomapa.gofisio.com.br`. |
| [infra/cloudformation.yml](../infra/cloudformation.yml) | Template opcional do bucket S3 privado para um front separado da API. |
| [infra/DNS_fisiomapa.gofisio.com.br.md](../infra/DNS_fisiomapa.gofisio.com.br.md) | Registros DNS do subdomínio depois que o App Runner existir. O health previsto é `https://fisiomapa.gofisio.com.br/api/health`. |
| [scripts/deploy_fisiomapa_aws.ps1](../scripts/deploy_fisiomapa_aws.ps1) | Script que encadeia CloudFormation, build da imagem e publicação no ECR. Exige Docker, AWS CLI autenticado e o ARN do segredo Oracle. |
| [docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md](PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) | Condições de segurança, de segredo, de imagem e de conectividade com o Oracle a revisar antes de executar esse script. |


A imagem documentada pode ser construída e iniciada pelos comandos já registrados em `infra/Dockerfile`:

~~~shell
docker build -f infra/Dockerfile -t fisiomapa-api .
docker run -p 8000:8000 --env-file src/api/.env fisiomapa-api
~~~

Esses comandos são instruções futuras, exigem Docker, acesso às imagens/dependências e credenciais próprias, e não foram executados nesta revisão. Os templates e o script não comprovam deploy funcional, orçamento executado ou conectividade AWS–Oracle. O roteiro anterior foi excluído do Git no commit `2013bf6`; use os arquivos existentes e o registro histórico de pendências antes de qualquer implantação autorizada.

## 3. Execução da aplicação

<a id="iniciar-o-painel-fisiomapa"></a>

### 3.1 Preparação dos ambientes Python e Node.js

Use uma cópia do repositório, uma conta Oracle FIAP própria e diretórios de ambiente novos. Execute os comandos Python a partir da raiz; `python` deve apontar ao ambiente ativo da etapa. A API não exige TensorFlow. Cadastro CNES e treinamento têm dependências diferentes: não instale todos os requirements indiscriminadamente no mesmo ambiente.

| Ambiente | Referência Python | Instalação após ativação |
|---|---|---|
| Cadastro municipal e carga SIA | 3.12; API local observada em 3.12.10 | `python -m pip install -r requirements-api.txt "dbfread>=2.0.7" "pyreaddbc>=1.0"` |
| Treinamento e avaliação dos modelos | **3.12.10**, com TensorFlow **2.21.0**, conforme a reprodução operacional AT-07 informada | `python -m pip install -r requirements-notebooks-ml.txt -r requirements-api.txt "joblib>=1.4.0"` |
| API | 3.12; referência também do container | `python -m pip install -r requirements-api.txt` |

[requirements-api.txt](../requirements-api.txt) inclui Oracle, dotenv, pandas e NumPy; os leitores CNES adicionais estão declarados em [requirements.txt](../requirements.txt). O conjunto [requirements-notebooks-ml.txt](../requirements-notebooks-ml.txt) fixa TensorFlow 2.21.0, scikit-learn 1.9.1, NumPy 2.4.6 e pandas 3.1.1. Seu cabeçalho registra o **ambiente acadêmico histórico Python 3.11.9**, mantido na seção 4.2. Para a tutoria, a referência operacional é **Python 3.12.10 + TensorFlow 2.21.0**, utilizado na reprodução AT-07 informada e também no [registro de 15/11](AUDITORIA_PIPELINE_GS_2026_2.md#10-atualização-de-15112026--alinhamento-eda--oracle--dashboard). O comando reaproveita os pins ML existentes, acrescentando Oracle/`python-dotenv` pelos requisitos da API e `joblib` para os artefatos. Ele é o procedimento de preparação de um ambiente novo; não representa uma instalação limpa já validada na máquina do avaliador nem um lock completo. Interrompa se a instalação falhar; preserve os pins e registre a incompatibilidade. Nenhum arquivo de dependências foi alterado nesta revisão.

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

No Linux/macOS, crie com `python3.12 -m venv venv/at07-dados`, `python3.12 -m venv venv/at07-ml` e `python3.12 -m venv venv/at07-api`. A portabilidade desses comandos não constitui validação funcional nesses sistemas. Confira `python --version` e `python -m pip --version` no ambiente ativo antes de instalar. Os ambientes locais de quem desenvolveu o projeto não são distribuídos. Para EDA e kernels acadêmicos históricos, use a seção 4, separadamente.

O frontend usa [web/package.json](../web/package.json) e [web/package-lock.json](../web/package-lock.json). Use **Node.js 22.12 ou superior compatível com o lock**; a restrição do Vite é `^20.19.0 || >=22.12.0`, e o container usa Node 22. A instalação é `npm ci` em `web/` (seção 3.3).

### 3.2 Reprodução independente no Oracle FIAP (AT-07)

Esta sequência documenta a reprodução funcional informada na AT-07, confrontada com o código e os registros existentes. Ela não depende das credenciais, tabelas ou ambientes de integrantes do grupo. Esta atualização documental não repete cargas, treinamento ou consultas Oracle.

#### 3.2.1 Criar o schema manualmente

No SQL Developer, crie uma conexão com o usuário e a senha Oracle FIAP do avaliador. Host, porta e serviço seguem [src/api/.env.example](../src/api/.env.example). A conta precisa ter os privilégios e a quota necessários para criar seus próprios objetos. Abra [scripts/oracle/01_criar_tabelas.sql](../scripts/oracle/01_criar_tabelas.sql) e execute o script completo, como script (F5).

O arquivo cria as cinco tabelas da seção 1.2, o índice explícito `IDX_REABMAP_SIA_MES` e a sequência `REABMAP_LOG_SEQ`; o Oracle também pode criar índices de suporte às chaves primárias. Os objetos pertencem ao usuário conectado. O SQL já inclui `ATENDIMENTOS` anulável, `STATUS_DADO` e as colunas de previsão do contrato EDA. Em uma conta inicialmente vazia, não é necessário aplicar a migração histórica `04_migrar_alinhamento_eda.sql`. Este roteiro adota a criação manual, mesmo que o comentário do SQL também cite o criador Python. O script é de primeira criação; se os objetos já existirem, confira-os antes de repetir, sem apagá-los.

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

O resultado esperado da consulta tem sete objetos com status `VALID`.

#### 3.2.2 Configurar a conexão própria

Crie `src/api/.env` a partir de [src/api/.env.example](../src/api/.env.example), sem sobrescrever um arquivo existente. O [.env.example](../.env.example) da raiz é a referência dos parâmetros operacionais e aponta para esse arquivo de credenciais; não contém usuário ou senha Oracle.

~~~dotenv
ORACLE_HOST=oracle.fiap.com.br
ORACLE_PORT=1521
ORACLE_SERVICE=ORCL
ORACLE_USER=SEU_USUARIO_FIAP
ORACLE_PASSWORD=SUA_SENHA_FIAP
~~~

Substitua os dois marcadores apenas no arquivo local. [src/db/conexao.py](../src/db/conexao.py) usa `oracledb` em modo thin, sem exigir Oracle Instant Client. API, cargas e treino leem a mesma configuração: variáveis já definidas no processo têm prioridade, depois `src/api/.env`, depois `.env` da raiz. Verifique se o terminal não herdou variáveis Oracle de outra conta. O carregamento acontece ao conectar; não publique os arquivos `.env` nem copie credenciais de integrantes do grupo.

#### 3.2.3 Cadastrar os 399 municípios antes da série SIA

No ambiente **dados**, valide primeiro:

~~~shell
python -m src.ingestao.cadastro_municipal
~~~

[cadastro_municipal.py](../src/ingestao/cadastro_municipal.py) coleta IBGE/CNES para os 399 municípios do Paraná, independentemente do `RECORTE` da raiz, e associa as dez mesorregiões históricas. Sem `--gravar`, usa rede e processamento temporário CNES, mas não conecta ao Oracle. Não é validação offline. A rotina integra e valida códigos, atributos, duplicidades, fontes e cobertura.

Confira `municipios: 399`, `mesorregioes: 10`, `persistido: false`, as ausências e `completo_para_pipeline: true`. Preserve o resumo com as fontes, competência e diagnósticos de cada execução. Se a completude for `false`, interrompa e examine `ausencias_detalhadas`; o indicador é diagnóstico e não impede automaticamente uma gravação solicitada.

Após conferir o resumo e a conta de destino, faça a carga inicial:

~~~shell
python -m src.ingestao.cadastro_municipal --gravar
~~~

O resultado deve indicar `persistido: true` e `linhas_processadas: 399`. A rotina chama `gravar_municipios(..., criar_tabelas=False)`: exige a tabela manual, não cria objetos e faz `MERGE` pela chave IBGE. Em uma repetição, atualiza atributos existentes; não apaga SIA, previsões ou índice.

Na coleta real informada na AT-07, o IBGE ficou completo. O CNES `PFPR2609.dbc` (2026-09) continha 74 registros de profissionais em Uniflor (4128302), nenhum elegível CBO 2236. A cobertura comprovada permite contagem e taxa zero com população válida. Zero cadastral não demonstra inexistência de fisioterapeutas em atividade. Sem cobertura ou com dado efetivamente indisponível, preserve `NULL`; a regra completa está no [contrato de dados](CONTRATO_DADOS_E_INTERPRETACAO.md#fisioterapeutas).

Validação e gravação são coletas distintas, e a rotina seleciona as referências mais recentes disponíveis. Não há opção de fixar a competência ou reutilizar um snapshot offline. Compare as fontes e os diagnósticos dos dois resumos; novas publicações podem alterar os atributos. A evidência municipal real desta documentação foi informada na finalização da AT-07; o teste de Uniflor no repositório é uma regressão simulada, não um log dessa coleta.

#### 3.2.4 Carregar a série SIA/SUS canônica

Ainda no ambiente **dados**, confira o CSV local sem acessar Oracle ou baixar microdados:

~~~shell
python -m src.ingestao.carga_eda
~~~

[carga_eda.py](../src/ingestao/carga_eda.py) verifica os bytes do CSV versionado e seu SHA-256 antes de preparar a carga. O [contrato da fonte](../README.md#62-integridade-e-preservação-dos-bytes) é **14.292 registros, 397 municípios, 36 competências (set/2023–ago/2026), 10.658 observados e 3.634 ausências**, com SHA-256 de referência `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`. Uma divergência de hash bloqueia a carga: não regrave ou converta o CSV para contornar a conferência.

Antes da gravação, preserve o estado das tabelas da própria conta:

~~~shell
python scripts/oracle/backup_reabmap.py
~~~

O backup gera CSVs, DDL e manifesto com hashes em um diretório novo `backups/oracle_<data_hora>/`, ignorado pelo Git. Confira `todas_ok: true` e `ddl_ok: true`; se falhar, interrompa. Somente após essa conferência, execute:

~~~shell
python -m src.ingestao.carga_eda --gravar
~~~

A carga exige os 399 municípios já cadastrados e **substitui integralmente SIA, previsões e índice existentes**, numa transação de recarga da série. Não é carga incremental. Depois confere contagens e relê os pares para comparar valor e status com o CSV.

Confira `persistido: true`, `validacao_pos_carga.igualdade_100pct: true` e os totais anteriores. As 3.634 ausências são `ATENDIMENTOS NULL` com `STATUS_DADO='sem_valor_exibido_tabnet'`, sem imputação artificial. **Flórida e Rio Bom permanecem no cadastro de 399, mas não aparecem na extração SIA de 397**; não criar linhas artificiais. Evidência preservada: [02_carga_sia.json](../assets/evidencias_alinhamento_eda/02_carga_sia.json).

#### 3.2.5 Preservar artefatos e executar treinamento, previsões e índice

Antes de qualquer novo treinamento, copie os artefatos históricos para um destino novo, sem sobrescrever backups anteriores. O backup Oracle não inclui modelos. O comando portátil abaixo copia toda a pasta `models/`, incluindo, quando presentes, `metricas.json`, `modelo_baseline.joblib` e `modelo_lstm.keras`:

~~~shell
python -c "from datetime import datetime; import shutil; shutil.copytree('models', 'backups/models_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))"
~~~

Confira a cópia antes de continuar. Ative o ambiente **ML**, com TensorFlow instalado, e execute da raiz:

~~~shell
python -m src.modelo.treino_eda --gravar
~~~

[treino_eda.py](../src/modelo/treino_eda.py) lê Oracle, confere a igualdade com o CSV, aplica o protocolo do notebook 02, gera previsões e calcula o índice territorial experimental. O comando grava métricas/modelos locais, substitui as previsões e o índice Oracle e registra logs. Mesmo sem `--gravar`, esse módulo lê Oracle e treina; não o use para testar a instalação. A rota documentada avalia LSTM e exige TensorFlow. O comentário atual de `requirements.txt` explicita a ausência de fallback automático para Ridge; isso não muda a seleção registrada da média móvel como previsão principal. Ridge é auxiliar, e a presença de um artefato LSTM não o torna o modelo publicado.

A execução validada informada na AT-07 gerou **648 previsões (três meses para 216 municípios) e 216 índices**. [03_treino.json](../assets/evidencias_alinhamento_eda/03_treino.json) registra esses mesmos totais na execução anterior de alinhamento EDA, de 15/11/2026 (`bcae97d`). A versão posterior de `models/metricas.json`, de 16/11/2026 às 20:34:24 (`669f84c`), foi associada à reprodução AT-07 nos registros do commit `99089e8` e é candidata ao futuro commit final, ainda não realizado nesta revisão. A versão anteriormente registrada no Git declara 15/11 às 20:14:07 (`17da34f`); somente os dois metadados de data e código diferem. A [proveniência das métricas](RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas) distingue a associação documental da ausência de log bruto de 16/11 e de vínculo completo entre pesos, scalers e produtos. Resultados iguais não tornam os treinamentos idênticos nem garantem os resultados de futuras bases, competências, ambientes ou critérios de elegibilidade. O cadastro continua com 399 municípios; não completar previsões ou índices ausentes com zero.

As previsões representam **procedimentos ambulatoriais aprovados**, não pacientes, demanda reprimida ou necessidade clínica. O índice é relativo à rodada e experimental, sem classificação clínica validada (ver [metodologia](RESULTADOS_E_METODOLOGIA.md) e seção 1.3). Modelos, métricas, previsões e índice não formam uma transação única; preserve os backups e os resumos para identificar a rodada.

#### 3.2.6 Conferir os produtos na conta do avaliador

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

### 3.3 Subir a API e o dashboard

No terminal da API, na raiz, ative o ambiente **API** preparado na seção 3.1:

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

Abra esses endereços no navegador. O Vite encaminha `/api` à porta 8000; se 5173 estiver ocupada, confira a porta anunciada pelo servidor. Os contratos de erro são `503/dados_bloqueados`, `503/fonte_indisponivel` e `500/erro_interno`, no envelope `detail.codigo/mensagem` (ver [testes e evidências](TESTES_E_EVIDENCIAS.md)). HTTP 503 no board indica fonte indisponível ou dados bloqueados pela validação: confira a configuração da própria conta e os produtos da seção 3.2. Health positivo sozinho não valida banco e interface. O frontend atual depende da API/Oracle, sem fallback automático para snapshot.

Na execução validada, o painel usa cadastro 399/SIA 397, apresenta lacunas como ausentes e mantém municípios sem previsão ou índice identificados como tais. As evidências históricas da interface permanecem na seção 2.2; quantidades e métricas não são substituídas por esta atualização documental. Detalhes de uso em [web/README.md](../web/README.md). As [pendências de infraestrutura](PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) continuam como referência de implantação futura.

### 3.4 Utilitário de snapshot e operações persistentes

`python scripts/export_snapshot.py`, executado da raiz, consulta Oracle e grava `web/public/data/snapshot.json`. É utilitário separado, documentado no [README do frontend](../web/README.md); o cliente atual continua consultando `/api/board` e não usa esse arquivo como fallback. Publicar somente o SPA e um JSON não substitui a API atual.

`python -m src.pipeline` aplica migração, recarrega a série e treina com gravação de produtos; não deve ser utilizado como teste de instalação ou para iniciar o painel. Cadastro, cargas, treino e serviços têm efeitos e pré-requisitos diferentes, detalhados acima. O fluxo usa a média móvel como principal no resultado registrado, mantendo Ridge e LSTM nas colunas auxiliares, sem fallback automático de instalação.

## 4. Reprodutibilidade dos notebooks

### 4.1 Consulta preservada e níveis de reprodução

| Objetivo do avaliador | Procedimento e estado |
|---|---|
| Ler resultados acadêmicos | Abrir os notebooks sem executar células; EDA tem gráficos PNG e tabelas; LSTM tem tabelas estáticas na seção 23 |
| Validar estrutura e arquivos | Usar o ambiente EDA e os validadores locais abaixo; não inicia kernel nem treinamento |
| Executar a EDA novamente | Após validação dos arquivos e conferência do [contrato de bytes](../README.md#62-integridade-e-preservação-dos-bytes), em cópia separada |
| Executar o protocolo LSTM | Nova rodada de treinamento, com ambiente ML, autorização e registro de resultados próprios |
| Recuperar exatamente o ajuste histórico | A existência de joblib ou `.keras` operacional local não comprova vínculo dos pesos/scalers com o ajuste acadêmico histórico |

A consulta dos resultados preservados não exige executar os notebooks. Código e semente não garantem métricas idênticas em hardware/bibliotecas diferentes. Restaurar interação dos widgets sem treino também exige os estados/variáveis necessários, cuja disponibilidade completa não foi comprovada.

### 4.2 Ambientes acadêmicos separados

| Ambiente | Python observado | Bibliotecas fixadas no arquivo específico |
|---|---|---|
| [EDA](../requirements-notebooks-eda.txt) | **3.14.4** | pandas 3.0.2; NumPy 2.4.4; Matplotlib 3.10.9; IPython 9.13.0; nbformat 5.10.4; nbclient 0.10.4; ipykernel 7.2.0; jupyter-client 8.8.0 |
| [ML](../requirements-notebooks-ml.txt) | **3.11.9** | NumPy 2.4.6; pandas 3.1.1; TensorFlow 2.21.0; scikit-learn 1.9.1; Plotly 7.1.0; ipywidgets 8.1.9; anywidget 0.11.0; nbformat 5.11.1; IPython 9.18.1; ipykernel 7.4.0; jupyter-client 8.10.0 |

Os requirements são registros de ambientes observados, não locks completos de dependências transitivas. O ML não teve instalação independente validada. Não combinar esses arquivos em um só ambiente nem alterar pins para contornar uma falha sem registrar a incompatibilidade.

### 4.3 Preparação futura dos ambientes e kernels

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

### 4.4 Arquivos de entrada e validação

A partir da raiz, os arquivos científicos são:

~~~text
data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv
data/qualidade_datasus/manifesto_qualidade.json
notebooks/01_crisp_dm_eda.ipynb
notebooks/02_treinamento_lstm_auditoria.ipynb
~~~

A EDA também lê o [script de qualidade](../scripts/qualidade_datasus_csv.py), importa [suficiencia_eda.py](../scripts/auditoria/suficiencia_eda.py) e inspeciona o catálogo regional e fontes textuais de metadados. A carga procura a raiz entre o diretório atual e seus ancestrais, permitindo raiz ou `notebooks/`. Todos esses caminhos estão no Git atual.

No ambiente EDA:

~~~powershell
Get-FileHash -Algorithm SHA256 data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py
~~~

O primeiro validador confere a fonte e os critérios de qualidade sem gravar; o segundo confere estrutura dos notebooks e os hashes de fonte, derivado e script contra o manifesto, sem executar células. **Se o hash divergir da [referência de identidade da fonte](../README.md#62-integridade-e-preservação-dos-bytes), interromper, sem converter dados ou desabilitar a guarda.** A correção de representação foi validada em checkout isolado antes de sua integração à `main` no PR #3, mantendo essas verificações estritas.

### 4.5 Abertura, ordem de execução e resultados históricos

1. Para leitura imediata, abrir os dois notebooks sem executar. Consultar na EDA as seções 4.6 e 6; na LSTM, as seções 19, 22.5/22.8 e 23.
2. Para futura execução da EDA, conferir o [contrato de bytes](../README.md#62-integridade-e-preservação-dos-bytes) e obter validação bem-sucedida. Salvar uma cópia com nome novo, por exemplo em `logs/notebooks-copias/`, mantendo o diretório de trabalho na raiz ou em uma subpasta do projeto.
3. Selecionar nessa cópia o kernel EDA criado; executar as **15 células Python em ordem**, desde carga/qualidade até verificação final. Conferir erros, períodos, coortes e figuras e salvar a nova evidência separadamente.
4. A LSTM tem **33 células Python**; a execução integral inclui treinamento, backtesting e outras avaliações. A leitura dos resultados preservados não exige executá-las. Uma nova rodada deve percorrer o protocolo em ordem, com planejamento e autorização próprios.
5. Não executar células de treino apenas para restaurar um widget. O estado incompleto exige investigação própria; a recuperação da interação não foi demonstrada.

O runner histórico `scripts/auditoria/reproduzir_eda.py` regrava o notebook original e saídas de auditoria; não é o procedimento padrão de execução em cópia. Outros scripts históricos dependem de exports/backups ignorados ou fazem Oracle/rede quando invocados. O [relatório da consolidação documental](RELATORIO_DOC_01.md) registra a distinção entre instruções futuras e verificações realizadas.

## 5. Estrutura do repositório

~~~text
FisioMAPA/
├── README.md                         # Apresentação e instruções do projeto
├── .env.example
├── config/                         # Critérios de entrega por componente
├── data/
│   ├── eda/                        # CSV acadêmico
│   └── qualidade_datasus/          # Derivado e manifesto
├── assets/
│   ├── evidencias_dashboard/       # Capturas e resultados da interface
│   ├── evidencias_alinhamento_eda/ # Registros de migração, carga e treino
│   └── evidencias_revisao_final/   # Conclusão Python após isolamento IBGE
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
