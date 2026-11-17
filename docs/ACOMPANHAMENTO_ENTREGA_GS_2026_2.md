# Acompanhamento interno da entrega — FisioMAPA GS 2026.2

Referência inicial: 14/11/2026. Documento criado no DOC-03 para reunir os controles administrativos antes presentes na seção 16 do README. Preserva o histórico das pendências registradas no [DOC-02](RELATORIO_DOC_02.md), com atualização da correção CRLF/LF incorporada à `main` pelo PR #3 em 15/11/2026, commit `70d93f0`.

**Estado corrente: 17/11/2026.** Este acompanhamento distingue confirmações locais e entregáveis externos ainda não comprovados. Os requisitos CitizenTech abaixo são os transcritos na [auditoria histórica, seção 8](AUDITORIA_PIPELINE_GS_2026_2.md#8-conformidade-com-o-enunciado-fornecido), cujo registro informa que o enunciado foi fornecido em conversa anterior. Não foi localizada cópia oficial local; esta revisão não conferiu a plataforma FIAP, o template externo ou as permissões remotas. A apresentação está no [README oficial](../README.md).

## 1. Identificação acadêmica e composição

A abertura do README identifica cinco integrantes, com nomes e registros acadêmicos:

| Integrante | RM |
|---|---|
| Edemir Sufiatti | RM571375 |
| Carlos Magnus Costa Amaral | RM573978 |
| Georgia Mendes Rocha | RM573281 |
| Kaique Savi | RM562072 |
| Marina Leme Soares | RM570461 |

A identificação existente corresponde à composição de **3 a 5 integrantes** transcrita nos registros históricos. Permanecem por conferir sua correspondência com a capa e a submissão acadêmica, a turma **1TIAOA** e os demais controles da plataforma. A tutora e o coordenador constam no README; o [contrato técnico interno](../config/contrato.md) permanece histórico, sem constituir descrição do fluxo operacional atual ou prova de contribuições individuais.

O README já declarava participação na competição como **Sim**. A revisão preserva essa intenção e registra **QUERO CONCORRER**. A frase no README não comprova inscrição, aceitação da candidatura ou presença da expressão no vídeo; os locais e as condições exigidos devem ser conferidos no enunciado oficial.

## 2. Requisitos e situação documental

Esta tabela atualiza os estados locais com base nos artefatos e nas evidências existentes. Os exemplos tecnológicos transcritos não tornam obrigatória a implementação de todas as tecnologias citadas. Nenhuma entrega externa é declarada concluída pela validação técnica.

| Exigência | Situação documental |
|---|---|
| Problema real, público, objetivo e escolhas técnicas | Descritos no README; validação com gestores é evolução futura |
| Dados, tratamento, resultados e limites | [Resultados e metodologia](RESULTADOS_E_METODOLOGIA.md), notebooks, manifesto e auditorias; proveniência e limites explicitados |
| Protótipo demonstrável e testes | Aplicação e evidências locais disponíveis; validação B/C aprovada em 17/11. A homologação histórica de 15/11 e a validação funcional com respostas simuladas são execuções distintas; publicação em nuvem não comprovada |
| Pelo menos um ODS e proposta de medir impacto | ODS 3 e 10 no [README](../README.md#ods-3-e-ods-10); cobertura e funcionalidades descritas sem afirmar impacto assistencial medido |
| Equipe de 3–5 e identificação acadêmica | Cinco nomes e RMs presentes no README; correspondência com PDF e submissão ainda não conferida |
| Estrutura/readmes conforme template | [FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI) indicado no registro do enunciado; confronto integral com template externo pendente |
| Repositório privado e acesso da tutoria | Confirmar URL canônica, visibilidade e acesso aceito de `fiap-tutoria`; verificação de permissões pendente |
| PDF acadêmico único | **Pendente:** capa com nomes/turma; Introdução, Desenvolvimento, Resultados Obtidos ou Esperados e Conclusões |
| Conteúdo do PDF | Problema/público/tecnologias, origem/tratamento, códigos principais em texto legível, testes, visuais, ODS e método de impacto |
| Vídeo obrigatório de até cinco minutos | **Pendente:** link acessível; YouTube não listado se usado; “QUERO CONCORRER” somente para candidatura ao pódio |
| Competição | Intenção preexistente preservada; expressão **QUERO CONCORRER** presente no README. Inscrição, requisitos oficiais aplicáveis e conteúdo correspondente no vídeo não comprovados |
| Todos os links no PDF | Incluir vídeo e repositório e conferir acesso; ZIP e capturas de código não substituem documentação |
| Prazo e congelamento | Confirmar prazo oficial na plataforma; nenhuma alteração após a data-limite |

## 3. Artefatos e referências de entrega

| Referência de entrega | Estado |
|---|---|
| Repositório de referência | [EdeSufiatti/gs-2026.2-FisioMAPA](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA) — confirmar URL canônica e acesso; há referências históricas a outro nome de repositório |
| Integração AT-07 | Reprodução independente de cadastro, carga e produtos EDA–Oracle–dashboard integrada: commit `99089e8`, [PR #5](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/5), merge `987a2ae`, confirmados no Git local. O posterior `2013bf6` excluiu o roteiro AWS anterior, que permanece excluído |
| Correções finais B/C e isolamento IBGE | Alterações locais ainda sem commit na branch `fix/gs-revisao-final`; não confundir com a integração já concluída da AT-07 |
| Validação técnica atual | [Python final](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) e [testes e evidências](TESTES_E_EVIDENCIAS.md); sem Oracle/IBGE reais |
| PDF único | **[Inserir caminho/link após produção e revisão]** |
| Vídeo | **[Inserir URL após publicação e conferência]** |
| Demonstração web | Validações locais registradas; URL pública e homologação da implantação não comprovadas. [Execução e reprodução](EXECUCAO_E_REPRODUCAO.md) descreve o protótipo local |
| Relatório histórico da consolidação documental | [RELATORIO_DOC_01.md](RELATORIO_DOC_01.md), preservado com o estado daquele fechamento |

Os marcos de 17/11 (código), 18/11 (documentação/vídeo) e 19/11 (entrega) constam do histórico interno; a confirmação do prazo é na plataforma FIAP.

## 4. Pendências técnicas com efeito na entrega

| Item acompanhado | Referência | Situação ou condição para fechamento |
|---|---|---|
| Dashboard e validação local | [Testes e evidências](TESTES_E_EVIDENCIAS.md) e [execução](EXECUCAO_E_REPRODUCAO.md) | Homologação histórica de 15/11: 19/19 verificações. Em 17/11: 32 testes do cliente HTTP Node, TypeScript e Vite aprovados, contratos FastAPI via ASGI em memória e nove cenários Edge/CDP (1–8 e 8b) com respostas simuladas. Não reabrir essas verificações como pendentes; demonstração pública e homologação em nuvem continuam sem comprovação |
| Python completo e isolamento IBGE | [Evidência final de 17/11](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt) | 577 testes e 715 subtestes aprovados, contabilizados separadamente; zero falhas, erros, skips ou warnings; saída 0; 43,95 s. Dois testes IBGE usam transporte simulado; zero tentativas externas registradas pela guarda Python. A primeira [validação consolidada](VALIDACAO_CONSOLIDADA_BC_2026-11-17.txt), inconclusiva por não executar a suíte completa, permanece histórica |
| Reprodução do CSV — correção CRLF/LF integrada à main | [Relatório da correção](RELATORIO_CORRECAO_CSV_ACADEMICO.md) | Regra de atributos e CSV com bytes originais incorporados pelo PR #3, commit `70d93f0`, em 15/11/2026; pendência de integração encerrada. Hash esperado confirmado no blob da main. Ensaios anteriores de três checkouts, dois validadores e 14 testes permanecem registrados; não repetidos nesta atualização |
| AT-07 e correções locais posteriores | [Histórico do README](../README.md#histórico-e-situação-da-entrega) | Integração AT-07 encerrada pelo PR #5. B/C, isolamento IBGE e revisão documental permanecem alterações locais sem commit; esta revisão não modifica o staging ou o histórico |
| Conciliação CSV/Oracle | [Contrato de interpretação](CONTRATO_DADOS_E_INTERPRETACAO.md), [metodologia](RESULTADOS_E_METODOLOGIA.md) e auditorias | O alinhamento posterior não comprova a origem semântica de todas as diferenças do acervo legado. Preservar diagnósticos datados e não propor saneamento sem evidência de fonte |
| Proveniência e publicação coerente de previsões e índice | [Metodologia](RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas), [contrato](CONTRATO_DADOS_E_INTERPRETACAO.md) e [auditoria histórica](AUDITORIA_PIPELINE_GS_2026_2.md) | A versão de métricas de 16/11/2026 (`669f84c`), posterior à anteriormente registrada de 15/11 (`17da34f`), é associada documentalmente à reprodução AT-07 e candidata ao futuro commit final, ainda não realizado nesta revisão. Só data e código diferem; métricas iguais não identificam o mesmo treinamento. Log bruto específico de 16/11, manifesto completo da rodada, vínculo entre pesos/scalers e produtos e publicação conjunta continuam sem comprovação |
| Pesos/scalers e interação dos widgets acadêmicos | [Resultados e metodologia](RESULTADOS_E_METODOLOGIA.md) | Identificar artefatos e validar reabertura separadamente; resultados históricos continuam preservados, sem atribuir essa validação à suíte de software |

As verificações do DOC-03 foram documentais e estáticas e não fecharam as pendências naquele lote. Confirmações posteriores encerraram a integração CRLF/LF, a identificação da equipe, a integração AT-07 e a validação local nos respectivos escopos acima. Elas não certificam serviços externos, segurança de produção, validade clínica, impacto social, proveniência integral ou entregáveis acadêmicos separados. Os registros datados abaixo conservam o estado de cada fechamento.

## 5. Registro e atualização

**Ajuste de proveniência — 17/11/2026:** a comparação das versões de `models/metricas.json` confirmou diferenças apenas em `gerado_em` e `commit_codigo`, com igualdade dos demais resultados. Os registros históricos do commit AT-07 `99089e8` sustentam a associação da versão posterior de 16/11 à reprodução informada pela responsável. Recomenda-se essa versão como candidata ao futuro commit final, ainda não realizado, preservando o JSON e seus metadados originais. A [metodologia](RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas) separa a versão anterior de 15/11, a posterior de 16/11 e a evidência distinta `03_treino.json`; a falta de log bruto e manifesto completo não foi suprida por igualdade numérica. Não houve staging, alteração de métricas, treinamento, testes ou consulta Oracle neste ajuste.

**Revisão final documental — 17/11/2026:** os cinco nomes/RMs existentes no README foram conferidos, e a integração AT-07 foi confirmada no Git local pelos commits `99089e8` e `987a2ae` (PR #5), anteriores a `2013bf6`. A evidência Python posterior ao isolamento IBGE comprova 577 testes e 715 subtestes aprovados separadamente; os resultados Node, TypeScript, Vite, ASGI e Edge permanecem nas evidências anteriores, sem repetição nesta revisão. O README foi reorganizado com os complementos [metodológico](RESULTADOS_E_METODOLOGIA.md), de [execução](EXECUCAO_E_REPRODUCAO.md) e de [testes](TESTES_E_EVIDENCIAS.md). A intenção de competição já declarada foi preservada com **QUERO CONCORRER**, sem afirmar inscrição ou conteúdo do vídeo. PDF, vídeo, acesso da tutoria, inscrição e prazo oficial continuam sem comprovação. Nenhum registro histórico abaixo foi reescrito; suas pendências descrevem as datas indicadas.

**Integração — 15/11/2026:** o [PR #3](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/3) foi incorporado à `main` no commit `70d93f01930e1f45e6e96408633e237581ecdcf3`, incluindo a regra específica de `.gitattributes`, os bytes originais do CSV e a documentação consolidada. A integração foi confirmada no Git local; esta atualização documental não executou commit, push, merge, validadores ou notebooks. As demais limitações técnicas e pendências de entrega permanecem.

**DOC-05 — 15/11/2026, antes do PR #3:** README consolidado com linguagem impessoal e critérios de entrega por componente. O relatório CSV e o [relatório DOC-05](RELATORIO_DOC_05.md) integravam o conjunto selecionado para versionamento. A edição local legítima da seção 7.2 do README da raiz foi incorporada ao candidato com o link técnico preservado, sem sobrescrever o original naquele lote. A sincronização dependia então da integração Git, posteriormente concluída pelo PR #3. Nomes/RMs, vídeo, PDF e evidências da dashboard continuam pendentes.

**DOC-04 — 15/11/2026, antes do PR #3:** fundamentação normativa inserida na seção 1 e índice de rastreabilidade na seção 12.1 do README. Naquele fechamento, o índice novo vinculava somente arquivos rastreados e o relatório da correção do CSV ainda era arquivo novo, já referenciado na seção 6.2; sua incorporação ocorreu posteriormente no PR #3. A preparação anterior de `.gitattributes` e CSV foi preservada. As verificações adicionais constam no suplemento DOC-04 desse relatório; não houve nova execução dos testes ou dos notebooks.

Registrar aqui as confirmações futuras com data e evidência correspondente. O vídeo, o PDF e a URL de demonstração continuam sem links validados. A URL canônica do repositório, sua visibilidade privada e o acesso aceito da tutoria ainda precisam de conferência. Os relatórios [DOC-01](RELATORIO_DOC_01.md), [DOC-02](RELATORIO_DOC_02.md) e [auditoria](AUDITORIA_PIPELINE_GS_2026_2.md) permanecem como registros dos respectivos fechamentos.
