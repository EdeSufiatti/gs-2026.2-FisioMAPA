# Correção do CSV acadêmico — CRLF/LF e reprodutibilidade

Data dos ensaios: **15/11/2026**. **Situação atual: correção incorporada à `main` pelo PR #3, commit `70d93f0`.** A preparação e os ensaios descritos abaixo ocorreram antes dessa integração, sem commit, push, Pull Request ou merge naqueles lotes.

*O diagnóstico e os complementos DOC-04/DOC-05 preservam os estados anteriores ao PR #3, incluindo hashes, evidências e capturas do índice normal. As referências a HEAD/main nesses registros pertencem às versões indicadas, não ao estado atual da main.*

## Resultado e localização

A incompatibilidade de bytes foi corrigida e **incorporada à `main` pelo [PR #3](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/3), no commit `70d93f01930e1f45e6e96408633e237581ecdcf3`**. A preparação ocorreu na branch técnica `fix/csv-academico-bytes`, na worktree `logs/worktrees/csv-academico/`, criada a partir de `main@eda82936a042959db7c9e45f8f7a2d90bf994304` (merge do PR #2). Foram preservados os bytes CRLF correspondentes ao manifesto, sem alterar valores tabulares, ausências ou métricas.

O blob da correção e seus checkouts passaram nos validadores nos ensaios anteriores. **A main agora versiona o CSV CRLF e a exceção de atributos; o blob no commit `70d93f0` tem 720.910 bytes e o SHA-256 esperado pelo manifesto.** Esta atualização conferiu o Git e os bytes sem repetir os validadores. Não se declara reprodução integral da EDA ou do treinamento.

## Diagnóstico anterior à edição

| Verificação | Resultado |
|---|---|
| Branch do diretório original | `docs/revisao-arquitetura-fisiomapa`, HEAD `e8c6bda3587f971276e248cb390fafe11dae6c3d`; não estava na main |
| Estado original | Uma modificação local pendente, exclusivamente no CSV acadêmico; índice sem alterações preparadas |
| main e origin/main | Referências locais iguais em `eda82936a042959db7c9e45f8f7a2d90bf994304`; nenhuma consulta remota |
| Árvores da branch original e da main | Iguais, apesar dos HEADs diferentes |
| Regra de atributos anterior | `* text=auto eol=lf`; PNG/JPG binários; sem exceção para a fonte |
| Configuração aplicável | `core.autocrlf=true` na configuração de sistema; a regra explícita de atributos impunha LF |
| Atributos efetivos anteriores | `text: auto`, `eol: lf`; nenhum atributo adicional aplicável encontrado |
| Conteúdo Git | HEAD original, índice e main continham os mesmos bytes LF |
| Comparação binária | Substituir apenas CRLF por LF na cópia original produz exatamente o blob Git anterior |
| Comparação tabular | Todas as células textuais e sua ordem são iguais entre cópia original, HEAD e main |
| Controle negativo | Worktree recém-criada com CSV LF: validador de qualidade encerrou com código 1, “Fonte divergente: tamanho ou SHA-256 diferente da referência.” |

Não foi presumida equivalência dos dados. A comparação binária e a leitura com `csv.DictReader`, UTF-8 com BOM e separador `;`, comprovaram a diferença exclusivamente nos terminadores de linha.

## Solução restrita

Acrescentada ao final de [.gitattributes](../.gitattributes), depois da política global:

~~~gitattributes
# Fonte academica identificada por SHA-256: preservar bytes originais CRLF.
data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv -text !eol
~~~

`-text` desativa a normalização desse arquivo; `!eol` retira a orientação LF herdada. O resultado efetivo, inclusive no índice temporário, foi `text: unset` e `eol: unspecified`. A política dos demais arquivos não foi alterada.

O arquivo local autorizado foi copiado **em modo binário** para a worktree técnica. A origem foi conferida antes e depois e não foi sobrescrita. Não houve reconstrução por serialização CSV, conversão de campos, preenchimento de ausências ou normalização de outros arquivos CSV.

Alterar somente os atributos manteria o blob antigo incorreto. Por isso, a correção incorporada à main contém também o CSV CRLF correto. Manifesto, derivado, scripts e notebooks já referenciavam esses bytes e não precisaram de alteração.

## Integridade comprovada

| Representação | Bytes | Terminadores | SHA-256 |
|---|---:|---|---|
| Cópia original preservada | 720.910 | 14.293 CRLF | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |
| Blob LF histórico, em main@eda8293 antes do PR #3 | 706.617 | 14.293 LF | `7754032ef6f02b4b1f6cd1f560ee19094c3257ea57c67e752c3696ed132d4dd8` |
| Blob CRLF recuperado por Git e incorporado no PR #3 | 720.910 | 14.293 CRLF | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |
| Checkouts do candidato, nas três configurações | 720.910 | 14.293 CRLF | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |

A diferença anterior era exatamente **14.293 bytes**, um CR por linha, incluindo o cabeçalho. O candidato não contém CR ou LF isolados; o BOM original foi preservado.

- Registros: **14.292**; municípios: **397**; competências: **36**, de setembro/2023 a agosto/2026.
- Quantidades ausentes: **3.634**; zeros numéricos observados: **0**; positivos: **10.658**.
- Elegíveis pelo protocolo existente: **197**. Os valores e critérios de seleção não foram modificados.
- Igualdade tabular: todas as seis colunas originais, campos vazios e ordem das linhas preservados.
- Manifesto: fonte e derivado compatíveis; o manifesto reconstruído em memória foi semanticamente idêntico ao arquivo existente, inclusive resultados e hash do script.
- Derivado permanece LF, SHA-256 `bfc8deec8241f2736a6ef6b74752597de1aef894a16d44da3f55476bae557c60`; manifesto e seus bytes não foram regravados.

OID Git do blob CSV candidato: `a8aee1ae29ac942d48219c686fb681ae0eb71cea`. Árvore do ensaio técnico com os dois arquivos de correção: `5893e4b888c544d7935c154660842f1fe47a6f3e`. Esses objetos pertencem ao armazenamento temporário do ensaio, não a um novo commit da branch.

## Checkout isolado, sem commit

O ensaio utilizou `GIT_INDEX_FILE` exclusivo e `GIT_OBJECT_DIRECTORY` temporário, com leitura dos objetos existentes por `GIT_ALTERNATE_OBJECT_DIRECTORIES`. As variáveis foram fornecidas somente aos subprocessos; nenhuma configuração global foi gravada.

Procedimento executado:

1. Inicializar o índice temporário com `git read-tree HEAD`.
2. Preparar os caminhos explícitos do candidato com `git add` **somente nesse índice temporário**.
3. Conferir a lista de diferenças e os atributos com `git check-attr --cached`.
4. Obter o blob por `git show :caminho` em captura binária e a árvore por `git write-tree`.
5. Materializar a árvore com `git checkout-index --all --prefix=...` em três diretórios vazios, usando `core.autocrlf=false`, `true` e `input`.
6. Comparar cada arquivo materializado com os bytes da árvore candidata e executar os validadores nesses diretórios, com o contexto Git explícito e sem arquivos locais extras.

Não foi executada clonagem remota nem criado commit temporário. O ensaio técnico comparou integralmente os **162 arquivos** da árvore; o candidato final acrescenta este relatório. O índice normal da worktree e o índice do diretório original permanecem intactos.

## Testes executados

Ambiente existente: **Python 3.14.4 e nbformat 5.10.4**. Nenhuma biblioteca foi instalada, atualizada ou removida.

| Verificação | Worktree corrigida | Checkout false | Checkout true | Checkout input |
|---|---|---|---|---|
| Qualidade, modo somente validação | Aprovada | Aprovada | Aprovada | Aprovada |
| Estrutura e entrega dos notebooks | Aprovada | Aprovada | Aprovada | Aprovada |
| Hashes de fonte, derivado e script contra manifesto | Aprovados | Aprovados | Aprovados | Aprovados |
| SHA-256 e igualdade dos bytes recuperados | Aprovados | Aprovados | Aprovados | Aprovados |
| Testes unitários de qualidade | 14/14 | Não repetidos | 14/14 | Não repetidos |
| Células de notebook executadas | 0 | 0 | 0 | 0 |

Comandos dos validadores:

~~~powershell
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
~~~

O validador de entrega também recebeu `--referencia` apontando para o diretório original, somente para comparação. Os dois notebooks permaneceram byte a byte iguais; foram conferidas estrutura JSON/nbformat, sintaxe das **15 células Python da EDA e 33 da LSTM**, códigos, outputs, contadores e metadados. Isso não testa interação dos widgets.

Os 14 testes incluem identidade da fonte, dimensões, campos/ordem, distinção ausência/zero/positivo, rejeição de inconsistências, seleção, geração em diretórios temporários, recusa de sobrescrita e CLI sem escrita. As saídas históricas não foram substituídas.

O diff do CSV passa na comparação que ignora apenas terminadores. A conferência de whitespace usa `git -c core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol diff --check`, reconhecendo CRLF intencional sem mudar configuração permanente.

Evidências locais ignoradas pelo Git: `logs/verificar_correcao_csv_academico.py` e `logs/correcao_csv_20261115_g2bq7db_/`, relativos à worktree técnica. Incluem `resultado.json`, saídas de ambos os validadores, testes, índices/objetos temporários e os três checkouts. O ensaio final gera outro diretório exclusivo com o mesmo prefixo. Os resultados essenciais estão transcritos neste relatório; esses arquivos locais não são necessários à execução dos validadores do projeto.

## Arquivos da correção

| Arquivo | Alteração |
|---|---|
| [.gitattributes](../.gitattributes) | Exceção exata para preservar os bytes da fonte |
| [CSV acadêmico](../data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv) | Restauração CRLF na cópia candidata, sem alteração tabular |
| [README](../README.md) | Apenas integridade, reprodução e limitação diretamente afetadas pela correção |
| [Acompanhamento](ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Registro da correção CRLF/LF validada e incorporada à main pelo PR #3 |
| RELATORIO_CORRECAO_CSV_ACADEMICO.md | Este registro técnico |

Nenhuma alteração em código operacional, notebooks, manifesto, CSV derivado, modelos, resultados, requirements, .gitignore, React, FastAPI, Oracle, infraestrutura ou relatórios históricos. As seções 8.1–8.3 do README continuam integralmente preservadas.

## Pendências e limites remanescentes

A correção técnica de bytes e a regra de atributos **já integram o histórico da main desde o PR #3, commit `70d93f0`**. A pendência de incorporação ao Git está encerrada. Os estados anteriores da branch técnica, do índice e do diretório original permanecem documentados no diagnóstico e nos complementos históricos abaixo.

Não foram resolvidas conciliação CSV/Oracle, validação da fonte antecedente, adequação de agosto/2026, ambientes independentes, pesos/scalers históricos, estado dos widgets, publicação conjunta por rodada ou homologação da dashboard/AWS. Essas questões não decorrem da regra de fim de linha.

Nos ensaios e nesta atualização documental não houve EDA completa, execução de células, treinamento, inferência, pipeline, Oracle, rede, comandos AWS, deploy ou descarte de alterações. Commit, PR e merge da correção ocorreram posteriormente aos ensaios, na integração aqui registrada; não foram executados por esta revisão documental.

## Revisão DOC-04 — fundamentação, rastreabilidade e conferência final

**Data: 15/11/2026, antes do PR #3.** Complemento documental e de verificação estática, executado somente na worktree técnica existente. O relato anterior registra o fechamento do ensaio original; as afirmações de índice normal inalterado e ausência de staging pertencem àquele momento. As capturas abaixo são históricas; a correção foi posteriormente incorporada à main no commit `70d93f0`.

### Estado efetivamente conferido no DOC-04

- Branch: `fix/csv-academico-bytes`; worktree: `logs/worktrees/csv-academico/`.
- No fechamento do DOC-04, HEAD, main e origin/main permaneciam em `eda82936a042959db7c9e45f8f7a2d90bf994304`, conforme referências locais; sem fetch ou publicação naquele lote.
- O índice normal **já continha .gitattributes e o CSV preparados antes do DOC-04**. Essa preparação foi preservada; não houve git add, reset, alteração de atributos ou regravação do CSV neste lote.
- SHA-256 do índice normal na abertura e no encerramento: `c18d1c967f90fee9bb5a4001d16b2751725d4c934982f007b49e8942a1c1f51e`, preservado integralmente.
- CSV no índice e na worktree: **720.910 bytes, 14.293 CRLF e SHA-256 `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`**. Os atributos efetivos e os do índice informam `text: unset` e `eol: unspecified`.
- A comparação tabular confirmou 14.292 registros, 397 municípios, 36 competências e 3.634 ausências. Índice e worktree coincidem; contra HEAD, a diferença é exclusivamente CRLF/LF. O manifesto conserva os mesmos hashes e os 197 elegíveis.
- Naquele fechamento, HEAD/main ainda continham o blob LF anterior, com 706.617 bytes; a preparação no índice não equivalia à integração. Esse impedimento foi resolvido posteriormente pelo PR #3, com o CSV CRLF incorporado à main.

### Evidências anteriores reaproveitadas

Foram lidos os arquivos `resultado.json`, `quality_false/true/input.json`, `notebooks_false/true/input.json` e `quality_unittest.txt` dos dois diretórios de ensaio identificados neste relatório. Os registros confirmam os dois validadores aprovados, 14 testes aprovados e checkouts com `autocrlf=false`, `true` e `input`, com zero células executadas.

Os oito insumos técnicos — atributos, fonte, derivado, manifesto, script de qualidade, validador de entrega e dois notebooks — permanecem byte a byte iguais aos utilizados nos três checkouts. Não há diferenças de notebooks ou modelos contra HEAD. O hash do script confere com o manifesto. Por isso, **não foram repetidos os testes, os validadores ou os checkouts** no DOC-04.

As árvores anteriores identificam os ensaios anteriores ao DOC-04; não representam o novo conteúdo documental. Os links e a preservação do conteúdo deste lote são conferidos separadamente, por inspeção estática.

### Fundamentação normativa e alcance

Na seção 1 do README foi acrescentado um parágrafo com referências oficiais, preservando literalmente a pergunta orientadora já atualizada:

- [Lei nº 8.080/1990, Presidência da República](https://www.planalto.gov.br/ccivil_03/leis/l8080.htm): art. 7º, II, VII e IX, “b”, relativos à integralidade, epidemiologia na orientação de prioridades e regionalização.
- [PNPS — Anexo I da Portaria de Consolidação nº 2/2017](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2017/prc0002_03_10_2017.html): arts. 4º, VIII e IX; 5º, II; e 9º, I. A conferência utilizou também a [publicação oficial do Ministério da Saúde em PDF](https://bvsms.saude.gov.br/bvs/publicacoes/politica_nacional_promocao_saude.pdf), que reproduz o Anexo I e identifica a origem na Portaria GM/MS nº 2.446/2014. A página HTML apresentou timeout na consulta; não se declara acesso remoto estável a ela.

A relação normativa contextualiza a pertinência do apoio informacional. Não transforma produção administrativa em medida epidemiológica, comprovação de acesso/equidade/integralidade ou recomendação automática de política pública.

### Índice de rastreabilidade

A seção **12.1 — Rastreabilidade documental e evidências de auditoria** contém 16 links diretos para arquivos rastreados: as duas auditorias gerais, as auditorias ML/índice dos blocos 3B/3C, DOC-01/02/03, contrato, guia, registro de melhorias, acompanhamento, manifesto e os quatro JSON de evidências selecionados. A primeira coluna de cada linha é um link Markdown relativo; existência, capitalização, rastreamento e destino são conferidos localmente. Não foram criados links para logs, backups ou outros arquivos ignorados.

Dos 15 arquivos indicados para consideração, 14 entraram na tabela do DOC-04. **Naquele fechamento, este relatório de correção ainda era arquivo novo, não rastreado**; sua referência preexistente na seção 6.2 foi preservada, mas ele foi excluído da tabela nova para respeitar a restrição a arquivos disponíveis no histórico Git. O relatório foi incluído no conjunto e no índice documental no DOC-05 e incorporado à main pelo PR #3. Nenhum arquivo foi adicionado ao índice pelo DOC-04.

Também foram examinados o histórico de integração e o documento de evoluções; suas referências já existentes nas seções 15 e 14 foram mantidas, evitando duplicação na tabela. As descrições distinguem auditorias históricas, verificações locais e resultados acadêmicos.

### Escopo e fechamento do DOC-04

Arquivos editados neste lote: **README.md**, **docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md** e **docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md**. Atributos e CSV já preparados foram apenas conferidos. Os demais documentos do índice não foram modificados.

Ao encerrar o DOC-04, o candidato completo tinha cinco arquivos pendentes: dois técnicos preparados no índice, README e acompanhamento com alterações locais e este relatório novo. A revisão do diff daquele lote distinguia essas alterações anteriores das três edições documentais do DOC-04; esse estado antecede a integração do PR #3.

Permanecem intactos resultados, métricas, coortes, backtesting, arquitetura, instruções de reprodução, evolução/AWS, limitações e reservas 8.1–8.3. O estado da seção 6.2 e do acompanhamento foi ajustado para registrar a preparação anterior no índice, sem declarar resolução na main.

A conferência final aprovou os hashes e o escopo: dos 163 arquivos inventariados na abertura, 160 permanecem com os mesmos bytes; somente os três documentos autorizados foram editados. O índice normal, o CSV e os atributos preparados foram preservados. As tabelas originais, os comandos, a pergunta orientadora e as seções protegidas do README permanecem iguais.

Foram conferidos 93 links locais no README, 11 no acompanhamento e cinco neste relatório, sem destinos ou âncoras ausentes. As 16 entradas novas são links relativos diretos para arquivos rastreados, existentes e não ignorados, com capitalização conferida. As 26 tabelas do README, três do acompanhamento e quatro do relatório têm estrutura consistente. A validação local não declara disponibilidade atual no GitHub privado; a ressalva de timeout do HTML da PNPS permanece registrada acima.

Estado final preservado do Git no DOC-04, antes do PR #3:

~~~text
M  .gitattributes
 M README.md
M  data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
 M docs/ACOMPANHAMENTO_ENTREGA_GS_2026_2.md
?? docs/RELATORIO_CORRECAO_CSV_ACADEMICO.md
~~~

O diff contra HEAD contém quatro arquivos rastreados alterados, mais este relatório novo fora do índice. O volume de linhas do CSV corresponde somente à restauração CRLF já existente, não a mudanças tabulares. O diff do DOC-04, comparado ao início deste lote, restringe-se aos três documentos. `git diff --check HEAD` passou com `cr-at-eol` fornecido apenas ao comando, para reconhecer os CRLF intencionais.

A única consulta externa deste lote foi a das fontes normativas oficiais; não houve teste de rede da aplicação, Oracle, treinamento, execução de notebooks, implantação, instalação, commit, push, Pull Request ou merge.

## Complemento DOC-05 — conjunto preparado para revisão

Referência: 15/11/2026, antes do PR #3. Este complemento não modifica os registros dos ensaios anteriores. No DOC-05, o relatório passou a integrar o conjunto selecionado para versionamento e o índice documental da seção 12.1 do README; as referências anteriores a arquivo não rastreado descrevem o estado daqueles fechamentos. Sua integração à main ocorreu posteriormente pelo PR #3.

Foi corrigida uma referência textual de evidência que combinava indevidamente `logs/` com um caminho absoluto do Windows; o endereço agora é relativo à worktree. Os arquivos de evidência, seus resultados e os identificadores dos objetos Git não foram alterados.

O CSV e a regra específica de atributos mantiveram no DOC-05 os mesmos bytes e blobs já preparados anteriormente. O SHA-256 esperado permanece `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`, sem regravação do CSV, alteração do manifesto, repetição de validadores ou novos testes científicos naquele lote. A preparação documental não incorporou a correção à main naquele momento; a integração foi concluída pelo PR #3, no commit `70d93f0`.

A revisão editorial, a análise de atribuições históricas, a higiene do repositório e o impedimento de sincronização direta do README existente à época estão no [relatório DOC-05](RELATORIO_DOC_05.md). O README da raiz foi preservado naquele lote; sua versão consolidada foi posteriormente incorporada à main pela integração Git do PR #3.
