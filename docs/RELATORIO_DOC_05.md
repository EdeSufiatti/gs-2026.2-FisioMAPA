# DOC-05 — Consolidação editorial e preparação para revisão

Referência: **15/11/2026**. Lote documental, com inspeção estática e preparação explícita do conjunto de arquivos. **Sem commit, push, Pull Request, merge, rede, Oracle, implantação ou execução de notebooks.**

**Atualização posterior ao lote:** o conjunto DOC-05, incluindo a correção CRLF/LF, foi incorporado à `main` pelo [PR #3](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/3), no commit `70d93f01930e1f45e6e96408633e237581ecdcf3`, em 15/11/2026. Os estados de branches, índices e worktrees registrados abaixo descrevem o fechamento anterior a essa integração. O merge não representa nova execução dos ensaios nem encerra as demais pendências.

## 1. Resultado e arquivos

O [README](../README.md) foi consolidado como candidato na worktree `logs/worktrees/csv-academico/`, branch `fix/csv-academico-bytes`, e posteriormente incorporado à raiz da `main` pelo PR #3. A cópia da raiz não foi sobrescrita durante o DOC-05; a promoção ocorreu pela integração Git posterior.

| Arquivo | Alteração no DOC-05 |
|---|---|
| [README.md](../README.md) | Linguagem impessoal, redução de duplicações, seção 7.2 técnica e índice com 18 links |
| [config/contrato.md](../config/contrato.md) | Três atribuições pessoais substituídas por componentes e critérios de entrega |
| [Acompanhamento da entrega](ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Estado da documentação e linguagem institucional; sincronização pendente à época, concluída depois pelo PR #3 |
| [Relatório da correção CSV](RELATORIO_CORRECAO_CSV_ACADEMICO.md) | Complemento DOC-05 e correção de referência textual malformada para uma evidência local |
| RELATORIO_DOC_05.md | Este relatório, com inventário e recomendações |

A regra de [.gitattributes](../.gitattributes) e o [CSV acadêmico](../data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv) já estavam preparados no índice e **não foram editados**. Nenhum arquivo foi excluído, movido ou renomeado.

Foram inventariados **163 arquivos rastreados ou já integrantes do candidato** na abertura, com **156 conteúdos textuais** lidos pelo inventário de higiene; a busca dirigida de atribuições percorreu 145 arquivos textuais versionados e foi complementada pelos dois notebooks em leitura. Nenhum modelo binário foi desserializado.

Cópias prévias do README de ambas as worktrees, contrato, acompanhamento e relatório CSV, além do inventário detalhado e dos hashes iniciais, foram preservadas em `logs/doc05_20261115_rsuxqi8l/`, pasta ignorada. Esses arquivos de apoio não integram o conjunto para commit e não são destinos do índice público.

## 2. Revisão editorial

- **Seções 1–3:** retirada da atribuição de execução à “frente responsável”; preservados problema, público, identificação acadêmica, pergunta orientadora e fundamentos do SUS.
- **Seção 7.2:** incorporada a redação impessoal já editada na raiz. O link relativo da auditoria foi conservado no candidato, assim como as limitações de persistência, transação, publicação e leitura da API.
- **Seção 8:** mantidos os títulos, as reservas, os conteúdos aguardados e a exigência de evidências reais; removida a atribuição exclusiva de responsabilidade. Não foram acrescentadas funcionalidades, capturas, URLs ou resultados.
- **Seção 12:** os detalhes de outros lotes e referências repetidas foram concentrados no índice. A tabela dos 180 testes e os comandos permaneceram preservados; as contagens históricas de 56, 388, 177 e 23 continuam nos documentos de origem, sem serem somadas.
- **Seções 15–16:** preservados os marcos de desenvolvimento e o conteúdo ODS. Referências duplicadas do encerramento foram reunidas no índice; o contrato passou a descrever componentes.

O roteiro de evolução e a referência AWS foram mantidos. As instruções de instalação, execução, kernels e reprodução não foram reescritas. Redução editorial não elimina limites metodológicos nem muda o estado de comprovação da aplicação.

## 3. Autoria coletiva e exceções

O contrato corrente deixou de associar três linhas de entregas a pessoas: “Pessoa” foi substituída por “Componente”, com análise exploratória, modelagem e dados/aplicação. Os artefatos, entregas e critérios de aceite dessas linhas permanecem iguais. Não se afirma que todos os integrantes executaram as mesmas atividades.

README e acompanhamento agora descrevem o estado da implementação, documentação, testes e publicação de forma impessoal. Foram preservadas a identificação acadêmica, a tutora, o coordenador, a atribuição legal do template FIAP e URLs que identificam o repositório. Nome de conta numa URL e a fonte tipográfica `Georgia` no CSS não são créditos de execução.

| Referência histórica preservada | Motivo |
|---|---|
| [Registro de melhorias](REGISTRO_MELHORIAS_GEORGIA.md), incluindo responsável e branch históricos | Registro de execução identificado por hashes em outros documentos e evidências; sua reescrita mudaria a prova original |
| [Auditoria consolidada](AUDITORIA_CONSOLIDADA_DADOS.md), inclusive a referência histórica a entregas da autora | Relato fechado e referências de integridade; não reatribuído a um grupo |
| Branches e caminhos históricos em compatibilidade SIA, VAL-01, integração e evidências JSON | Identificadores de proveniência e contexto das verificações |
| Relatórios DOC-01/02/03 e evidências de reservas da dashboard | Estados e instruções registrados em datas anteriores, preservados como história |
| Autores e demais metadados Git | Não foram modificados |

Na inspeção inicial, o nome `REGISTRO_MELHORIAS_GEORGIA.md` aparecia em **15 referências, distribuídas por sete arquivos**, incluindo o próprio registro e JSON de identidade. O DOC-05 removeu apenas sua segunda referência redundante no README; manteve o link do índice e não renomeou o documento. Tratamento recomendado: conservar o original identificado e, se houver necessidade editorial futura, criar uma apresentação institucional que o contextualize, sem substituir silenciosamente a evidência.

## 4. Índice e navegação

Os **16 links do DOC-04 foram preservados**. Foram acrescentados o relatório CSV e este DOC-05, ambos incluídos na main pelo PR #3. A primeira coluna de cada uma das **18 linhas** é um link relativo direto para o arquivo correspondente.

As verificações locais abrangem existência, capitalização, âncoras, estrutura das tabelas e inclusão dos destinos no conjunto Git. Não se declara disponibilidade remota: não houve rede neste lote. Links para evidências ignoradas não foram acrescentados ao README.

A inspeção dos 23 documentos Markdown então rastreados encontrou **cinco problemas históricos**, mantidos sem reescrita:

| Origem | Destino histórico | Diagnóstico e tratamento recomendado |
|---|---|---|
| AUDITORIA_PIPELINE_GS_2026_2.md | README_FisioMAPA_revisado.md | Arquivo retirado no DOC-02; consultar o [README atual](../README.md) e manter o contexto histórico |
| RELATORIO_DOC_01.md, duas ocorrências | README_FisioMAPA_revisado.md | Mesmo caso; não recriar um segundo README oficial para mascarar a referência antiga |
| CONTRATO_DADOS_E_INTERPRETACAO.md | Âncora antiga da seção K da auditoria consolidada | Título passou a indicar registro histórico; propor nota de navegação em revisão própria |
| AUDITORIA_CONSOLIDADA_DADOS.md | inventario_entrega.json do lote 4 em data/auditoria_20261114_lote4/ | Evidência local ignorada, ausente do clone; não incluir exportações indiscriminadamente. Há [inventário versionado](evidencias_auditoria_gs_2026_2/notebooks/inventario_entrega.json) e [validação estrutural](evidencias_auditoria_gs_2026_2/notebooks/validacao.json) de outra verificação, com escopo próprio |

Esses problemas não impedem abrir os arquivos do índice atual, mas limitam a navegação interna de documentos históricos. Os registros permanecem byte a byte preservados.

## 5. Fundamentação e ciência

O parágrafo da seção 1, com os dois links normativos, foi preservado literalmente. Não houve nova consulta externa nem nova interpretação jurídica. Permanecem as referências à Lei nº 8.080/1990 e à PNPS, com a delimitação do apoio informacional e sem alegar efeitos assistenciais medidos.

São preservados: 14.292 registros, 397 municípios, 36 competências, 3.634 ausências e 197 elegíveis; resultados temporais, municipais e regionais; métricas de média móvel, Ridge e LSTM; coortes, backtesting, saídas e métodos. Procedimentos não são pacientes; residência não localiza automaticamente atendimento; processamento não é atendimento; ausência não é zero; mesorregiões não são regiões SUS.

## 6. CSV e evidências existentes

Os ensaios abaixo pertencem à preparação da correção. A linha de integração da main foi atualizada após o PR #3; os validadores e testes não foram repetidos nesta atualização documental.

| Verificação | Resultado |
|---|---|
| CSV na worktree e no índice | Bytes iguais; 720.910 bytes e 14.293 CRLF |
| SHA-256 | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |
| Regra de atributos | `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv -text !eol`, preservada |
| Manifesto, derivado, scripts e notebooks | Mesmos bytes dos ensaios anteriores |
| Evidências reaproveitadas | Dois validadores aprovados, 14 testes e três checkouts false/true/input |
| Novas execuções científicas no DOC-05 | Nenhuma; evidências apenas relidas e comparadas |
| Estado de main após o PR #3 | Correção CRLF/LF e regra de atributos incorporadas no commit 70d93f0; blob com o hash esperado pelo manifesto |

A nova preparação documental no índice não autoriza apagar ou renormalizar o CSV. O relatório CSV recebeu apenas complemento de estado e a correção de um endereço textual que combinava `logs/` com caminho absoluto; resultados, objetos e arquivos de evidências dos ensaios não foram alterados.

## 7. Inventário de higiene

As classes abaixo indicam a finalidade e o tratamento; não representam autorização de exclusão.

| Classe | Arquivos e diretórios identificados | Diagnóstico e recomendação |
|---|---|---|
| **A — Execução** | src/, web/, requirements operacionais/API, exemplos de configuração; infra/ como opção de implantação | Preservar o código e os contratos de execução. Infraestrutura documentada não certifica deploy; nenhum requisito ou dependência foi removido |
| **B — Reprodução científica** | Dois notebooks, dois CSV acadêmicos, manifesto, requirements EDA/ML, qualidade e suficiência EDA, métricas históricas | Preservar os insumos e saídas identificados. Instalação independente e pesos/scalers históricos continuam com limitações documentadas |
| **C — Auditoria e evidências** | tests/, scripts/auditoria/, contratos, guias, relatórios atuais e JSON em docs/evidencias_auditoria_gs_2026_2/ | Necessários para localizar controles e resultados. Não confundir presença de arquivo com execução de um teste |
| **D — Histórico protegido** | Registro de melhorias, auditorias e relatórios datados, integração de 11/11, compatibilidade SIA e VAL-01 | Há sobreposição deliberada de períodos/estados. Consolidar a navegação, preservando os originais e seus hashes |
| **E — Locais potencialmente regeneráveis** | .pytest_cache/ e nove diretórios __pycache__/ na raiz | Fora do conjunto para commit; nenhuma exclusão. Não foram encontrados venv/, .venv/, node_modules/ ou dist/ nos locais inspecionados |
| **F — Potencialmente inadequados à publicação** | .env e src/api/.env locais; caminhos de máquina em scripts/documentos; artefato joblib legado sem vínculo acadêmico comprovado | Os .env reais são ignorados e não foram lidos. Caminhos locais e linhagem do artefato exigem tratamento próprio; não incluídos como novos arquivos pelo DOC-05 |

**Logs não são todos descartáveis:** `logs/worktrees/csv-academico/` contém a própria worktree ativa; `logs/correcao_csv_*/` contém índices, objetos e evidências dos ensaios; os backups DOC-05 preservam alterações locais. Nenhum deles pode ser apagado automaticamente. Logs operacionais regeneráveis devem ser separados das evidências antes de qualquer limpeza futura.

### Duplicatas, tamanho e obsolescência

- **Seis arquivos vazios de suporte:** models/.gitkeep e os __init__.py de dashboard/db/ingestao/modelo/tratamento. Hash igual por serem vazios; finalidade de pacote/reserva distinta. Preservados.
- **Schema SQL duplicado:** scripts/oracle/01_criar_tabelas.sql e src/db/schema.sql são byte a byte iguais. Recomendação futura: documentar a fonte de verdade e revisar consumidores antes de consolidar. Não removidos.
- **Arquivos acima de 1 MiB:** derivado de qualidade, **3.818.347 bytes**, e notebook EDA, **2.631.873 bytes**. São insumo e evidência científica, com justificativa; não foram limpos outputs.
- **Legado identificado:** src/dashboard/ possui documentação explícita de legado; manter para regressão/rastreabilidade. O joblib de **1.110 bytes** não foi carregado e não comprova reprodução da LSTM acadêmica.
- **Backups/temporários versionados:** nenhum caminho com sufixo .bak, .tmp ou .log, nome de backup, ou .env efetivo encontrado na listagem rastreada. Nenhum diretório vazio foi encontrado na árvore técnica inspecionada.
- **Documentação redundante:** repetições de referências foram reduzidas no README; relatórios históricos com sobreposição permanecem necessários para explicar mudanças. Qualquer reorganização exige um mapa de referências e decisão própria.

### Caminhos locais e sensibilidade

Foram identificados caminhos de unidade Windows em .dockerignore, .env.example, data/iniciar_ingestao_noturna.ps1, infra/DNS_fisiomapa.gofisio.com.br.md, src/ingestao/disco.py e em metadados/saídas ou registros históricos de notebooks/auditorias. Há mistura de exemplos de configuração, limites de portabilidade e metadados da execução; não se presume que todos sejam erros ou segredos. Esses arquivos permaneceram preservados. A referência malformada do relatório CSV foi corrigida para caminho relativo.

A busca estática por identificadores AWS, marcadores de chave privada, URLs com credenciais e atribuições textuais de senha/chave não encontrou indícios nos conteúdos inspecionados. O campo sensível identificado no template da API é vazio ou placeholder. Não foram reproduzidos valores nem lidos .env reais ou diretórios de credenciais. Essa busca não certifica segurança da conta, do histórico completo ou de toda forma possível de segredo.

.gitignore protege .env reais, .aws/, ambientes, caches e logs, e mantém exceções exatas para os dois CSV acadêmicos. Nada foi alterado nessa política. O conjunto preparado não inclui caches, logs, backups, ambientes, configurações privadas ou dados Oracle exportados.

## 8. README da raiz e integração segura

| Local | Branch/HEAD na abertura | Estado |
|---|---|---|
| Raiz | docs/revisao-arquitetura-fisiomapa, e8c6bda | README modificado localmente na seção 7.2; CSV local também já modificado |
| Worktree técnica | fix/csv-academico-bytes, eda8293 | Dois arquivos técnicos preparados; README/acompanhamento locais; relatório CSV novo |
| main e origin/main | eda82936a042959db7c9e45f8f7a2d90bf994304 | Referências locais coincidentes; sem consulta ao servidor |

SHA-256 do README da raiz preservado: `94c96b21c4d22871441d893987db8ffeb515293ddcb1a40cfc4e94a00d65f96b`. A alteração legítima da seção 7.2 foi incorporada ao candidato com o link da auditoria, que faltava na edição da raiz. Não houve cópia por cima do README modificado nem troca de branch na raiz.

**Impedimento histórico à substituição direta, anterior ao PR #3:** a raiz e a worktree pertenciam a branches distintas e a correção ainda não tinha commit. Copiar o README manualmente apenas criaria uma modificação descolada dos demais arquivos da correção; não sincronizaria o histórico nem a main. A restrição a commit/merge impediu concluir a substituição oficial naquele lote. A integração posterior do PR #3 superou esse impedimento.

A sequência recomendada no DOC-05 era registrar o conjunto técnico por commit autorizado, integrar essa branch à main por Git e abrir/atualizar uma worktree adequada da main, preservando antes as duas alterações locais da raiz. Essas ações não foram executadas pelo DOC-05. A incorporação do conjunto à main foi posteriormente concluída pelo PR #3, sem cópia manual como substituto da integração Git.

## 9. Conjunto preparado e validação

Registro histórico do fechamento do DOC-05, antes do PR #3. A tabela e as capturas de status preservam os sete caminhos preparados naquela etapa, posteriormente incorporados à main.

| Caminho selecionado para o índice | Finalidade |
|---|---|
| .gitattributes | Correção já preparada, sem reedição |
| data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv | Blob CRLF já preparado, preservado |
| README.md | Documento principal pretendido |
| config/contrato.md | Contrato impessoal de entregas |
| docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md | Pendências e estado da integração |
| docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md | Evidências da correção e complementos documentais |
| docs/RELATORIO_DOC_05.md | Revisão editorial e higiene deste lote |

A preparação usou somente caminhos explícitos. Os dois blobs já preparados foram preservados; nenhum outro arquivo pendente foi descartado. O índice da raiz e os arquivos originais permaneceram sem alterações pelo DOC-05. A listagem exata do índice e os hashes foram conferidos após a preparação.

Verificações: identidade dos arquivos protegidos, comparação do README com a edição anterior, preservação literal das seções científicas e normativas, comandos, tabelas, links e 18 destinos do índice, além de status/diff das worktrees. Não houve instalação, execução dos comandos documentados ou repetição dos testes científicos.

### Fechamento local

No fechamento do DOC-05, o índice da branch técnica continha **exatamente sete caminhos**, cinco modificados e dois novos. Não havia diferenças fora do índice nem arquivos novos não ignorados nessa worktree:

```text
M  .gitattributes
M  README.md
M  config/contrato.md
M  data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
M  docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md
A  docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md
A  docs/RELATORIO_DOC_05.md
```

Na raiz, o estado permanecia igual ao inicial, sem itens preparados:

```text
 M README.md
 M data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
```

O status da raiz também informou falta de permissão para abrir `.pytest_cache/`. Seu conteúdo não foi inspecionado nem suas permissões foram alteradas; isso limita a inspeção desse cache local, que não integra os arquivos selecionados.

Naquele fechamento, os **162 arquivos rastreados da raiz** e seu índice mantinham os hashes iniciais. Dos 163 arquivos do candidato inicial, **159 permaneceram idênticos** e quatro documentos receberam as alterações listadas; o novo DOC-05 levou o conjunto a 164 arquivos. Os blobs previamente preparados permaneceram `5205b6c0e06ef8aaea2afa1ecc294ce2e2a40fe8` para `.gitattributes` e `a8aee1ae29ac942d48219c686fb681ae0eb71cea` para o CSV. O Git reconhecia `text: unset` e `eol: unspecified` no índice. O CSV indexado era igual à cópia de trabalho e só diferia do blob da HEAD daquela etapa por CRLF/LF.

Os **18 destinos do índice de rastreabilidade** existiam, estavam rastreados e não eram ignorados. O diff preparado reunia cinco documentos e os dois arquivos técnicos já preparados. O volume visual do diff do CSV decorria das terminações de linha; não representava mudança tabular. A verificação de whitespace considerou CRLF intencional e não apresentou erros. HEAD, main e origin/main permaneceram nos identificadores de abertura; nenhum commit foi criado pelo DOC-05. A integração posterior é a do PR #3, registrada na abertura deste relatório.

## 10. Pendências para aprovação/publicação

- Para novas alterações, revisão e autorização específica antes de commit ou qualquer operação de publicação; o conjunto original DOC-05 já foi incorporado pelo PR #3.
- Integração do README e do CSV corrigidos à raiz da main: concluída pelo PR #3, commit 70d93f0; não permanece como pendência.
- Nomes/RMs acadêmicos ainda em placeholders; confirmar composição e regra de 3–5, sem preencher nomes por inferência do contrato antigo.
- Vídeo, PDF, acesso aceito da tutoria, URL canônica e evidências funcionais/publicação da dashboard ainda pendentes.
- Cinco problemas de navegação histórica, referências a caminhos locais e linhagem do artefato legado registrados para decisão posterior.
- Limitações de fontes, reprodução independente, widgets, publicação por rodada e homologação continuam abertas.

A revisão editorial e a preparação do conjunto não equivalem à aprovação integral da GS. Foram efetivamente feitas as cinco alterações documentais listadas e a preparação dos sete caminhos; limpeza, renomeações, novas integrações e soluções científicas permanecem apenas recomendações.
