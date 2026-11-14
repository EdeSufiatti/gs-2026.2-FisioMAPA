# Conciliação controlada da origin/main — 11/11/2026

Branch de trabalho: `feature/integracao-main-fisiomapa`, inicialmente limpa e
apontando para `7a890c4`. Branch de auditoria preservada no mesmo commit; `main`
local preservada em `72c49d1`. Foram usados os oito commits já presentes na
referência local `origin/main` (`9810006`), sem fetch, push ou alteração remota:

`9d0233a`, `5e0308d`, `cba3838`, `64875da`, `e04fa10`, `8c5b8e5`, `848198f`,
`9810006`.

O comando autorizado é `git merge --no-commit --no-ff origin/main`. O merge
permanece sem commit; o HEAD continua contendo os três commits auditados:
`6e91862` (CNES), `7a17a32` (SIA), `7a890c4` (painel). A integração só se torna
um novo commit de histórico após a revisão e uma autorização futura.

## Conflitos e decisões

| Área | Decisão e motivo |
|---|---|
| `src/db/persistencia.py` — conflito de conteúdo | Conservar o planejamento de revisão e publicação atômica SIA auditados. Incorporar mesorregião como atributo aditivo de cadastro/índice, removendo DDL/backfill dos leitores. |
| `src/dashboard/app.py` — modificado/excluído | Conservar a versão auditada como legado explícito, junto do helper puro e testes. FastAPI e React continuam interface oficial. `src/dashboard/README_LEGADO.md` explica a decisão. |
| Testes removidos em upstream | Restaurar os três testes anteriores à auditoria e conservar todos os novos. Remover `tests/` do `.gitignore`. Testes que dependem de fontes reais ficam no repositório, mas não são executados na rodada local segura. |
| Mesorregião em schema antigo | Descobrir existência da coluna por SELECT e retornar NULL com diagnóstico quando ausente. Não criar coluna nem atualizar histórico em requisição. Gravação futura exige migração explícita previamente aprovada. |
| Flags legadas | Conservar comportamento padrão de leitores anteriores e oferecer `preservar_flags=True` para cadastro/índice/previsões da API. O painel conserva suas flags brutas e 11 colunas. |
| SIA/CNES | Preservar integralmente a lógica auditada; do download recebido incorporar apenas progresso, sem alterar seleção dos campos ou contagem. |
| Janela de 36 meses | Capacidade testável com seleção explícita, calendário contínuo, controle de arquivos e lote único; não restaurar processamento irrestrito nem afirmar disponibilidade real. Padrão `SIA_MESES=9` permanece. |
| Unidade de idosos | `pct_idosos` continua proporção 0–1, validada e preservada em dados/API/índice. React já multiplica por 100 na apresentação; não aplicar nova reescala na API. |
| Artefatos recebidos | Notebook, modelo baseline e metadados recebidos são preservados sem execução ou desserialização do modelo. Não certificam dados oficiais, desempenho atual ou compatibilidade de artefatos. |

## Regras preservadas e compatibilidade

- SIA exige `PA_QTDAPR` (produção aprovada) e `PA_MUNPCN` (residência). Não
  substitui por produção apresentada ou município de atendimento, não transforma
  quantidade inválida em zero e não fabrica pares município/competência.
- Todas as competências são verificadas antes de publicar o lote. Revisões de
  valores e de metadados são distintas, históricos ausentes na coleta são
  diagnosticados sem exclusão, reprocessamento idempotente não soma arquivos
  concorrentes. Linhagem registra arquivo/competência/campos/versão de validação.
- CNES conserva deduplicação municipal de identificadores e diagnóstico de
  registros sem ID, bloqueando publicação incompleta. Limitações metodológicas
  anteriores permanecem documentadas; não se definiu uma nova regra de contagem.
- `ler_painel()` mantém LEFT JOIN, flags brutas e as 11 colunas auditadas. Nenhum
  leitor cria schema, adiciona coluna, atualiza dados ou confirma transação.
- Preparação conserva ausências, duplicidades, lacunas, cobertura, conflitos
  cadastrais, limites municipais e consistência da taxa por 10 mil habitantes,
  com tolerância absoluta de 0,005000000001. Nenhum valor é corrigido em silêncio.
- Treinamento e índice não foram executados nem tiveram metodologia alterada.
  Consumidores antigos que ignoram validação/qualidade continuam pendentes de
  auditoria; a integração da API não comprova origem oficial ou aptidão empírica.

## Interface, dados e operação

`src/api` e `web` são a interface oficial. A API deve bloquear dados que falhem
na preparação, expor diagnóstico separado da completude oficial e preservar o
índice armazenado. Meses de baixa produção não são descartados como preliminares
por heurística de volume. A ausência de esquema ou mesorregião não autoriza uma
migração em leitura. Dados reais, métricas e a série de até 36 meses continuam
dependentes de VAL-01; `SIMULADO=0` não comprova origem oficial.

O legado Streamlit não é importado pela API nem indicado como ponto de entrada.
Seus testes continuam locais, com apresentação pura e execução isolada de AST.
O novo frontend React precisa de build e avaliação visual em ambiente autorizado.

Importar a conexão deixou de carregar `.env`; a configuração só é carregada
quando `conectar()` for solicitado. Variáveis do processo têm prioridade sobre
o arquivo da API e o da raiz. Os testes substituem driver e carregamento de
ambiente; nenhum arquivo de credenciais é aberto.

## Pendências de revisão

- **VAL-01:** origem DATASUS/CNES/IBGE, calendário/catálogo oficial, cobertura
  real, zeros históricos, unidade efetiva do acervo, referências e desempenho
  empírico ainda não verificados. Nenhuma consulta Oracle executada.
- Confirmar política e migração futura de mesorregião e catálogo territorial
  oficial versionado; não aplicar o SQL de criação/migração nesta integração.
- Manifestos/hashes e versionamento robusto de arquivos permanecem pendentes.
  O campo FONTE do esquema atual tem limite de tamanho e não substitui essas
  evidências. Atualidade/completude oficiais continuam não verificadas.
- FastAPI/Pydantic e Node/npm não estão disponíveis no ambiente desta rodada;
  também não há `web/node_modules`. Não instalar. Testes ASGI reais, build/lint
  e testes de navegador do React permanecem pendentes.
- Não executar automaticamente os novos scripts de auditoria/exportação,
  overnight, pipeline ou deploy. Eles não constituem autorização de leitura,
  gravação, treinamento ou publicação de dados.
- Pendências de segurança e infraestrutura estão registradas separadamente em
  [PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md](PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md).

Os números de cobertura e métricas recebidos no README são declarações
históricas da branch de origem, sem confirmação nesta integração. A rodada
local de testes, os resultados finais e os arquivos conciliados são registrados
em `REGISTRO_MELHORIAS_GEORGIA.md`. Nenhuma implantação é autorizada pelo merge.
