# Testes e evidências — FisioMAPA

Complemento operacional do [README](../README.md), atualizado em 17/11/2026 por consulta das evidências existentes. Nenhum comando desta página foi executado novamente na revisão documental. Testes, subtestes, cenários de navegador e verificações de compilação possuem unidades diferentes e não são somados.

## Evidências prioritárias e conclusão atual

| Registro preservado | Classificação e alcance |
|---|---|
| [Primeira validação consolidada B/C, 17/11/2026](VALIDACAO_CONSOLIDADA_BC_2026-11-17.txt) | **INCONCLUSIVA** quanto ao conjunto: não iniciou a suíte Python completa porque dois testes ainda chamavam o IBGE real. Contém os resultados complementares Python, Node, TypeScript, Vite, ASGI e Edge/CDP efetivamente obtidos |
| [Conclusão Python após isolamento IBGE, 17/11/2026](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) | **APROVADA no escopo local B/C**, apoiada na suíte completa posterior e nas verificações anteriores preservadas. Não é validação de Oracle/IBGE reais |

Os documentos originais mantêm classificação, datas, falhas de infraestrutura, comandos, stdout/stderr e hashes. A conclusão posterior supre a execução completa que faltava; não transforma retroativamente a primeira evidência em aprovada. Os lotes B/C e os testes de isolamento ainda eram alterações locais, sem commit, sobre o HEAD identificado. O simples checkout desse HEAD não reproduz sozinho o conteúdo validado: os hashes dos arquivos locais constam nas evidências.

## Suíte Python completa

Execução registrada em **17/11/2026, das 17:27:25 às 17:28:10, America/Bahia (UTC−03:00)**. Branch `fix/gs-revisao-final`; HEAD completo `2013bf613e2a974f09a71674746ee3911ba57c22`.

| Medida | Resultado efetivo |
|---|---:|
| Testes aprovados | **577** |
| Subtestes aprovados, separados | **715** |
| Falhas / erros / skips / warnings | **0 / 0 / 0 / 0** |
| Xfail/xpass reportados | 0 |
| Código real de saída | **0** |
| Tempo informado pelo pytest | **43,95 s** |
| Tempo total do processo capturado | 45,135195 s |

A suíte completa foi executada **uma única vez** após aprovação dos direcionados. Saída preservada: `577 passed, 715 subtests passed in 43.95s`; stderr vazio, sem filtros de warnings.

### Ambiente observado e comando exato

Windows, PowerShell, diretório `C:\Users\Georgia\Desktop\FisioMAPA`. Python **3.12.10**, pytest **9.2.0**, pandas **3.1.1**, python-oracledb **26.1.0**, FastAPI **0.163.1**, Starlette **1.10.0**. O interpretador histórico selecionado era:

~~~text
C:\Users\Georgia\Desktop\FisioMAPA_AT07_venv\Scripts\python.exe
~~~

Esse caminho identifica a execução, não um ambiente distribuído com o repositório. O Python do PATH daquela máquina não tinha pytest/pandas/oracledb; não houve instalação ou troca automática de interpretador. A [preparação dos ambientes](EXECUCAO_E_REPRODUCAO.md#31-preparação-dos-ambientes-python-e-nodejs) distingue API, dados, notebooks e treinamento. A evidência não demonstra instalação limpa de todas as dependências de teste.

Comando solicitado, da raiz, com o Python correto no ambiente ativo:

~~~shell
python -m pytest tests/ -q --tb=short -ra -p no:cacheprovider
~~~

Comando **efetivamente executado** na validação histórica:

~~~text
C:\Users\Georgia\Desktop\FisioMAPA_AT07_venv\Scripts\python.exe -X utf8 -B -m pytest tests/ -q --tb=short -ra -p no:cacheprovider --basetemp C:\Users\Georgia\Desktop\FisioMAPA\logs\ibge-isolamento-mwl54b1o-8wf0e\full-pytest
~~~

`-B` e `PYTHONDONTWRITEBYTECODE=1` evitam bytecode; `-p no:cacheprovider` desativa cache pytest. O `--basetemp` era novo e exclusivo: não se deve reutilizar esse caminho histórico numa nova rodada, pois o pytest pode limpar seu diretório temporário. A evidência registra argumentos, ambiente controlado, saída integral, duração e código real. Não houve `--disable-warnings` nem ocultação de stderr.

### Isolamento IBGE e demais fontes

Dois testes foram corrigidos, preservando os casos e as assertions anteriores:

- `tests/test_tratamento.py::test_parana_tem_399_municipios`;
- `tests/test_oracle_contrato.py::test_ibge_lista_399_municipios_pr`.

Ambos continuam executando `municipios_pr()`. O mock de `src.ingestao.http_ibge.urllib.request.urlopen` fornece `BytesIO` com JSON sintético, incluindo os **399 códigos já existentes no catálogo local**, IDs em string e ordem inversa. Assim, decodificação, conversão para inteiro, contagem e ordenação reais continuam exercitadas. Nomes sintéticos não são nomes municipais oficiais. Os testes também verificam códigos/nomes resultantes, chamada única e URL esperada. `RECORTE=parana` é temporário e restaurado ao final. Não houve novos skips, xfail, dependências ou substituição de produção.

Antes da suíte, os dois direcionados passaram: **2 testes, saída 0, zero warnings, 0,83 s pytest**. Comando registrado:

~~~text
C:\Users\Georgia\Desktop\FisioMAPA_AT07_venv\Scripts\python.exe -X utf8 -B -m pytest tests/test_tratamento.py::test_parana_tem_399_municipios tests/test_oracle_contrato.py::test_ibge_lista_399_municipios_pr -q --tb=short -ra -p no:cacheprovider --basetemp C:\Users\Georgia\Desktop\FisioMAPA\logs\ibge-isolamento-mwl54b1o-8wf0e\targeted-pytest
~~~

A validação acrescentou uma guarda Python temporária por `sitecustomize.py`, apenas no diretório ignorado de logs e no ambiente dos processos. Prefixo histórico de `PYTHONPATH`: `C:\Users\Georgia\Desktop\FisioMAPA\logs\ibge-isolamento-mwl54b1o-8wf0e\guard`. A variável `FISIOMAPA_NETWORK_GUARD_LOG` apontou a `targeted-network` e depois `full-network`, sob a mesma pasta. O restante do `PYTHONPATH` foi preservado. Nenhum `sitecustomize` do virtualenv foi editado.

A guarda bloqueava resolução DNS, conexão e envio a destinos externos antes da operação, permitindo loopback necessário à infraestrutura ASGI/asyncio. O fonte integral e seu SHA-256 estão na [evidência Python](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt), seção 3. **Não é um componente versionado do runner do projeto.** Reproduzir a instrumentação exige prepará-la separadamente em diretório novo conforme essa evidência; o comando pytest sozinho não recria a guarda.

Os relatórios instrumentados registraram **zero tentativas externas e zero requisições externas realizadas**, nos direcionados e na suíte. A completa permitiu 13 eventos loopback. Esses relatórios abrangem os processos Python que carregaram a guarda; a conclusão também usa a inspeção dos pontos de I/O documentada antes da execução. Oracle, configuração e fontes externas eram substituídos nos testes; dados/modelos de teste usavam temporários.

A captura bruta original ficou em `logs/ibge-isolamento-mwl54b1o-8wf0e/full-python.capture.json`, SHA-256 `a902e3fd093a2dad42004baae55cb8fcb7401c8795de05acbf70faeb8060805f`. É artefato local ignorado, sem garantia de presença no clone; sua saída integral relevante foi preservada no TXT referenciado.

### Contratos HTTP FastAPI em memória

`tests/test_lote_b_erros.py` envia eventos ASGI à aplicação real, substituindo o produtor de dados e o driver. Não abre um servidor TCP nem conecta Oracle. Verifica:

| Situação | Contrato |
|---|---|
| Painel/consumidor com inconsistência | HTTP 503, `detail.codigo=dados_bloqueados` |
| Configuração, autenticação ou conexão reconhecida | HTTP 503, `detail.codigo=fonte_indisponivel` |
| Falha inesperada/driver desconhecido/programação | HTTP 500, `detail.codigo=erro_interno` |
| HTTP intencional | Preservação de status, detail e headers |
| Health e sucesso | HTTP 200, JSON e corpo esperado |

Os testes conferem MIME `application/json`, envelope `detail.codigo/mensagem`, ausência de marcador sensível na resposta/logs e ausência de acesso real. A seleção complementar original foi **96 testes + 35 subtestes, saída 0, 2,40 s pytest, sem avisos**, antes do isolamento IBGE:

~~~text
C:\Users\Georgia\Desktop\FisioMAPA_AT07_venv\Scripts\python.exe -X utf8 -B -m pytest tests/test_lote_b_erros.py tests/test_integracao_configuracao.py tests/test_api_integracao.py tests/test_painel_leitura.py -q --tb=short -p no:cacheprovider --basetemp C:\Users\Georgia\Desktop\FisioMAPA\logs\validacao-bc-mwl3sljr-ex82px\pytest
~~~

Esses testes integram a descoberta completa posterior; a seleção não é adicionada aos 577.

## Cliente HTTP Node

A [primeira consolidada](VALIDACAO_CONSOLIDADA_BC_2026-11-17.txt), seção D, registra **32 testes aprovados, zero falhas/cancelados/skips/todo, saída 0 e 234,7748 ms internos**, com Node **v26.13.1**, da raiz:

~~~shell
node --experimental-vm-modules --test tests/test_lote_b_frontend.mjs
~~~

O teste carrega o TypeScript real de `web/src/api.ts` em memória por `stripTypeScriptTypes` e `vm.SourceTextModule`, com `fetch` substituído. Confere MIME, JSON, estrutura segura para renderização, pares código/status de erro, mensagens locais, falhas de transporte e recuperação. Não renderiza o React, não acessa rede e não emite JavaScript em disco.

Foram preservados **dois `ExperimentalWarning`**, relativos a `stripTypeScriptTypes` e VM Modules. O resultado Python de zero warnings não se aplica à execução Node. Node/npm e as dependências web devem estar disponíveis; a compatibilidade desse teste com outras versões Node não foi demonstrada pela execução registrada.

## TypeScript e build Vite

Ambiente observado: TypeScript **7.0.2**, Vite **8.3.7**, React **19.3.1**, Node **v26.13.1**. Ambos os comandos de TypeScript retornaram **0**, sem stdout/stderr, a partir de `web/`:

~~~text
node ./node_modules/typescript/bin/tsc --project tsconfig.app.json --noEmit --incremental --tsBuildInfoFile node_modules/.tmp/validacao-bc-mwl3sljr-ex82px/app.tsbuildinfo
node ./node_modules/typescript/bin/tsc --project tsconfig.node.json --noEmit --incremental --tsBuildInfoFile node_modules/.tmp/validacao-bc-mwl3sljr-ex82px/node.tsbuildinfo
~~~

O build registrado usou `node --input-type=module` em `web/`, com o seguinte stdin:

~~~javascript
import { build } from 'vite'
import { resolve } from 'node:path'
process.env.VITE_API_URL = ''
const temp = resolve('node_modules/.tmp/validacao-bc-mwl3sljr-ex82px')
await build({ configFile:'vite.config.ts',configLoader:'runner',envDir:false,cacheDir:resolve(temp,'vite-cache'),build:{outDir:resolve(temp,'dist'),emptyOutDir:false} })
~~~

Saída **0**, **65 módulos**, conclusão Vite em **269 ms**, sem stderr. `envDir:false` impediu leitura de `.env`; `VITE_API_URL` vazio permitiu mesma origem para o servidor simulado. Caches, saídas e informações incrementais foram direcionados a pasta nova ignorada, preservando `web/dist` e caches anteriores. Para repetir o isolamento, são necessários destinos novos, sem reaproveitar o identificador histórico.

O comando usual de produto, `npm run build`, existe em [web/package.json](../web/package.json) e executa `tsc -b && vite build`. Ele não equivale aos comandos isolados dessa evidência e pode usar a configuração normal de ambiente/saída. Compilar/buildar não demonstra integração Oracle nem comportamento da interface.

## Frontend no Edge/CDP

A [consolidada histórica](VALIDACAO_CONSOLIDADA_BC_2026-11-17.txt), seção E e capturas integrais, documenta Edge headless **157.0.4341.60**, Node WebSocket e Chrome DevTools Protocol (CDP), usando o build real isolado. A tentativa 4 passou: **saída Node 0**, 7,157 s no harness e 9,254 s no capturador, sete respostas API simuladas, nenhuma exceção runtime da aplicação ou requisição API inesperada.

| Identificação preservada | Cenário aprovado |
|---|---|
| 1 | Carga inicial bem-sucedida com board sintético |
| 2 | Reconhecimento de HTTP 503 após atualização |
| 3 | Aviso de erro visível, com mensagem segura |
| 4 | Preservação dos dados anteriores após falha |
| 5 | Preservação da busca, mesorregião, faixa e prioridades |
| 6 | Nova tentativa bem-sucedida, com atualização e filtros preservados |
| 7 | Remoção do aviso após recuperação |
| 8 | Sucesso antigo recebido por último não sobrescreve o mais recente |
| 8b | Erro antigo após sucesso atual não reabre aviso nem muda dados/filtros |

São **nove cenários**, embora a numeração histórica termine em 8b. O servidor estático/mock ouviu apenas `127.0.0.1`; nenhuma FastAPI foi iniciada. Dados e erros eram sintéticos, sem Oracle. CSP e CDP restringiram a origem local; fontes Google e tiles externos foram bloqueados. Os argumentos de browser e o código enviado ao stdin estão preservados na evidência.

Comando histórico do capturador, na raiz, recebendo o harness pelo stdin:

~~~text
node --input-type=module - C:\Users\Georgia\Desktop\FisioMAPA\web\node_modules\.tmp\validacao-bc-mwl3sljr-ex82px\dist
~~~

**Não existe um script Edge/CDP versionado que torne esse comando autossuficiente.** O harness temporário foi fornecido em memória; perfis, portas e build eram exclusivos da rodada. Reproduzir exige reconstruir esse procedimento a partir do código preservado na evidência, com novo build/perfil/diretórios, Node compatível e Edge já disponível. Não se deve apresentar `scripts/evidencias/capturar_dashboard.py` como o runner desses nove cenários: ele pertence à homologação diferente de 15/11, com Playwright e Oracle real.

As tentativas anteriores continuam registradas: timeout de infraestrutura antes dos asserts; seletor corrompido no transporte de encoding; `EBUSY` na leitura do arquivo de porta. Uma solicitação escalada interrompida antes de executar não criou perfil/resultado. Não foram omitidos os diagnósticos de stderr do Edge. A execução aprovada teve `runtimeErrors=[]`; isso não transforma todo diagnóstico do browser em ausência de mensagens.

O encerramento do servidor e a recusa de conexão nas sete portas exclusivas foram comprovados no registro; o código de saída do processo filho Edge permaneceu `null`, sem receber zero artificial. A evidência cobre esse Edge headless com dados simulados, sem outros browsers, dispositivos móveis, acessibilidade formal, carga ou implantação em produção.

## Limites e nova reprodução

Os resultados sustentam os contratos e cenários efetivamente executados. Não certificam disponibilidade Oracle, atualização oficial do IBGE/DATASUS, credenciais, qualidade clínica, acurácia prospectiva, treinamento operacional, deploy ou segurança integral. Os dados/modelos de produção e arquivos de credenciais foram preservados. Testes sintéticos de modelos não constituem nova rodada operacional.

Para uma nova execução, use o código local correspondente e um ambiente preparado; confira os hashes e a origem da evidência que pretende reproduzir, preserve artefatos anteriores, escolha temporários novos e registre comando, versões, stdout/stderr, saída real e tempos. Um comando sem a instrumentação histórica não deve ser descrito como se tivesse seus controles adicionais. Nenhuma nova execução foi necessária para a reorganização documental.

## Resultados históricos e atribuição das execuções

**AT-07 histórica (16/11/2026), informada pela responsável:** suíte completa executada no ambiente `FisioMAPA_AT07_venv`, com `python -m pytest tests/ -q --tb=short`: **535 testes aprovados, 715 subtestes aprovados, quatro avisos de compatibilidade com pandas, nenhuma falha e duração de 35,47 segundos**. A saída correspondente não foi localizada nas evidências disponíveis; este registro preserva o resultado comunicado, sem declarar conferência independente do log ou nova execução na revisão documental anterior. Quantidades coletadas e ignoradas não foram informadas e não são inferidas desses totais.

Os registros históricos abaixo são separados da AT-07 informada e da conclusão registrada em 17/11. Testes coletados, aprovados, ignorados, subtestes e verificações integradas têm significados distintos; seus totais não são somados nem utilizados para explicar divergências sem evidência.

| Registro histórico | Data, ambiente e escopo comprovados ou declarados | Coleta e resultados |
|---|---|---|
| [Saída de pytest da dashboard](../assets/evidencias_dashboard/pytest.txt) | 15/11/2026, 19:36:44 (America/Sao_Paulo), `17da34f` com alterações locais. Execução encerrada em 100%; comando, seleção de suítes e ambiente Python não registrados no log | Quantidade coletada não explicitada; **448 aprovados, 6 ignorados, 717 subtestes aprovados**, 4 avisos, 73,07 s. Não comprova isoladamente o escopo da suíte completa |
| Declaração do README anterior à reorganização; a [auditoria de alinhamento, seção 10](AUDITORIA_PIPELINE_GS_2026_2.md#10-atualização-de-15112026--alinhamento-eda--oracle--dashboard) também relata 458/6 | O README anterior à reorganização declarava, em 15/11/2026, bateria completa na raiz com `python -m pytest -q`, Python 3.12.10, sem Oracle real; horário não registrado | Esse README declarava **464 coletados, 458 aprovados, 6 ignorados**, nenhuma falha, 47,02 s. A saída correspondente não foi localizada; escopo completo e contagens não foram reconfirmados. A auditoria não registra todos esses metadados |
| Referência a 422 testes e 710 subtestes de auditoria anterior | Registro referido pela responsável nesta revisão; data, ambiente e escopo completo/parcial não comprovados nas evidências consultadas | **422 testes e 710 subtestes**, sem saída localizada para distinguir coletados, aprovados e ignorados. Não equivale aos 717 subtestes do log acima |

Os resultados 448/6 e 458/6 ficam separados. As evidências disponíveis não permitem confirmar se são duas execuções distintas, ainda que ambos os registros apontem 15/11/2026; tampouco permitem presumir que uma contagem esteja errada. Os subtestes não são somados aos testes aprovados. A homologação API/UI da [homologação histórica](EXECUCAO_E_REPRODUCAO.md#22-evidências-da-dashboard), às 20:36:16, é outra evidência: **19 verificações, 19 aprovadas e nenhuma falha**, em Windows 10, Python 3.12.10 e Node 24.13.1, conforme [resultados.json](../assets/evidencias_dashboard/resultados.json). A menção histórica a 18/18 na auditoria é preservada naquele documento; o JSON comprova 19/19 para a sessão identificada. Nenhum desses totais é atribuído automaticamente à reprodução independente AT-07.

A **auditoria de pipeline de 14/11/2026** registrou **180 testes locais aprovados em dez suítes**, sem Oracle, rede, treinamento ou execução dos notebooks. Foi uma execução dirigida, não uma descoberta completa da suíte; o [fechamento](evidencias_auditoria_gs_2026_2/fechamento.json) identifica a base `93b4e22` e America/Bahia, mas não documenta a versão Python. Esse total permanece como registro histórico, separado das demais execuções.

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

Os comandos, as saídas e os limites dessa execução de 14/11 constam no [índice documental](#índice-documental-e-evidências-de-auditoria). Contagens de testes de outros lotes não são somadas àquele total histórico.

| Tipo de evidência | O que sustenta |
|---|---|
| Verificação estática | Sintaxe, estrutura, caminhos, hashes e conteúdo documental; não demonstra interação |
| Testes locais/unitários | Contratos de software e casos controlados, com banco falso quando necessário |
| Avaliação acadêmica dos modelos | Erros retrospectivos nas coortes e períodos descritos em [resultados e metodologia](RESULTADOS_E_METODOLOGIA.md) |
| Homologação integrada | Comportamento da aplicação, API/React e banco: evidência histórica local de 15/11/2026 na [homologação histórica](EXECUCAO_E_REPRODUCAO.md#22-evidências-da-dashboard) (19 verificações aprovadas). Publicação ainda pendente |

A verificação estática anterior abrangeu 75 arquivos Python e 48 células Python dos notebooks, sem executá-los. A EDA preserva 58 outputs e oito PNG; a LSTM, 92 outputs. Os relatórios documentais do índice registram a conferência das referências, sem renovar as métricas.

Para uma futura conferência dirigida, no ambiente EDA, comandos existentes incluem:

~~~powershell
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
python -B -X utf8 -m unittest discover -s tests -p test_suficiencia_eda.py -v
~~~

Esses dois comandos conferem a qualidade do CSV e a suficiência da EDA. A qualidade espera os bytes CRLF do arquivo versionado. Parte dos testes históricos lê evidências locais que não acompanham o clone.

## Índice documental e evidências de auditoria

Este índice conserva a navegação documental anteriormente reunida no README. Os arquivos rastreados acompanham o clone; as evidências locais novas somente passam a integrá-lo quando forem versionadas. Datas, versões e resultados pertencem aos respectivos registros; auditorias históricas e verificações locais não substituem resultados científicos nem homologação integrada.

| Arquivo ou documento | Finalidade | Evidência ou informação disponível |
|---|---|---|
| [Auditoria da pipeline](AUDITORIA_PIPELINE_GS_2026_2.md) | Diagnóstico técnico de 14/11/2026 | Contratos entre etapas, persistência separada, reprodução e limites da auditoria. |
| [Auditoria consolidada dos dados](AUDITORIA_CONSOLIDADA_DADOS.md) | Histórico dos lotes de dados e avaliação acadêmica | Coortes, QD-01, diferenças CSV/Oracle, resultados preservados e pendências de cada fechamento. |
| [Auditoria de Machine Learning — Bloco 3B](AUDITORIA_ML_BLOCO3B.md) | Histórico metodológico da trilha operacional | Separação temporal, normalização, identidade dos modelos e distinção entre avaliação e previsão; não substitui o experimento acadêmico. |
| [Auditoria do índice — Bloco 3C](AUDITORIA_INDICE_BLOCO3C.md) | Histórico da validação do indicador experimental | Fórmula, denominadores, ausências e limites de interpretação; não certifica necessidade assistencial. |
| [Relatório DOC-01](RELATORIO_DOC_01.md) | Histórico da consolidação documental | Conferências de resultados e reprodução que fundamentaram o README candidato daquela etapa. |
| [Relatório DOC-02](RELATORIO_DOC_02.md) | Histórico da promoção do README | Substituição controlada do documento principal, verificações locais e referências históricas preservadas. |
| [Relatório DOC-03](RELATORIO_DOC_03.md) | Histórico da revisão editorial | Organização da apresentação, preservação técnica e reservas da dashboard. |
| [Contrato de dados e interpretação](CONTRATO_DADOS_E_INTERPRETACAO.md) | Definições e proposta de rastreabilidade | Unidades, períodos, denominadores, índice relativo e contrato mínimo de linhagem; não comprova vínculo dos modelos legados. |
| [Guia de interpretação para o gestor](GUIA_INTERPRETACAO_GESTOR.md) | Orientação de leitura e investigação | Encaminhamentos documentais e distinções entre produção, disponibilidade de dados e necessidade clínica. |
| [Registro de melhorias](REGISTRO_MELHORIAS_GEORGIA.md) | Histórico de implementação e validação | Decisões, alterações e testes registrados nos respectivos lotes, sem renovar os resultados. |
| [Acompanhamento da entrega](ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Acompanhamento acadêmico de manutenção contínua, com registros datados preservados | Preserva pendências de cada etapa e a correção CSV integrada à main; os estados técnicos posteriores e os controles ainda sem comprovação estão separados no [estado atual da entrega](../README.md#histórico-e-situação-da-entrega). |
| [Manifesto de qualidade](../data/qualidade_datasus/manifesto_qualidade.json) | Identidade e regras da camada CSV | Hashes de fonte, derivado e script; contagens, critérios de qualidade e seleção dos 197 municípios. |
| [verificacoes.json](evidencias_auditoria_gs_2026_2/verificacoes.json) | Verificações locais da auditoria de 14/11 | Comandos/resultados de testes, sintaxe, hashes e diagnóstico CRLF/LF daquela versão; sem Oracle, rede ou treinamento. |
| [fechamento.json](evidencias_auditoria_gs_2026_2/fechamento.json) | Fechamento histórico da auditoria | Total de 180 testes, preservação de arquivos e índice, hashes de artefatos na data do registro. |
| [reproducao_links.json](evidencias_auditoria_gs_2026_2/reproducao_links.json) | Inventário histórico de dependências e links | Distingue caminhos presentes no Git e evidências apenas locais; registra o impedimento de bytes existente naquele momento. |
| [Validação estrutural dos notebooks](evidencias_auditoria_gs_2026_2/notebooks/validacao.json) | Verificação local sem executar células | Estrutura, sintaxe, outputs, hashes do manifesto e limitações dos widgets; não certifica interação ou novo desempenho. |
| [Relatório da correção do CSV](RELATORIO_CORRECAO_CSV_ACADEMICO.md) | Integridade e reprodução do arquivo acadêmico | Regra de atributos, hashes, igualdade tabular e ensaios de checkout; correção incorporada à main pelo PR #3. |
| [Consolidação e higiene DOC-05](RELATORIO_DOC_05.md) | Histórico da revisão editorial e preparação do conjunto de arquivos | Inventário de higiene, atribuições históricas preservadas e estado das worktrees antes do PR #3, com atualização posterior da integração. |

O relatório da correção do CSV e a consolidação DOC-05 estão versionados na `main` desde a integração do PR #3, no commit `70d93f0`. Arquivos ignorados em `logs/` não são destinos deste índice.
