# FisioMAPA — Relatório DOC-02

**Data:** 14/11/2026, America/Bahia. **Base Git:** 93b4e224594272fe6b9862b53dd4f28cd66e3e53.

## 1. Resultado

[README.md](../README.md) é o documento principal atualizado do repositório. Existe somente um README principal na raiz; **README_FisioMAPA_revisado.md foi removido após confirmação da cópia integral**.

O DOC-02 promoveu o conteúdo consolidado e fez ajustes editoriais. Não repetiu o DOC-01, não resolveu pendências técnicas por documentação e não certifica a entrega completa da GS. As reservas da dashboard permanecem.

## 2. Inspeção e substituição controlada

A inspeção inicial confirmou:

- Ambos os READMEs existiam.
- O README principal estava rastreado, sem diferença contra HEAD.
- O revisado tinha SHA-256 igual ao fechamento do [DOC-01](RELATORIO_DOC_01.md); não houve alteração posterior identificada nos 160 arquivos inventariados.
- Estavam presentes as 16 seções e as reservas 8.1–8.3.
- Os 70 links internos do revisado eram válidos antes da edição.

A versão antiga do README principal é recuperável no histórico por `git show 93b4e22:README.md`. Como essa preservação foi confirmada, não foi necessário produzir outro backup.

A revisão editorial foi preparada no arquivo revisado. O conteúdo foi copiado para README.md sem exclusão prévia do principal, e a igualdade SHA-256 entre origem e destino foi confirmada antes de remover a duplicata. A conferência editorial final ainda retirou cinco expressões processuais residuais, sem alterar resultados, comandos ou reservas.

| Identidade SHA-256 | Valor |
|---|---|
| README principal anterior, igual a HEAD | 2e0a1ea3080235093ec5c666b0ca3f9b91cd897714c0534a1c890eb3cf3e4f61 |
| Revisado recebido do DOC-01 | e880a80070b028d026f10b6a642a1d18af809562aab62e1da5220da5d88f39c6 |
| Revisado preparado e cópia principal, iguais antes da remoção | 5f5bffd41850ffd4192e492f3ad537b2c19f1fa7e65f1d12c411c6f73d356041 |
| README principal final | 22801935c0c7d0cd4f60101a2d7f2f3e867c31cd31b848f8902978bde23c2cfa |

## 3. Revisão editorial e instalação

Foram retirados o banner de candidato, as declarações de não substituição e aprovação provisória, as referências administrativas ao DOC-01 e a conclusão sobre o estado temporário do próprio documento.

Os registros técnicos permaneceram: resultados históricos, datas de auditoria, incertezas de reprodução, limites científicos e pendências reais. Os relatórios de consolidação e auditoria continuam acessíveis em docs/; links que sustentam resultados não foram removidos.

Os exemplos foram padronizados:

| Ambiente | Python documentado | Requisitos / nomes neutros |
|---|---|---|
| API | 3.12 | requirements-api.txt; venv/fisiomapa-api-* |
| EDA | 3.14.4 | requirements-notebooks-eda.txt; venv/fisiomapa-eda-*; kernel fisiomapa-eda-* |
| ML | 3.11.9 | requirements-notebooks-ml.txt; venv/fisiomapa-ml-*; kernel fisiomapa-ml-* |

Variáveis usam prefixo fisiomapa; nomes de exibição dos kernels não contêm DOC-01. Foram mantidos os sufixos para evitar reutilização de ambientes, as guardas de diretório, as ativações e a conferência das versões de correção. Acrescentaram-se verificações de LASTEXITCODE após criação do ambiente, instalação e registro de kernel.

A instalação e a execução continuam descritas como procedimentos para o avaliador, sem execução neste lote. Permanecem separados API, EDA e ML, bem como leitura de outputs, execução da EDA e novo treinamento. Os caminhos de cópias usam logs/notebooks-copias/, sob diretório local ignorado.

A árvore do projeto apresenta apenas README.md como documento principal. Os campos desconhecidos de equipe/RMs, PDF, vídeo e demonstração continuam pendentes.

## 4. Conteúdo científico preservado

A comparação com a base DOC-01 confirmou preservação dos números e tabelas nas seções 4, 5, 6, 7, 13 e 14. As seções de limitações e evolução tecnológica foram mantidas literalmente.

| Conteúdo | Preservação confirmada |
|---|---|
| Fonte e coortes | 397 municípios/36 competências/3.634 ausências; recorte principal de 35 meses; coortes de 130, 172 e 197 com critérios distintos |
| Comparação anual | 1.204.439 → 1.170.586 procedimentos; −2,81%, mesmos 172 municípios |
| Concentração e municípios | 61,75% nos dez maiores da coorte de 130; Curitiba +128.997 e Almirante Tamandaré −28.037 nos períodos definidos |
| Regionalização | Dez mesorregiões históricas, correspondência municipal e denominadores, sem equivalência com regiões SUS |
| Teste acadêmico principal | Média móvel 212,60/603,81; LSTM 249,14/1.315,10; Ridge 328,64/1.649,72 — MAE/RMSE |
| Protocolo e robustez | Ajuste/validação/teste cronológicos, backtesting, sementes e complemento separado de 18 municípios |
| Painéis acadêmicos | Implementação nas seções 18/21 da LSTM, estados de widgets e limites de validação preservados; sem atribuição ao React |
| Valor para a gestão | Investigações documentais, evolução temporal, concentração territorial, atores e aplicações mantidos |
| Limites e roteiro | Produção distinta de pacientes/necessidade; propostas tecnológicas e seus critérios mantidos como futuras |
| Métricas operacionais | Mantidas separadamente do experimento CSV, sem renovação ou equivalência inferida |

Não se executaram notebooks, modelos ou cálculos de novas métricas/resultados no DOC-02. O registro dos 180 testes da auditoria anterior permanece histórico, sem somar execuções ou anunciar novos testes funcionais.

## 5. Dashboard

Foram preservadas a seção 8, seus títulos, marcadores e finalidade. O bloco das subseções **8.1–8.3 é literalmente igual ao recebido do DOC-01**:

- 8.1 — Funcionalidades e contrato visual.
- 8.2 — Evidências da dashboard.
- 8.3 — Publicação e demonstração.

O parágrafo introdutório da seção passou a registrar a pendência da entrega do projeto, sem condicionar o estado editorial do próprio README. A frente responsável continua devendo funcionalidades efetivas, testes integrados, capturas reais, ambiente/versão/commit e URL validada. Não houve preenchimento presumido nem alteração de React, FastAPI, infraestrutura ou web/README.md.

## 6. Links e referências históricas

**README oficial:** 71 links internos válidos, incluindo caminhos, sumário e âncoras. A âncora explícita **iniciar-o-painel-fisiomapa** foi preservada, e o link de web/README.md:7 continua válido sem editar esse arquivo.

A varredura dos 20 documentos Markdown existentes antes deste relatório examinou 141 ocorrências de links internos. Foram encontradas quatro referências problemáticas:

| Documento histórico / linha | Destino e situação | Tratamento |
|---|---|---|
| AUDITORIA_PIPELINE_GS_2026_2.md:143 | ../README_FisioMAPA_revisado.md — arquivo removido | Registro histórico preservado |
| RELATORIO_DOC_01.md:5 | ../README_FisioMAPA_revisado.md — arquivo removido | Registro histórico preservado |
| RELATORIO_DOC_01.md:15 | ../README_FisioMAPA_revisado.md — arquivo removido | Registro histórico preservado |
| CONTRATO_DADOS_E_INTERPRETACAO.md:36 | Âncora antiga da seção K na auditoria consolidada | Pendência preexistente, não causada pela substituição |

Os três links ao revisado identificavam a entrega e o estado do arquivo naquelas datas, com identidades próprias. Redirecioná-los silenciosamente ao conteúdo atual mudaria o sentido do registro; por isso foram documentados aqui, conforme a exceção prevista para documentos históricos. O conteúdo principal atual está em [README.md](../README.md). Os documentos históricos não foram reescritos.

A leitura dos links Markdown nos dois notebooks não encontrou referências ao README removido ou destinos locais inexistentes. Notebooks permaneceram inalterados. Os links externos e as permissões/publicações não foram acessados.

**Verificador histórico:** docs/evidencias_auditoria_gs_2026_2/verificar_lote.py:74 ainda exige o nome do README revisado. Com a remoção autorizada, esse verificador depende de adaptação futura se for reutilizado; não foi executado nem alterado, pois o lote proíbe mudanças em código. Suas evidências anteriores continuam registros da estrutura antiga. Não confundir esse script com scripts/auditoria/validar_entrega_notebooks.py.

## 7. Validação final

| Verificação estática | Resultado |
|---|---|
| README principal na raiz | README.md presente; duplicata ausente |
| Estrutura | 16 seções numeradas de 1 a 16 |
| Reservas | Três subseções preservadas literalmente |
| Conteúdo científico | Números/tabelas das seis seções conferidos; sem perdas identificadas |
| Links do principal | 71 ocorrências, sem caminho/âncora inválido |
| Âncora da frente web | Preservada; arquivo web/README.md inalterado |
| Tabelas Markdown | 23 tabelas, separadores e quantidade de células consistentes |
| PowerShell | Oito blocos com sintaxe válida; nenhum bloco executado |
| Editorial | Sem rótulos de candidato/provisório ou nomes DOC-01 nos ambientes; relatórios históricos mantidos por referências técnicas |
| Git diff | Diferença do README examinada; git diff --check sem erro |
| Integridade | Dos 160 arquivos iniciais, 158 preservados, um modificado e um removido conforme autorização |
| Índice Git | Hash preservado; nenhum staging |

As verificações de sintaxe não comprovam instalações, kernels, conexão Oracle, interação dos notebooks ou funcionamento integrado da aplicação.

## 8. Arquivos e estado Git

Lista exata dos efeitos do DOC-02:

| Ação | Caminho |
|---|---|
| Modificado | README.md |
| Removido, após cópia conferida | README_FisioMAPA_revisado.md |
| Criado | docs/RELATORIO_DOC_02.md |

O antigo revisado não estava rastreado; sua remoção não aparece como D no Git. O README principal continua no mesmo caminho rastreado, preservando seu histórico.

Estado Git resumido após a operação:

~~~text
 M README.md
 M data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv
?? docs/AUDITORIA_PIPELINE_GS_2026_2.md
?? docs/RELATORIO_DOC_01.md
?? docs/RELATORIO_DOC_02.md
?? docs/evidencias_auditoria_gs_2026_2/
~~~

A modificação do CSV e os documentos/evidências não rastreados anteriores ao DOC-02 já existiam no início. Só a modificação do README principal, a remoção da duplicata e este relatório pertencem ao lote. O aviso de acesso negado a .pytest_cache/ não foi contornado nem motivou alteração de permissões.

Os 158 arquivos preservados incluem código Python, API, React, infraestrutura, notebooks, CSVs, manifesto, modelos, métricas, requirements, .gitignore, .gitattributes e documentos/evidências anteriores. Não houve instalação, alteração de ambiente, ingestão, Oracle, treinamento, publicação ou operação remota. Nenhum commit, push, merge, tag ou alteração do índice Git.

## 9. Pendências reais da GS

A lista abaixo registra as pendências do fechamento do DOC-02, com atualização da correção CRLF/LF posteriormente integrada pelo PR #3; os demais itens permanecem nos respectivos escopos:

- Evidências e complementação da dashboard 8.1–8.3 pela frente responsável.
- Compatibilização CRLF/LF: pendência do DOC-02 resolvida posteriormente pelo PR #3, commit `70d93f0`, com os bytes originais e a regra específica de atributos, sem desabilitar integridade; ensaios registrados no [relatório da correção](RELATORIO_CORRECAO_CSV_ACADEMICO.md).
- Conciliação causal CSV/Oracle e rastreabilidade/publicação comum por rodada.
- Validação independente dos ambientes, recuperação dos artefatos históricos ML e interação dos widgets.
- Composição final da equipe/RMs ou exceção formal, PDF único, vídeo de até cinco minutos e URL de demonstração.
- Confirmação de prazo, template, URL canônica do repositório, privacidade e acesso da tutoria.

**Aceite editorial:** README principal atualizado e duplicata removida, com resultados e reservas preservados. Isso não encerra as pendências científicas, operacionais ou acadêmicas da entrega.

