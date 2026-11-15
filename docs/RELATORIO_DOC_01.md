# FisioMAPA — Relatório DOC-01

**Lote:** consolidação e revisão documental final. **Data:** 14/11/2026, America/Bahia. **Base Git local:** 93b4e224594272fe6b9862b53dd4f28cd66e3e53.

**Entrega:** [README_FisioMAPA_revisado.md](../README_FisioMAPA_revisado.md), consolidado e ainda **candidato à aprovação**. O README original não foi substituído. A conclusão do DOC-01 não representa aprovação integral para entrega.

## 1. Escopo e arquivos

Foi reorganizado o candidato para apresentar problema público, beneficiários, tecnologias, resultados, aplicações, reprodução e evolução. As seções reservadas à dashboard mantiveram títulos, conteúdo e finalidade.

Lista exata das alterações deste lote:

| Ação | Arquivo |
|---|---|
| Modificado | [README_FisioMAPA_revisado.md](../README_FisioMAPA_revisado.md) |
| Criado | [docs/RELATORIO_DOC_01.md](RELATORIO_DOC_01.md) |

Nenhum outro arquivo foi criado ou modificado pelo DOC-01. O CSV já aparecia modificado e o candidato já estava não rastreado no início. Não houve staging, commit, tag, push ou merge.

## 2. Fontes consultadas e método

Referências documentais:

- [README original](../README.md) e candidato anterior, incluindo as reservas da dashboard.
- [Auditoria da pipeline](AUDITORIA_PIPELINE_GS_2026_2.md), inclusive o complemento de preservação documental.
- [Auditoria consolidada](AUDITORIA_CONSOLIDADA_DADOS.md), distinguindo os lotes e seus estados históricos.
- [Evoluções futuras](EVOLUCOES_FUTURAS_DADOS.md), lido integralmente: 16 propostas e seus critérios.
- [Qualidade do CSV](qualidade_datasus_csv.md), [contrato de interpretação](CONTRATO_DADOS_E_INTERPRETACAO.md) e [guia do gestor](GUIA_INTERPRETACAO_GESTOR.md).
- [EDA](../notebooks/01_crisp_dm_eda.ipynb) e [LSTM](../notebooks/02_treinamento_lstm_auditoria.ipynb), em leitura JSON de código, Markdown e outputs preservados.
- [Requirements geral](../requirements.txt), [API](../requirements-api.txt), [EDA](../requirements-notebooks-eda.txt) e [ML](../requirements-notebooks-ml.txt).
- [Manifesto](../data/qualidade_datasus/manifesto_qualidade.json), dois CSVs, [script de qualidade](../scripts/qualidade_datasus_csv.py), [validador estrutural](../scripts/auditoria/validar_entrega_notebooks.py), catálogo regional e scripts de apoio.
- Contrato de frentes, metadados da aplicação, Dockerfile, métricas operacionais e histórico Git local.

O enunciado CitizenTech fornecido integralmente pela responsável na conversa orientou o checklist. As instruções do DOC-01 foram recebidas no arquivo anexado “Pasted text.txt”. Não se criou cópia de enunciado nem se consultaram pela rede a plataforma FIAP, o template externo, permissões do GitHub ou o deploy.

**Método:** conferência de períodos, denominadores, código e saídas salvas; leitura independente dos valores textuais do CSV para conferir as somas descritivas; interpretação apenas de literais do catálogo geográfico via AST; verificação de caminhos, âncoras, hashes e sintaxe dos exemplos PowerShell. Nenhuma célula do notebook foi executada, importada como programa ou avaliada por exec/eval. As métricas dos modelos foram lidas das saídas existentes, não recalculadas.

## 3. Alterações editoriais

O candidato passou a ter 16 seções, mantendo a dashboard na seção 8 para conservar as subseções 8.1–8.3. A organização segue:

1. Problema público e beneficiários.
2. Objetivos e contribuição para CitizenTech.
3. Componentes implementados e seus estados de evidência.
4. Resultados e aplicações para a gestão pública.
5. Machine Learning e painéis acadêmicos.
6. Fontes e qualidade.
7. Arquitetura e pipeline.
8. Reservas da dashboard.
9. Execução da aplicação.
10. Reprodução acadêmica.
11. Estrutura do repositório.
12. Testes e evidências.
13. Limitações.
14. Roteiro tecnológico.
15. Histórico.
16. ODS, equipe e entrega.

A apresentação começa pelo que o gestor pode investigar: mudança, período, território, contribuição para o agregado e disponibilidade de registros. As limitações aparecem ligadas aos resultados e numa síntese própria; não substituem a descrição das contribuições científicas e tecnológicas.

O texto distingue beneficiários diretos — gestores, planejamento e equipes de informação — e indiretos — cidadãos e comunidades. Não declara melhoria de acesso ou economia de tempo já medidas.

## 4. Resultados acadêmicos conferidos e incorporados

### 4.1 EDA: períodos e coortes

| Resultado incorporado | Conferência / referência no notebook |
|---|---|
| 14.292 registros, 397 municípios, 36 competências, 3.634 ausências | Fonte e célula eda-dados-codigo; setembro/2023–agosto/2026 |
| Recorte principal: 35 meses, 13.895 registros e 3.536 ausências | Até julho/2026; agosto preservado e examinado separadamente |
| 130 municípios completos nos 35 meses | eda-disponibilidade-codigo e interpretação subsequente |
| Coorte anual: 172 municípios com os 12 valores observados | eda-equivalentes-codigo; fevereiro–julho de 2025 e 2026, não 12 meses consecutivos |
| 1.204.439 → 1.170.586 procedimentos; −2,81% | Somas reconferidas: variação não arredondada −2,8106861368653813% |
| Top 10: 61,75% na coorte de 130 | eda-territorial-codigo; 4.183.507 / 6.774.636, em 35 meses |
| Curitiba: +128.997, +53,30% | 242.004 → 371.001 nos semestres homólogos; eda-padroes-codigo |
| Almirante Tamandaré: −28.037, −79,24% | 35.383 → 7.346 no mesmo contraste |
| 397 encaminhamentos documentais | eda-gestao-codigo e resultados; não apresentados como alertas clínicos ou integração ao React |

A categorização municipal foi mantida: 225 incompletos, 110 demais combinações, 25 reduções nos seis pares, 19 elevações, 17 concentrações temporais e um sem diferença. Ela soma 397; os 172 comparáveis não se confundem com os 130 completos nem com os 197 elegíveis à modelagem.

As aplicações descritas são conferência de competências, monitoramento em coortes fixas, comparação territorial e investigação de concentração/mudanças. Não se atribuiu causa assistencial a diferenças administrativas.

### 4.2 Regionalização confirmada

A análise regional existe na seção **4.6 da EDA**, não apenas em scripts de conciliação.

- Catálogo local: 399 municípios e dez mesorregiões históricas.
- Correspondência IBGE7–IBGE6 unívoca e associação de todos os 397 códigos do CSV; sem perda/multiplicação das 13.895 linhas do recorte.
- Norte Central: 79 municípios no catálogo e 77 na fonte, com ausência de Flórida e Rio Bom.
- Comparação regional anual: os mesmos 172 municípios da comparação global, com tamanhos regionais explícitos no README.
- Metropolitana de Curitiba: 30 de 37 municípios comparáveis, +61.220 procedimentos e +13,97%.
- Norte Pioneiro: dez de 46 comparáveis, −27.614 e −52,56%.
- Na Metropolitana, Curitiba aumentou 128.997 e o saldo dos demais 29 foi −67.777; não se afirma redução em cada um deles.
- Na coorte dos 130 completos, Metropolitana reúne 37,47% do volume; Curitiba responde por 59,19% da parcela regional, outro denominador.

O notebook registra conferência externa anterior contra o IBGE. O DOC-01 reconferiu a correspondência e as somas locais sem repetir consulta. A divisão é histórica, diferente da divisão geográfica de 2017 e das regiões/macrorregiões de saúde do SUS. O README documenta essa diferença e conserva a integração assistencial como proposta.

### 4.3 Machine Learning

Os valores acadêmicos foram conferidos nos outputs **01ccaa6f** e **fc5338af**, nas tabelas das seções 19, 22.5 e 23.

| Grupo / modelo | MAE | RMSE |
|---|---:|---:|
| Principal — média móvel | 212,60 | 603,81 |
| Principal — LSTM | 249,14 | 1.315,10 |
| Principal — Ridge | 328,64 | 1.649,72 |
| Complementar — média móvel | 14,89 | 36,84 |
| Complementar — Ridge | 16,26 | 37,88 |
| Complementar — LSTM | 16,56 | 38,44 |

O principal tem **197 municípios/591 observações** e o complementar **18/54**, ambos com alvos maio–julho/2026, mas com composição e volumes diferentes. Não foram comparadas diretamente as magnitudes dos erros entre grupos.

Foi incorporado o fluxo 397 → 252 com alvos completos → 215 com entrada e teste completos → 197 com pelo menos oito janelas. A célula **1447315b** confirma:

- 4.622 janelas históricas de seleção.
- 4.066 de ajuste, alvos até janeiro/2026.
- 187 de validação, alvos fevereiro–abril.
- 369 excluídas.
- Teste com entrada fevereiro–abril e alvos maio–julho.

O README distingue a normalização inicial do scaler final ajustado às entradas do ajuste após log1p, o monitoramento da validação e a dependência entre janelas.

No backtesting, o output **fcd78533** confirma coortes de 165/179/176 municípios, com média móvel de menor MAE nas rodadas 1/3 e Ridge na 2. O registro de sementes 7/42/123 foi descrito como exploração, sem intervalo de confiança.

As métricas do arquivo operacional **models/metricas.json** foram mantidas em tabela separada: MAEs 180,87/200,46/209,35 e MAPEs 429,02/837,32/488,50, para média móvel/Ridge/LSTM. O arquivo histórico não comprova desempenho da metodologia operacional atual ou vínculo com o experimento CSV.

## 5. Situação comprovada dos painéis acadêmicos

| Componente | Código e saídas encontradas | Limite registrado |
|---|---|---|
| Seção 18 — comparação | Dropdown de período; alternância MAE/RMSE; gráfico/tabela por modelo | Não se atribuiu ao código todo controle apenas proposto na introdução da seção |
| Seção 18 — horizonte | Período, MAE/RMSE e horizonte 1–3 | Consulta retrospectiva, não intervalo de incerteza |
| Seção 21.6 — territorial | Dropdown dos 397 municípios, cobertura histórica e consulta ao histórico/resultados principais | Previsões/métricas são as dos 197; os 18 complementares não atualizam automaticamente essas fontes |

Os resultados municipais de cobertura e erro foram distinguidos de confiança estatística. A disponibilidade histórica percentual não garante elegibilidade nem precisão.

As observações de interação das seções 18.10/18.13 e 21.7 pertencem ao ambiente original. As cinco views de widgets não possuem estado completo salvo, e a célula **07bc882b** conserva contador nulo. A leitura estática não certifica funcionamento ao reabrir. O README direciona a consulta às tabelas da seção 23 sem treino.

Foram separados três estados: implementação acadêmica existente; disponibilidade na dashboard dependente de evidência própria; integração futura proposta. Nenhuma captura, índice arbitrário de confiança ou funcionalidade React presumida foi criada.

## 6. Evolução tecnológica recuperada

O roteiro do README agrupa as propostas já documentadas e inclui, para cada prioridade, problema, benefício esperado, dados, validação e estágio:

1. Fontes versionadas, manifesto, linhagem e identificação de rodadas; verificador puro existente, integração pendente.
2. Monitoramento durável de revisões DATASUS, distinto das guardas locais existentes.
3. População/envelhecimento compatíveis e taxas com denominadores válidos.
4. Oferta CNES por competência, vínculo SUS, jornada e estabelecimentos, junto a capacidade, filas e espera de fontes próprias.
5. Fluxos residência–atendimento e catálogo oficial vigente de regiões/macrorregiões de saúde.
6. Novos modelos/baselines, múltiplas origens de backtesting e intervalos avaliados por cobertura/largura.
7. Critérios previamente validados para sinalizar ou suprimir previsões frágeis, sem limiar arbitrário.
8. Degradação preditiva após chegada dos alvos, sem retreinamento automático presumido.
9. Moran/LISA com matriz de vizinhança, permutações, sensibilidade e múltiplas comparações.
10. Avaliação com gestores, tempo/acerto, inconsistências confirmadas e encaminhamentos úteis com denominadores.
11. Pesquisa de índice assistencial com dados independentes, validação externa e equidade.

O texto não apresenta essas propostas como integrantes da versão entregue. A persistência independente de previsões/índice é apenas referenciada à auditoria anterior; sua correção não foi implementada ou reauditada.

## 7. Instruções de reprodutibilidade acrescentadas

Foram documentados:

- Python **3.14.4 EDA** e **3.11.9 ML**, com tabela de bibliotecas conferida nos requirements específicos.
- Exemplos PowerShell para conferir intérpretes, criar e ativar ambientes novos e instalar os respectivos requirements.
- Nomes próprios de kernels com sufixo, registro via ipykernel e seleção em cópias por frontend/IDE disponível.
- Advertência de que os seletores de versão do launcher não garantem a versão de correção e de que os requirements não incluem JupyterLab/Notebook.
- Caminhos reais da fonte, derivado, manifesto e notebooks, além dos módulos QD-01/catálogo.
- Validação de fonte e confronto com manifesto pelo validador estrutural, sem executar células.
- Abertura sem execução para leitura histórica; futura EDA em cópia, com suas 15 células em ordem; nova execução LSTM como treinamento separado.
- Ausência de pesos/scalers identificados, estado incompleto dos widgets e falta de garantia de reprodução numérica exata.
- Separação entre requisitos mínimos da API e o arquivo operacional amplo.
- Distinção dos runners históricos que sobrescrevem notebooks ou dependem de evidências ignoradas.

Esses comandos **não foram executados no DOC-01**. Naquele fechamento, a diferença CRLF/LF impedia a validação em clone limpo; a correção foi posteriormente incorporada à main pelo PR #3, commit `70d93f0`, conforme o [relatório técnico](RELATORIO_CORRECAO_CSV_ACADEMICO.md). O texto manda interromper diante de uma falha de integridade; não oferece conversão automática, relaxamento de hash ou modificação dos dados como solução documental.

## 8. Reservas da dashboard preservadas

A comparação literal do bloco anterior e posterior confirmou preservação integral:

| Subseção | Estado ao final do DOC-01 |
|---|---|
| **8.1 — Funcionalidades e contrato visual** | Reservada — complementação pela frente da dashboard |
| **8.2 — Evidências da dashboard** | Reservada — complementação pela frente da dashboard |
| **8.3 — Publicação e demonstração** | Reservada — complementação pela frente da dashboard |

Permanecem aguardados funcionalidades efetivas, filtros/mapa/indicadores, séries/previsões, ausências/erros, testes integrados, capturas reais, ambiente/versão/commit e URL validada. A documentação de infraestrutura não foi transformada em declaração de implantação bem-sucedida.

A âncora **iniciar-o-painel-fisiomapa**, usada por web/README.md, foi acrescentada ao candidato na seção 9. Não foi necessário alterar o arquivo da frente web.

A ausência das evidências não impede concluir o DOC-01, mas **impede considerar o README integralmente aprovado**. Seu aceite definitivo depende de recebê-las e conferir consistência com a aplicação.

## 9. Testes, histórico e conformidade

O candidato passou a identificar corretamente os **180 testes aprovados em dez suítes** como resultado da auditoria anterior, sem somar as execuções de outros lotes. O DOC-01 não executou testes funcionais/unitários nem renovou métricas.

Foram distinguidas validação estática, testes locais, avaliação acadêmica e homologação integrada. Os marcos 0.1.0–0.2.3 permanecem registros históricos; o merge **93b4e22 de 14/11/2026** foi confirmado no Git local, sem afirmar releases ou tags publicadas.

O checklist CitizenTech cobre problema/público, escolhas técnicas, dados, resultados, protótipo, testes, ODS/impacto, equipe, template, acesso privado/tutoria, PDF e vídeo. Os campos de nomes/RMs permaneceram pendentes; cinco placeholders não foram apresentados como equipe confirmada.

A contribuição para ODS 3/meta 3.8 e ODS 10 foi ligada a um protocolo futuro de compreensão, tempo e acerto de tarefas com gestores. Não se inventaram resultados de impacto, redução de espera, melhora de acesso ou economia.

## 10. Pendências que continuam abertas

| Pendência | Frente / evidência necessária |
|---|---|
| CRLF local versus LF versionado — resolvido após o DOC-01 | Correção e ensaios registrados no relatório técnico; regra de atributos e bytes originais incorporados à main pelo PR #3, commit 70d93f0 |
| Conciliação causal CSV/Oracle | Antecedentes, filtros, campos, versões e referências equivalentes |
| Publicação/linhagem por rodada | Implementação futura coordenada conforme auditoria, incluindo limites de leitura da API |
| Instalação independente dos ambientes | Validação em cópia nova, com Python/plataforma/kernel/frontend identificados |
| Pesos/scalers e interação histórica | Artefatos identificados ou nova rodada autorizada; validação de widgets separada |
| Dashboard 8.1–8.3 | Funcionalidades, capturas, testes integrados e demonstração pela frente responsável |
| Equipe de 3–5, nomes/RMs | Composição final confirmada ou exceção formal comprovada |
| Template e acesso do repositório | Confronto com template, URL canônica, privacidade e acesso aceito da tutoria |
| PDF acadêmico e vídeo ≤5 minutos | Artefatos finais com conteúdo e links acessíveis; prazo confirmado na plataforma |
| Impacto social | Protocolo e medição futura com usuários/dados apropriados |

Os documentos anteriores conservam afirmações históricas de arquivos fora de HEAD e de derivado ignorado. O candidato do DOC-01 esclarecia que os insumos acadêmicos estavam no Git, mas o impedimento de bytes e a ausência de evidências operacionais seguiam abertos naquele momento. O impedimento CRLF/LF foi posteriormente resolvido pelo PR #3; essa integração não comprova as evidências operacionais restantes. As capturas das auditorias anteriores permanecem históricas.

## 11. Verificações documentais e preservação

| Verificação realizada no DOC-01 | Resultado |
|---|---|
| Caminhos/links internos do candidato | 70 ocorrências conferidas; nenhum destino/âncora local inválido após criação deste relatório |
| Referência usada por web/README.md | Âncora histórica presente no candidato |
| Bloco reservado 8.1–8.3 | Igual ao texto recebido, incluindo marcadores e orientações |
| Exemplos PowerShell | Oito blocos analisados pelo parser; zero erros de sintaxe; zero blocos executados |
| Arquivos preexistentes inventariados | 159, incluindo rastreados e documentos/evidências locais |
| Modificações nesses arquivos | Somente README_FisioMAPA_revisado.md |
| Arquivos preexistentes preservados | 158 identidades SHA-256 iguais ao início |
| Índice Git | SHA-256 preservado |
| Código, API, React, infraestrutura, notebooks e modelos | Preservados |
| CSVs, manifesto, métricas, requirements e .gitignore | Preservados |
| Ambientes | Nenhuma instalação, atualização, remoção ou registro de kernel realizado |

Identidade do candidato:

~~~text
SHA-256 antes: fc07a4ccb70a8e3f0a26c3e0b558a31b6aa6cc9d16278cfa4053583d509f6c3d
SHA-256 depois: e880a80070b028d026f10b6a642a1d18af809562aab62e1da5220da5d88f39c6
~~~

Não houve acesso Oracle, rede, ingestão, treinamento, inferência ou execução de notebooks/serviços. A reconferência descritiva do CSV não alterou valores nem ausências. Nenhum arquivo foi apagado, movido ou renomeado.

**Parecer do lote:** consolidação documental concluída dentro do escopo. O README permanece candidato; as reservas e as pendências técnicas/acadêmicas continuam identificadas.

