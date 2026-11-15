# Relatório DOC-03 — Revisão editorial do README

Referência: 14/11/2026. Escopo exclusivamente documental, conforme solicitação DOC-03 e enunciado CitizenTech fornecidos pela responsável. A base de comparação é o estado local no início deste lote, posterior ao [DOC-02](RELATORIO_DOC_02.md); o diff contra HEAD também contém a consolidação dos lotes anteriores.

## Alterações realizadas

| Arquivo | Alteração neste lote |
|---|---|
| [README.md](../README.md) | Abertura acadêmica, apresentação, reservas editoriais da dashboard, organização temática das evoluções e referências de entrega |
| [ACOMPANHAMENTO_ENTREGA_GS_2026_2.md](ACOMPANHAMENTO_ENTREGA_GS_2026_2.md) | Novo documento para os controles administrativos e pendências de entrega antes presentes na seção 16 |
| RELATORIO_DOC_03.md | Registro do escopo, das verificações e das pendências preservadas |

A abertura reúne uma tabela simples com cinco espaços para nomes/RMs, a tutora, o coordenador, o campo de vídeo e o repositório de referência com ressalva sobre a URL definitiva. Não foram presumidos participantes ou registros acadêmicos. A identificação foi removida da seção final; os nomes da tutora e do coordenador aparecem uma única vez no README.

A apresentação antecede o sumário e desenvolve o contexto da gestão da fisioterapia no SUS, a interpretação de séries administrativas, a proposta da PoC e suas realizações. O encadeamento apresenta problema e solução, resultados e aplicações, metodologia e condições de reprodução, limitações e evolução. A síntese distingue análises avaliadas, componentes existentes e integrações que dependem de validação.

As reservas 8.1, 8.2 e 8.3 mantêm títulos, finalidade e responsabilidade da frente da dashboard. Os marcadores foram substituídos por indicações discretas de conteúdo em complementação. Permanecem previstos funcionalidades verificadas, tratamento de ausências/erros, testes integrados, capturas reais, ambiente, versão e URL validada. Não foram acrescentadas funcionalidades, capturas, resultados ou declarações de publicação.

A seção 14 passou de uma tabela com classes de prioridade para cinco eixos temáticos. Foram mantidos aplicação esperada, necessidades técnicas, critérios de validação e estado de cada proposta, distinguindo recursos existentes de evolução futura. A correspondência com as 16 propostas de [EVOLUCOES_FUTURAS_DADOS.md](EVOLUCOES_FUTURAS_DADOS.md) é:

| Eixo no README | Propostas da fonte preservadas |
|---|---|
| 14.1 — Qualidade, integração e rastreabilidade | 11: revisões DATASUS; também preserva o vínculo de fontes/modelos e publicação por rodada já descrito no README |
| 14.2 — Avaliação e modelos | 8: novos modelos; 9: incerteza; 10: previsões frágeis; 12: degradação |
| 14.3 — Inteligência territorial | 4: fluxos; 5: regiões de saúde; 7: Moran/LISA |
| 14.4 — Indicadores e impacto | 1: população/envelhecimento; 2: CNES; 3: filas/necessidade; 6: taxas; 13: gestores; 14: tempo; 15: encaminhamentos; 16: índice com evidência independente |
| 14.5 — Funcionalidades e aplicação | Preserva a proposta de integração futura do painel acadêmico, com requisitos e testes próprios |

Não foram estabelecidos prioridades, cronogramas ou compromissos de implementação. O documento histórico de evoluções permanece intacto.

## Controles administrativos preservados

Foi criado um acompanhamento específico porque os relatórios existentes registram fechamentos históricos. O novo documento conserva:

- Confirmação da composição e dos RMs, exigência de 3–5 integrantes e eventual exceção formal.
- Checklist CitizenTech, estrutura do template e condições do protótipo demonstrável.
- PDF único, conteúdo obrigatório, códigos legíveis, vídeo obrigatório e links de entrega.
- URL canônica, visibilidade privada e acesso aceito de `fiap-tutoria`.
- Prazo oficial na plataforma, congelamento e marcos internos de 17/11, 18/11 e 19/11, sem apresentá-los como prazo oficial.
- Pendências registradas no DOC-03: dashboard, CRLF/LF, conciliação CSV/Oracle, publicação por rodada e artefatos/interação acadêmicos. A correção CRLF/LF foi posteriormente incorporada à main pelo PR #3, commit `70d93f0`, conforme o [relatório da correção](RELATORIO_CORRECAO_CSV_ACADEMICO.md); os demais itens não foram encerrados por essa integração.

O README conserva ODS, método de mensuração proposto, referências úteis ao avaliador, trabalho coletivo, segurança e créditos. O campo de vídeo e a ressalva da URL permanecem na abertura, conforme solicitado.

## Verificações estáticas

| Verificação | Resultado |
|---|---|
| Seções principais e sumário | Numeração de 1 a 16, na ordem; identificação e apresentação antes do sumário |
| Preservação técnica | Seções 2–7, 9–13 e 15 idênticas ao início deste lote após normalização das quebras de linha |
| ODS e proposta de impacto | Conteúdo da seção 16.1 preservado literalmente após normalização das quebras |
| Comandos e diagrama | Todos os blocos cercados preservados; oito blocos PowerShell analisados sintaticamente, sem erros e sem execução |
| Links e caminhos locais do README | 73 ocorrências válidas, com conferência de existência, âncoras e capitalização |
| Tabelas do README | 25 tabelas com separadores e número de colunas consistentes |
| Documento de acompanhamento | 11 links locais válidos e três tabelas consistentes |
| Reservas da dashboard | Três subseções presentes, com conteúdo em complementação e condição explícita para aprovação final |
| Identificação acadêmica | Uma tabela no README, cinco campos de nome/RM, uma ocorrência de cada nome institucional |
| Âncora externa utilizada por web/README.md | `iniciar-o-painel-fisiomapa` preservada |
| Prioridades arbitrárias no README | Classes Alta/Média removidas da seção 14 |
| Diff e escopo | Conferidos; somente README e os dois documentos novos deste lote, sem exclusões |
| Arquivos protegidos e índice Git | 159 dos 160 arquivos versionados/documentais inventariados no início permanecem com os mesmos bytes; apenas README mudou; índice Git intacto |

Os links locais dos documentos novos foram conferidos. Links externos não foram acessados: vídeo, URL canônica, permissões privadas e disponibilidade da demonstração não foram validados.

As três referências históricas ao README revisado removido e a âncora histórica do contrato já registradas no [DOC-02](RELATORIO_DOC_02.md) permanecem fora do escopo desta revisão. Nenhum relatório histórico foi sobrescrito. A modificação do CSV que já aparecia no Git no início do lote foi preservada integralmente.

## Situação final

A revisão editorial DOC-03 está concluída. As seções **8.1, 8.2 e 8.3 continuam pendentes de complementação pela frente da dashboard**. O README definitivo somente poderá ser aprovado após receber essas evidências e conferir sua consistência com a aplicação. Identificação acadêmica e artefatos de entrega ainda dependem das confirmações registradas no acompanhamento.

Não houve recálculo de métricas, execução de notebooks, testes funcionais, treinamento, pipeline, Oracle, rede, instalação, alteração de requirements/configuração, modelos, dados, API ou React. Os resultados e as 180 verificações históricas citadas no README não foram reexecutados ou apresentados como evidência nova. Não houve commit, staging, push, merge ou publicação.
