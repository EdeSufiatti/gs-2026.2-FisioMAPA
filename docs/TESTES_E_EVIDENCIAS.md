# Testes e evidências — FisioMAPA

Complemento operacional do [README](../README.md), atualizado em 17/11/2026 por consulta das evidências existentes. Nenhum comando desta página foi executado novamente na revisão documental. Testes, subtestes, cenários de navegador e verificações de compilação possuem unidades diferentes e não são somados.

## Evidências prioritárias e conclusão atual

| Registro preservado | Classificação e alcance |
|---|---|
| Primeira validação consolidada B/C, 17/11/2026 (registro histórico disponível no Git) | **INCONCLUSIVA** quanto ao conjunto: não iniciou a suíte Python completa porque dois testes ainda chamavam o IBGE real. Contém os resultados complementares Python, Node, TypeScript, Vite, ASGI e Edge/CDP efetivamente obtidos |
| [Conclusão Python após isolamento IBGE, 17/11/2026](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) | **APROVADA no escopo local B/C**, apoiada na suíte completa posterior e nas verificações anteriores preservadas. Não é validação de Oracle/IBGE reais |

Os registros originais continuam recuperáveis no histórico Git. A conclusão posterior supre a execução completa anteriormente pendente. O resultado consolidado foi integrado à `main` no PR #6. Versões e históricos anteriores permanecem acessíveis via Git.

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

A primeira consolidada (registro histórico disponível no Git), seção D, registra **32 testes aprovados, zero falhas/cancelados/skips/todo, saída 0 e 234,7748 ms internos**, com Node **v26.13.1**, da raiz:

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

A consolidada histórica (registro histórico disponível no Git), seção E e capturas integrais, documenta Edge headless **157.0.4341.60**, Node WebSocket e Chrome DevTools Protocol (CDP), usando o build real isolado. A tentativa 4 passou: **saída Node 0**, 7,157 s no harness e 9,254 s no capturador, sete respostas API simuladas, nenhuma exceção runtime da aplicação ou requisição API inesperada.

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

## Rastreabilidade essencial

Os comandos de reprodução, dados e limites científicos estão em [execução e reprodução](EXECUCAO_E_REPRODUCAO.md), [resultados e metodologia](RESULTADOS_E_METODOLOGIA.md), no [README](../README.md), nos testes automatizados e na evidência Python final versionada. A homologação da dashboard de 15/11 está em [resultados.json](../assets/evidencias_dashboard/resultados.json). Relatórios intermediários, logs antigos e manifestos de auditoria foram retirados da árvore atual; permanecem recuperáveis pelo histórico Git.
