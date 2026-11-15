# FisioMAPA — Auditoria de pipeline, qualidade e documentação — GS 2026.2

Data de referência: **14/11/2026, America/Bahia**. Base Git local: **93b4e224594272fe6b9862b53dd4f28cd66e3e53**. Lote de auditoria e preparação de correções.

**Atualização posterior — 15/11/2026:** o impedimento CRLF/LF do CSV foi corrigido e incorporado à `main` pelo PR #3, commit `70d93f0`, com a exceção específica de atributos e os bytes originais. O [relatório da correção](RELATORIO_CORRECAO_CSV_ACADEMICO.md) registra os ensaios. As comparações com HEAD, falhas e capturas desta auditoria descrevem a base de 14/11 acima, não a main após o merge. As demais limitações não foram encerradas por essa correção.

**Atualização posterior — 15/11/2026 (alinhamento EDA ↔ Oracle ↔ dashboard):** a série SIA do Oracle foi recarregada a partir do CSV da EDA, e o treino operacional passou a seguir o protocolo do notebook 02. A seção 10 detalha a mudança. As tabelas das seções 3.3 e 9 descrevem o estado de 14/11.

## 1. Parecer e limites

A arquitetura existente comporta as duas trilhas e **não há necessidade técnica demonstrada de reconstruir a pipeline**. As funções puras de validação, previsão e índice já oferecem os principais pontos de separação necessários. Há, entretanto, impedimentos para declarar publicação consistente, reprodução em clone limpo e atendimento integral à entrega.

| Prioridade | Achado | Consequência |
| --- | --- | --- |
| P0 | Previsões e índice substituídos com commits independentes | Falha entre etapas publica produtos de execuções diferentes. |
| P0 histórico, resolvido no PR #3 | CSV local CRLF íntegro, mas blob Git LF incompatível com hash fixo na versão auditada | A versão auditada falhava na qualidade e na primeira célula de dados da EDA; a correção de bytes já integra a main no commit 70d93f0. |
| P0 | Enunciado exige 3–5 integrantes; README identifica dois e revisado contém placeholders | Composição da equipe não atende à evidência disponível, salvo exceção formal. |
| P0 | PDF único e vídeo obrigatório ainda sem artefato/link final localizado | Entrega acadêmica não está demonstrada pelos arquivos examinados. |
| P1 | README revisado local não versionado, instruções acadêmicas incompletas | Avaliador recebe documentação antiga e não tem roteiro completo. |
| P1 | Diferenças CSV/Oracle e vínculo modelo → previsão → índice não resolvidos | Não afirmar equivalência das fontes nem impacto assistencial validado. |
| P1 | Ambientes separados, sem instalação independente validada | Pins e versões observadas não bastam para garantir reprodução integral. |

P0 significa resolver antes da operação/entrega a que o achado se refere; P1 significa necessário à documentação e validação final; P2 identifica evolução opcional.

**Executado neste lote:** leitura de código/documentação/metadados, comparação de bytes e Git, validação estrutural dos notebooks e **180 testes locais aprovados**. Não houve acesso Oracle, rede, ingestão, treinamento, inferência, execução de células, instalação de bibliotecas, inicialização de serviços, commit, push ou merge.

**Preservação no encerramento da auditoria inicial:** 148 arquivos rastreados e o README revisado local, total de 149 identidades SHA-256 comparadas antes/depois, além do índice Git. Isso inclui fonte acadêmica, notebooks, modelos, métricas, código da API/React e os sete módulos auditados. Naquele lote, apenas este relatório e novas evidências nesta pasta foram produzidos. O CSV já aparecia modificado e o README revisado já aparecia não rastreado no início; esse estado não foi corrigido ou preparado para commit. O complemento documental autorizado posteriormente está registrado na seção 4.2, com evidência própria; os manifestos iniciais permanecem históricos.

### Referência oficial usada

O enunciado **GS 2026.2 — CitizenTech** foi fornecido integralmente pela responsável nesta conversa. A matriz da seção 8 usa esse conteúdo, incluindo as regras de equipe, PDF e vídeo. A ausência do enunciado local registrada nas auditorias anteriores é histórica: já há conteúdo disponível para esta comparação, embora não exista cópia oficial local identificada.

O template indicado no enunciado é [FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI). Não foi consultado pela rede; sua estrutura, a plataforma FIAP, as permissões do GitHub e a disponibilidade de vídeo/deploy não foram verificados. Não se deduz prazo oficial das datas narradas nos READMEs: o enunciado remete ao prazo na plataforma.

## 2. Diagnóstico consolidado da pipeline

As referências abaixo indicam arquivo e linha da cópia auditada. Código e contratos públicos não foram alterados.

| Etapa / referência | Contrato observado | Compatibilidade e limite |
| --- | --- | --- |
| [pipeline.py](../src/pipeline.py), 22–44 | Ingestão → limpar → treino(painel) → índice; retorna resumo | Encadeamento válido, mas efeitos de escrita não formam uma publicação única. O atalho overnight tem efeitos operacionais. |
| [limpar.py](../src/tratamento/limpar.py), 15–52 | DataFrame ou leitor injetado; sem escrita; entrega painel preparado | Sem fonte injetada, lê Oracle. Recorte padrão usa mínimo numérico em PR/BR e lista explícita no Sudoeste. |
| [painel.py](../src/tratamento/painel.py), 23–35, 134–149, 373–385 | Código IBGE7, município, ano_mes, atendimentos, cadastro, flag; cópia validada/ordenada | Rejeita ausências quantitativas, duplicatas, simulação, lacunas e cadastro inválido; não imputa. Proporção de idosos em 0–1 e oferta por 10 mil coerente. |
| [treino.py](../src/modelo/treino.py), 19–75 | Recebe painel; avaliação/previsão; por padrão persiste modelos, métricas e previsões | Retorna só métricas, inclusive com persistir=False. O orquestrador não recebe por essa interface as previsões calculadas. |
| [validacao_temporal.py](../src/modelo/validacao_temporal.py), 150–267 | ResultadoTemporal com métricas, previsões e artefatos | Exige 9+ meses consecutivos, lookback 3/horizonte 3. Holdout final de 3 meses; scaler retrospectivo só no treino; ajuste prospectivo novo com histórico observado completo. |
| [indice.py](../src/indice.py), 83–209 | Previsões + cadastro + painel; exige exatamente três meses futuros por município | Confere cobertura, nomes, atributos, flags, finitude e horizonte; soma previsões e calcula índice relativo. Não certifica necessidade clínica. |
| [indice.py](../src/indice.py), 212–255 | Adaptador operacional relê as três fontes e grava; injeção só com persistir=False | Relê dados depois de o treino já ter persistido, podendo usar outro estado do banco. |
| [persistencia.py](../src/db/persistencia.py), 273–290, 307–338, 357–424 | Leitores e gravadores dos contratos atuais | Previsões e índice são substituições integrais separadas; sem rodada comum persistida. |

A grade acadêmica não é entrada intercambiável do painel operacional: o CSV usa código IBGE6 textual, mês de processamento, quantidade aprovada e status; o painel operacional usa código IBGE7, ano_mes, atendimentos e atributos municipais. Renomear colunas ou completar o dígito municipal não resolve a diferença de semântica, cobertura, referência temporal e proveniência.

Sem catálogo municipal e calendário esperados explícitos, a validação operacional confere o intervalo observado e a guarda do recorte; não autentica a identidade dos 399 municípios nem detecta automaticamente meses inteiramente ausentes nas bordas. Uma grade estruturalmente válida também pode conter zeros históricos cuja origem ainda não foi conciliada.

O índice restringe os códigos à UF 41 em indice.py:44–53, enquanto os adaptadores de recorte também reconhecem brasil. Isso é compatível com o produto atual do Paraná; RECORTE=brasil não deve ser apresentado como treinamento/índice nacional funcional apenas por permitir cadastro nacional. O recorte e a referência temporal precisam ser definidos coerentemente antes de uma execução operacional futura.

O modelo principal é LSTM quando executada; com TensorFlow ausente, é Ridge explicitamente declarada. O código não promove automaticamente o melhor modelo pelo MAE. Isso deve ser descrito como comportamento, e a seleção de modelos é evolução opcional. Esta auditoria não reavaliou métricas nem realizou ajustes sintéticos ou operacionais.

### 2.1 Falhas de consistência comprovadas pelo código

**P-01 — publicação parcial, alta.** Em persistencia.py:380–391, a previsão recebe DELETE/INSERT/commit em conexão própria. Em 411–423, o índice recebe outro DELETE/INSERT/commit. Entre esses commits, ou após falha do índice, ficam previsões novas e índice anterior. Rollback da segunda operação não desfaz a primeira já confirmada. Timestamps gerados separadamente não estabelecem identidade comum.

**P-02 — insumos relidos, alta.** indice.py:236–239 relê previsões, municípios e painel depois do treinamento. As previsões em memória usadas no treinamento deixam de ser o objeto que alimenta diretamente o índice. Outra execução ou alteração concorrente do cadastro/SIA pode interferir. Metadados em DataFrame.attrs não são persistidos pelos INSERTs do índice.

**P-03 — arquivos antecipam o banco, alta.** treino.py:58–74 escreve joblib, eventual Keras e metricas.json antes de gravar previsões; o log também tem operação própria. Falha no banco deixa artefatos novos com produtos antigos. Falha do log após commit pode sinalizar erro de etapa embora os dados já tenham sido gravados. Não se deve repetir a publicação cegamente por uma falha de log.

**P-04 — contratos dos gravadores são assimétricos, média.** gravar_predicoes valida valores finitos e não negativos, preservando baseline zero e NULL, mas não garante grade/identidade completa; lote vazio retorna 0 e conserva previsões anteriores. gravar_indice não possui guarda equivalente para lote vazio/domínios: um DataFrame vazio alcança DELETE e, se as operações seguintes terminarem, confirma índice vazio. As guardas dos produtores atuais reduzem o risco, mas não protegem chamadas diretas.

**P-05 — leituras da API podem misturar estados, alta.** [dados.py](../src/api/dados.py):300–315 lê índice, previsões, painel e cadastro em chamadas separadas; _ler_sql também abre conexões próprias. A validação em 194–277 confere vários domínios e cadastro, mas aceita previsões vazias e não exige horizonte completo nem demanda_3m igual à soma das previsões. Assim, pode aceitar índice antigo com previsões novas válidas. Mesmo um commit único no produtor não impede que as consultas da API atravessem esse commit.

Não se inspecionou nem alterou o funcionamento da dashboard React. A API foi examinada em leitura apenas para entender o consumo desses contratos.

### 2.2 Correção mínima proposta — especificação, não implementada

Preservar as funções puras e concentrar a mudança futura na orquestração/persistência da aplicação, sem migração de schema ou alteração do contrato da API:

1. Preparar um conjunto conferido de painel/cadastro e obter o ResultadoTemporal completo por avaliar_e_prever. Manter a compatibilidade de treino.executar para os demais chamadores; não basta usar seu retorno atual de métricas.
2. Calcular o índice com aquelas mesmas previsões em memória e os mesmos insumos. Não reler as previsões recém-publicadas como etapa intermediária.
3. Validar os dois lotes antes de qualquer DML: não vazios, chaves únicas, mesmos municípios, três meses futuros esperados, flags e domínios válidos, cobertura completa e soma coerente. Validar limites e precisão do schema existente: previsões e demandas usam NUMBER(14,4), índice NUMBER(6,1). A comparação do que será persistido precisa de regra explícita para as quatro casas; igualdade exata entre floats sem essa regra não é critério adequado.
4. Especificar uma operação conjunta, por exemplo publicar_predicoes_e_indice, que receba lotes já preparados e use uma conexão, autocommit desabilitado, uma transação, um commit e rollback conjunto em qualquer falha. Os comandos internos não podem abrir conexão ou confirmar separadamente. Usar DML nas tabelas derivadas existentes; não executar DDL/TRUNCATE ou alterar históricos SIA/cadastro.
5. Preparar os artefatos de modelo/métricas em destino novo antes da publicação; definir promoção e recuperação explícitas. Banco e filesystem não compartilham automaticamente uma transação. Uma falha após commit e antes da promoção deve manter a operação suspensa até a conferência, sem alegar sucesso ou atualizar métricas silenciosamente.
6. Garantir um único publicador e impedir mudanças concorrentes dos insumos durante a rodada. Um lock apenas no processo Python não cobre outros processos/máquinas.
7. Enquanto a API permanecer com leituras separadas, prever janela operacional com suspensão e drenagem de leitores durante a publicação e a promoção dos artefatos. Só retomar após conferir os produtos. Sem essa condição, a proposta não garante coerência da resposta servida.

Essa correção impede estados parcialmente confirmados entre as duas tabelas quando executada no limite transacional proposto. Não recupera linhagem dos resultados legados, não resolve as fontes e não cria atomicidade entre Oracle e arquivos.

Um identificador de rodada e sidecar são desejáveis para rastreabilidade posterior. Já existe o verificador opt-in [rastreabilidade_operacional.py](../scripts/auditoria/rastreabilidade_operacional.py) e proposta em [CONTRATO_DADOS_E_INTERPRETACAO.md](CONTRATO_DADOS_E_INTERPRETACAO.md), linhas 9–28. Eles não estão integrados ao produtor/consumidor. Criar UUID isolado ou igualar horários não substitui a transação nem comprova execução.

**Aceite futuro, em mocks e sem treino:** lote inválido não produz DELETE; sucesso usa um único commit; falha na inserção de qualquer tabela gera rollback; lote vazio bloqueia; não há releitura de previsões; falhas de log/artefato não provocam republicação automática. A leitura atravessando commit exige tratamento próprio em evolução posterior da API ou a restrição operacional descrita. Nenhuma dessas mudanças foi implementada neste lote.

## 3. CSV acadêmico, manifesto e divergência Oracle

### 3.1 Integridade local confirmada

| Item | Resultado |
| --- | --- |
| Fonte local | 720.910 bytes; 14.293 quebras CRLF, incluindo cabeçalho |
| SHA-256 da fonte | 376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1 |
| Grade | 14.292 registros; 397 municípios; 36 meses, set/2023–ago/2026 |
| Quantidade | 10.658 positivos; 3.634 ausências; nenhum zero numérico observado |
| Chaves duplicadas | 0 |
| Municípios elegíveis ao experimento principal | 197, conforme critérios originais |
| Derivado | 3.818.347 bytes; SHA-256 bfc8deec8241f2736a6ef6b74752597de1aef894a16d44da3f55476bae557c60 |
| Script e manifesto | Hash do script confere; hash do derivado confere; manifesto recalculado, após serialização JSON, igual ao salvo |
| Preservação | Nenhum valor, ordem ou ausência da fonte alterado |

O script [qualidade_datasus_csv.py](../scripts/qualidade_datasus_csv.py):108–127 exige hash e tamanho exatos e valida dimensões/status/calendário. A transformação conserva campos originais e não normaliza a fonte. O modo --validar-apenas não grava; a geração só aceita diretório novo. Os 14 testes de qualidade passaram, incluindo recusa de sobrescrita, preservação dos campos e rejeição de fonte divergente.

### 3.2 Impedimento em clone limpo: representação CRLF/LF

| Representação | Bytes | SHA-256 |
| --- | --- | --- |
| Trabalho local, CRLF | 720.910 | 376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1 |
| Blob de HEAD, LF | 706.617 | 7754032ef6f02b4b1f6cd1f560ee19094c3257ea57c67e752c3696ed132d4dd8 |

A diferença é de **14.293 bytes**, exatamente um CR por linha. A comparação em memória comprovou HEAD == local substituindo apenas CRLF por LF. Não há evidência de mudança dos valores.

Na base auditada de 14/11, [.gitattributes](../.gitattributes):1 impunha text=auto eol=lf e ainda não havia a exceção específica do CSV. git ls-files --eol informava i/lf e w/crlf para a fonte; core.autocrlf=true não eliminava a regra explícita. A chamada do validador sobre os bytes do blob daquela HEAD falhou com “Fonte divergente: tamanho ou SHA-256 diferente da referência.” A célula EDA eda-dados-codigo também fixa o hash CRLF. Logo, todos os caminhos estarem no Git não basta para reproduzir a EDA.

**Encaminhamento histórico, atendido posteriormente pelo PR #3:** decidir explicitamente o contrato de representação. A opção de menor impacto nos resultados existentes é preservar os bytes CRLF da fonte autorizada no Git, com atributo específico que impeça conversão e incorporação consciente do blob correto. Alterar apenas .gitattributes não corrige o blob LF já registrado. A alternativa é validar separadamente a representação Git e a fonte original, revendo guardas/manifestos de forma documentada; não retirar hashes nem aceitar diferenças silenciosamente. Nenhuma opção foi aplicada nem houve staging naquela auditoria; a preservação dos bytes originais foi adotada e incorporada à main no commit `70d93f0`.

### 3.3 Oracle: evidência histórica, não nova consulta

Os números abaixo provêm das auditorias anteriores preservadas em [AUDITORIA_CONSOLIDADA_DADOS.md](AUDITORIA_CONSOLIDADA_DADOS.md), seções K.2–K.3 e L, e do [contrato](CONTRATO_DADOS_E_INTERPRETACAO.md):30–36. Não descrevem uma leitura atual do banco.

| Comparação histórica | Quantidade |
| --- | --- |
| Oracle SIA | 14.364 linhas; 399 municípios; 36 competências; 3.910 zeros; nenhum NULL na quantidade |
| CSV acadêmico | 14.292 linhas; 397 municípios; 36 competências; 3.634 ausências; zero zeros observados |
| Pares numericamente iguais | 9.112 |
| Positivos diferentes nas duas fontes | 1.342 |
| Positivo CSV / zero Oracle | 204 |
| Ausência CSV / zero Oracle | 3.634 |
| Somente Oracle | 72: Flórida e Rio Bom, 36 meses cada |
| Divergências numéricas observadas | 1.546 pares = 1.342 + 204, em 235 municípios |
| Diferença nesses pares | CSV − Oracle = 18.679 procedimentos |

As classes cobrem 14.292 pares comuns; os 72 exclusivos completam 14.364. As 3.634 ausências não entram como diferença numérica calculada. Os 3.910 zeros Oracle se decompõem em 3.634 + 204 + 72, o que impede transformar todos em NULL com base só no CSV.

O CSV declara mês de processamento/residência; o extrator operacional atual exige PA_CMP, PA_QTDAPR e PA_MUNPCN. Há ainda ressalvas sobre instrumento de registro, município de referência e universo do arquivo estadual PAPR. Os arquivos/manifestos antecedentes suficientes para provar a causa individual não estão disponíveis. Revisões, produção realizada fora do PR e diferenças de filtros permanecem hipóteses, não explicações demonstradas.

**Situação em 14/11: não conciliado.** (Em 15/11 a série Oracle foi substituída pela do CSV, conforme a seção 10; as causas da divergência antiga continuam sem comprovação.) Não converter ausências em zero, não substituir o Oracle pelo CSV e não deduzir equivalência por códigos/competências coincidentes. As métricas operacionais históricas e o experimento LSTM acadêmico continuam distintos.

As divergências estão registradas na auditoria consolidada, no contrato, em [qualidade_datasus_csv.md](qualidade_datasus_csv.md):212–230 e no README revisado:144–146, 321–327. O revisado as resume, mas ainda não apresenta a tabela completa nem o inventário Oracle de 36 meses observado na auditoria: mantém a carga de 12 meses apenas como histórico de 10/11. O README original não explica adequadamente a trilha acadêmica.

## 4. README: comparação, lacunas e links

[README.md](../README.md) permanece o documento raiz versionado. [README_FisioMAPA_revisado.md](../README_FisioMAPA_revisado.md) existe no diretório de trabalho e **não está rastreado**. Não substituiu o README original nem foi incluído no índice. Permaneceu sem edição durante a auditoria inicial e recebeu somente o complemento documental autorizado descrito na seção 4.2. As linhas da tabela abaixo referem-se à versão examinada na auditoria inicial.

| Tema | Original | Revisado e correção preparada |
| --- | --- | --- |
| Apresentação | ReabMap PR e “onde a fisioterapia deve faltar”, 7–8 | FisioMAPA e interpretação mais cautelosa, 7–54; adequado preservar a distinção entre pressão relativa e necessidade clínica. |
| Problema/público | Gestores e serviços explícitos, 39–49 | Objetivo presente, mas falta descrever claramente beneficiários diretos/indiretos, fluxo de decisão e atores. |
| Equipe | Dois integrantes nomeados, 14–15 | Cinco placeholders, 17–21; preencher apenas composição real e resolver regra de 3–5. |
| Fontes/limites | “Não há CSV em nenhuma etapa”, 140, e narrativa 387 incompatíveis com a academia | Duas trilhas, ausências e divergência descritas, 70–85 e 142–146. Distinguir produção de pessoas/demanda. |
| Arquitetura | Apenas operação, 339–357 | Duas trilhas e Mermaid, 87–118; acrescentar limite de publicação e rastreabilidade como pendências. |
| Pastas | Omite data/eda, qualidade e requirements específicos, 365–387 | Estrutura resumida corresponde aos diretórios atuais, 274–309. Caminhos de fonte/derivado/manifesto existem e estão no Git. |
| Histórico/integração | Marcos 0.1.0–0.2.3, 411–417 | Inclui integração 93b4e22, 343; merge confirmado no Git local, sem verificação remota. |
| Evoluções | Limitações dispersas | Seção 10.3 e documento próprio, 331–335; propostas devem continuar identificadas como futuras. |
| Notebooks | Sem roteiro acadêmico suficiente | Lista artefatos/requirements, 236–252, mas faltam sequência de validação, Python, ambiente e seleção de kernel. |
| Requirements/Python | Setup geral sem versão de Python | Quatro arquivos mencionados; não informa 3.14.4 EDA, 3.11.9 ML e 3.12 do container/API. |
| API/frontend | Comandos também induzem criação de schema e pipeline, 61–63 e 409 | Serviços separados, 180–234; usar requirements-api.txt no exemplo mínimo, em vez do geral em 194. Não alterar arquivos React. |
| Testes/evidências | Baterias dirigidas, 393–396 | “56 testes” em 315 não resume os quatro lotes: 56 identifica Bloco 3A no registro de melhorias; lote 4 documenta 23. Identificar lote, comando e evidência, sem somar execuções históricas. |
| Interface | Afirmações de funcionamento e mês preliminar, 330–337, com ressalva posterior contraditória | Reservas para outra frente, 260–268; manter pendentes até a frente responsável fornecer evidências. |
| ODS/FIAP | ODS 3/meta 3.8 e ODS 10, 361–362 | ODS presentes em 354; falta método de medir impacto e checklist de PDF/vídeo/template/equipe. |
| Entrega | URL de repositório antiga, vídeo por preencher, 421–423 | Outra URL em 358 e placeholders de vídeo/demo; definir referência canônica e conferir acesso antes da entrega. |

### 4.1 Conferência de caminhos e links

Foram examinadas **89 ocorrências de links internos Markdown/HTML** dos documentos rastreados e do README revisado. Nenhum destino local ou âncora do revisado falhou na conferência estática. Os caminhos dos dois READMEs, seus scripts e diretórios descritos também foram confrontados com a árvore local; abreviações como recorte.py nas tabelas são nomes de módulos, não caminhos a partir da raiz.

Problemas atuais:

- README.md:152 aponta para logs/ingestao_parana_overnight.log, inexistente localmente e excluído do Git. Deve ser descrito como saída gerada quando existir, sem prometer evidência disponível no clone.
- CONTRATO_DADOS_E_INTERPRETACAO.md:36 usa a âncora antiga da seção K. O título atual acrescenta “— registro histórico”; a âncora não corresponde mais. Corrigir depois o link para o título atual ou um identificador estável.
- AUDITORIA_CONSOLIDADA_DADOS.md:604 aponta para inventario_entrega.json do lote 4: existe localmente, mas não está no Git. O link quebra no clone. As referências textuais a outras evidências em data/auditoria* e logs/ também precisam ser rotuladas como locais/históricas.

Há ainda uma dependência de futura troca do README: web/README.md:7 aponta para #iniciar-o-painel-fisiomapa, âncora presente no original e ausente no revisado. Caso o revisado venha a ser adotado, preservar a âncora no README raiz evita alterar o arquivo da outra frente. No estado atual esse link funciona.

URLs externas, convites/visibilidade do GitHub, domínio e vídeo não foram acessados. Os dois nomes de repositório diferentes exigem decisão da equipe, sem inferência de que um deles esteja acessível.

### 4.2 Complemento — preservação das reservas da dashboard

Em 14/11/2026, a responsável determinou a preservação da finalidade das seções 8.1–8.3 do README revisado. A implementação, a validação funcional e a documentação da dashboard React continuam atribuídas à outra frente. Foram mantidos os textos preexistentes, acrescentadas a identificação explícita da reserva em 8.3 e a regra de aceite documental, sem preencher funcionalidades, resultados de testes, capturas ou URLs.

| Seção do README revisado | Estado final deste complemento | Informações aguardadas da frente responsável |
| --- | --- | --- |
| 8.1 — Funcionalidades e contrato visual | **Reservada — pendente de complementação pela frente da dashboard** | Funcionalidades efetivamente disponíveis; filtros, mapa, indicadores, séries e previsões; tratamento visual de ausências e erros, conferidos na aplicação. |
| 8.2 — Evidências da dashboard | **Reservada — pendente de complementação pela frente da dashboard** | Evidências de testes integrados e capturas reais; data, ambiente, versão ou commit e origem dos dados. |
| 8.3 — Publicação e demonstração | **Reservada — pendente de complementação pela frente da dashboard** | URL de demonstração quando validada; estado do serviço, ambiente, versão e evidências da verificação. Configuração de infraestrutura não comprova implantação bem-sucedida. |

O Painel de Confiabilidade Territorial foi documentado na seção acadêmica 7.1 do README revisado, com referência à seção 21.6 do notebook LSTM. A descrição distingue sua implementação acadêmica de execução interativa validada, preserva a separação dos 197 municípios do teste principal e dos 18 complementares e não afirma integração ao React. Notebook, dados, métricas e resultados não foram alterados ou executados neste complemento.

**Critério de aceite:** a revisão documental pode ser concluída sem preencher as três reservas. **O README definitivo somente poderá ser aprovado após a incorporação das evidências fornecidas pela frente responsável e a conferência de sua consistência com a aplicação.** As reservas permanecem identificadas até esse recebimento.

Este complemento altera somente o README revisado e este relatório e cria [uma evidência complementar de preservação](evidencias_auditoria_gs_2026_2/complemento_reservas_dashboard.json). Os manifestos anteriores registram o encerramento da auditoria inicial e não foram reescritos para simular preservação integral do README após esta edição autorizada. A verificação complementar é estática, sem novos testes funcionais ou repetição das 180 execuções locais já registradas.

## 5. Reprodutibilidade e compatibilidade dos requirements

### 5.1 Ambientes distintos

| Ambiente | Python / bibliotecas observadas ou declaradas | Avaliação |
| --- | --- | --- |
| Operacional geral | requirements.txt com limites inferiores; sem Python declarado | Não é lock. Inclui TensorFlow, ingestão, ML, gráficos e API no mesmo arquivo. Não garante reprodução de métricas antigas. |
| API | Dockerfile:14 usa Python 3.12; requirements-api.txt reduzido | Imports da API examinados são cobertos; não há conflito direto demonstrado com intervalos do geral. Container/instalação/API não executados. |
| EDA | Python 3.14.4; pandas 3.0.2, NumPy 2.4.4, Matplotlib 3.10.9, IPython 9.13.0, nbformat 5.10.4, nbclient 0.10.4, ipykernel 7.2.0, jupyter-client 8.8.0 | Pins conferem com metadados do intérprete usado. Validação estrutural e testes passam; clone continua bloqueado pelo CSV. |
| ML acadêmico | Python 3.11.9; NumPy 2.4.6, pandas 3.1.1, TF 2.21.0, sklearn 1.9.1, Plotly 7.1.0 e demais pins no arquivo específico | Inventário histórico/local anterior, não instalação independente. Não importar TF, executar notebook ou instalar para conferir neste lote. |

EDA e ML **não devem ser instalados como se fossem um único conjunto**: os pins divergem em NumPy, pandas, nbformat, IPython, kernel e jupyter-client. Isso não prova incompatibilidade de cada ambiente isolado.

O Python atual desta auditoria é 3.14.4; os pacotes instalados relevantes respeitam seus requisitos locais de versão de Python. TensorFlow, FastAPI, pyreaddbc, dbfread e anywidget não estão instalados nesse intérprete; sklearn é 1.8.0 e Plotly 5.22.0, diferentes dos pins ML. Esse intérprete não valida o ambiente ML/API e não deve receber instalações para substituir os ambientes consolidados. Disponibilidade de wheels, resolução de dependências transitivas e compatibilidade de todas as versões por plataforma não foram consultadas pela rede.

### 5.2 Lacunas concretas

- requirements.txt não inclui nbformat/nbclient/ipykernel nem os recursos Plotly/widgets/anywidget usados pelo notebook ML. Portanto, instalar só o arquivo geral não fornece a reprodução acadêmica completa.
- requirements-notebooks-eda.txt cobre os imports e o executor EDA examinados. Os inputs e módulos necessários estão em HEAD: dois notebooks, fonte, derivado, manifesto, qualidade, suficiencia_eda, catálogo regional e fontes textuais de metadados. Não falta módulo QD-01 na revisão atual.
- requirements-notebooks-ml.txt cobre os imports científicos/interativos identificados; não declara nbclient. Isso é lacuna se a equipe adotar execução automatizada por nbclient, não dependência obrigatória do notebook aberto em frontend já disponível.
- Nenhum requirements acadêmico declara JupyterLab/Notebook como frontend. É necessário documentar o frontend escolhido ou o uso de executor já declarado, além do registro do kernel. Apenas ipykernel não fornece automaticamente um comando de interface gráfica.
- Os pins não travam dependências transitivas. O geral e o arquivo API usam apenas mínimos, permitindo variação entre instalações. Não foi demonstrado conflito inevitável entre esses intervalos.
- Uvicorn no geral e uvicorn[standard] no API diferem nos extras, sem incompatibilidade direta comprovada.
- Seaborn e pyarrow não tiveram uso direto localizado no código ativo auditado ou nos imports dos notebooks. São candidatos a rever no arquivo geral em outro lote, sem remoção neste. Matplotlib é necessário à EDA; não confundir dependência acadêmica com runtime da API.
- O legado Streamlit importa streamlit/folium/streamlit_folium/plotly, ausentes do geral. Como está arquivado e não é o caminho oficial, documentar seu ambiente opcional se houver intenção de executá-lo; não acrescentar essas dependências à API.

### 5.3 Kernels, caminhos e executores

A EDA declara kernel python3 e Python 3.14.4; a LSTM declara fisiomapa-ml / “Python 3.11 (FisioMAPA ML)” e Python 3.11.9. O registro de um kernel no computador de origem não acompanha o clone. Documentar como associar cada ambiente ao nome de kernel esperado, sem modificar os kernels desta máquina.

As células de carga localizam a raiz procurando o CSV entre diretório atual e ancestrais, permitindo raiz ou notebooks/. Não foi encontrado caminho absoluto de dados necessário nessas células. A expressão /Users/ e /home/ da célula ML 9236d4d5 é um padrão de detecção de caminhos, não um caminho obrigatório.

O arquivo data/iniciar_ingestao_noturna.ps1:1–5 contém caminho fixo de outra máquina e executa ingestão. É launcher histórico operacional, não requisito dos notebooks. scripts/iniciar_ingestao_overnight.ps1 resolve a raiz relativa, mas continua operacional e dependente de .venv.

**Não oferecer o runner histórico como comando inofensivo.** reproduzir_eda.py:91 seleciona kernel python3 e :123 regrava o notebook original, além de saídas no lote 2. conciliar_fontes.py e diagnostico_lote3.py dependem de exportações Oracle locais ignoradas e escrevem saídas. Não foram executados. Testes de auditorias antigas que leem backups/exportações não são bateria universal de clone.

O validador estrutural validar_entrega_notebooks.py é seguro com saída nova, porém seu indicador clone_head_suficiente_para_eda verifica presença de caminhos, não compatibilidade de bytes do CSV. Ele retornou todos os insumos presentes na versão auditada, sem remover o impedimento CRLF/LF então existente; a correção de bytes foi integrada posteriormente pelo PR #3.

### 5.4 Roteiro a incluir na documentação final

Com o contrato de bytes corrigido pelo PR #3, mantém-se o roteiro: checkout identificado → escolha do Python/ambiente específico → requirements correspondente → associação do kernel → validação da fonte/manifesto → testes locais → abertura/execução da EDA em cópia → leitura dos resultados e limitações. Para LSTM, separar inspeção de outputs de nova execução de treino, que requer autorização e evidência próprias.

Comandos de **validação**, já usados ou equivalentes neste lote, a partir da raiz:

~~~powershell
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
python -B -X utf8 -m unittest discover -s tests -p test_suficiencia_eda.py -v
python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py
~~~

Esses comandos não corrigem um blob LF incompatível; sobre a fonte recebida diretamente da HEAD auditada em 14/11, as guardas de hash falhavam. Esse blob foi substituído na main pela correção integrada no PR #3. Na auditoria original não foi feita clonagem, instalação nova ou reexecução da EDA para afirmar reprodução integral.

## 6. .gitignore e inventário de higiene

Somente inventário e diagnóstico; nenhum item abaixo foi excluído, movido ou renomeado.

| Item | Situação constatada / orientação posterior |
| --- | --- |
| Segredos | .env e src/api/.env excluídos; exemplos são rastreados. Não há arquivo de credencial real identificado no inventário de nomes rastreados. Conteúdo do .env efetivo não foi aberto. Isso não é varredura de segredos em todo o histórico Git. |
| CSV acadêmico | Exceções específicas nas linhas 21–22 mantêm fonte e derivado versionados; manifesto também rastreado. A descrição histórica de “derivado ignorado/não rastreado” em documentos anteriores não representa o Git atual. |
| Evidências anteriores | data/auditoria_20261114_lote*/ e /logs/ ignorados. Preserva backups/exports locais, mas exclui comprovações citadas nos documentos do clone. Selecionar resumos sanitizados para distribuição; não liberar todos os exports. |
| Cache pytest | .pytest_cache/ sem regra explícita; acesso negado ao inspecionar essa pasta. Não se forçou acesso nem se alteraram permissões. Recomendar ignore em lote próprio. |
| Ambientes | .venv/ e venv/ cobertos; nomes alternativos .venv-* não cobertos na raiz. Não foram criados ambientes. |
| Modelos | .keras/.h5/.pt/.onnx ignorados; joblib leve e metricas.json rastreados intencionalmente. A ausência de regra ampla joblib não torna o artefato consolidado lixo. Não desserializado. |
| Snapshot/frontend | web/.gitignore:14 exclui public/data/snapshot.json. Não há snapshot rastreado; o exportador é código versionado, não evidência de snapshot disponível. Nenhuma alteração no frontend. |
| Temporários/dados pesados | DBC/DBF, cache, parquet, zip, part, logs e checkpoints contemplados. Não foi localizado backup .bak/.orig nem PDF/vídeo final rastreado. |

### Duplicatas exatas

A comparação SHA-256 dos 148 arquivos rastreados encontrou **um par não vazio** idêntico:

- scripts/oracle/01_criar_tabelas.sql e src/db/schema.sql, 5.110 bytes, SHA-256 f9beac62f31a9c97eee76314cd7ecb48d58391c6fd060c3065ed9bd0fbd83c46. Duplicação de DDL com risco de divergência futura; definir fonte canônica e verificação de sincronismo depois, sem eliminar agora.
- Seis arquivos vazios iguais: models/.gitkeep e cinco __init__.py em dashboard/db/ingestao/modelo/tratamento. São marcadores convencionais; não são evidência de obsolescência.

README original e revisado são versões diferentes, não duplicatas exatas. Backups locais de notebooks, código e documentação nos lotes 2–4 têm bytes diferentes dos arquivos ativos e valor histórico. Nenhum backup foi encontrado rastreado. O inventário de nomes reúne 15 arquivos de backup/runtime/log/PID, todos fora do índice, com caminhos e tamanhos na evidência específica.

### Obsolescência e redundância candidatas

- src/dashboard/ é legado explicitamente documentado e coberto por regressões; preservar. Não importar app.py para simples inspeção, pois seu legado tem leituras operacionais.
- data/iniciar_ingestao_noturna.ps1 e scripts/iniciar_ingestao_overnight.ps1 são launchers distintos; o primeiro tem caminho absoluto antigo. Não são cópias exatas nem devem ser executados neste lote.
- Documentos de auditoria e qualidade acumulam estados históricos anteriores ao merge. Há referências a arquivos “não rastreados” hoje versionados, a derivado “ignorado” hoje excepcionado, e à ausência do enunciado hoje fornecido. Acrescentar uma síntese vigente em revisão posterior, preservando os registros históricos.
- AWS_COLOCAR.md e infra/ contêm documentação/configuração de implantação; não são prova de disponibilidade de serviço nem candidatos a exclusão automática.
- Assets de scaffold e código legado de outras frentes não foram classificados como removíveis. Ausência de referência localizada não autoriza retirar arquivos.

Foram identificados quatro diretórios vazios no runtime Jupyter do lote 2: profile_default/db, log, pid e security. São locais e não versionados. A recursão de higiene excluiu .git, ambientes, node_modules, caches Python/pytest e .aws; não afirma inventário do conteúdo dessas áreas.

## 7. Validação executada e evidências

| Suíte local existente | Testes aprovados |
| --- | ---: |
| test_qualidade_datasus_csv.py | 14 |
| test_suficiencia_eda.py | 8 |
| test_painel_validacao.py | 40 |
| test_painel_cadastro.py | 11 |
| test_painel_historico.py | 11 |
| test_painel_limites.py | 35 |
| test_painel_tratamento.py | 9 |
| test_painel_leitura.py | 7 |
| test_indice_auditoria.py | 32 |
| test_integracao_persistencia.py | 13 |
| **Total desta execução** | **180** |

Zero falhas/erros nessas suítes. Testes de persistência usam conexões falsas. O processo de teste teve bloqueios adicionais para conexão de rede, abertura de .env e importação TensorFlow; a suíte de qualidade também usa CLI local/arquivos temporários. Não se executaram test_ml_temporal.py, API integrada, frontend, ingestão ou a descoberta indiscriminada de todos os testes.

Verificações adicionais:

- AST de **75 arquivos Python rastreados**, sem erro, sem importar/executar esses módulos.
- JSON/nbformat/AST de **48 células Python** dos notebooks: EDA 48 células totais/15 Python; ML 93 totais/33 Python.
- EDA conserva 58 outputs e oito PNG; ML conserva 92 outputs.
- Cinco views de widgets ML não possuem estado correspondente salvo. Uma view tem contador nulo; não se declara notebook ML interativo inteiramente reproduzido.
- Todas as dependências de arquivo obrigatórias da EDA estavam na HEAD auditada. O teste específico do blob LF registrou o impedimento de bytes daquele estado, posteriormente resolvido pelo PR #3; presença de caminhos, isoladamente, não certifica reprodução integral.
- Fonte, derivado e hash do script conferem com o manifesto. O manifesto serializado recalculado é igual ao salvo.
- No encerramento da auditoria inicial, os 149 arquivos protegidos e o índice Git permaneceram iguais. A métrica histórica operacional e os resultados acadêmicos não foram recalculados. O complemento documental posterior está discriminado na seção 4.2.

Os 56 testes do Bloco 3A e os 388/177/23 de lotes anteriores são registros de execuções diferentes; não foram somados aos 180 deste lote.

Evidências novas, sem exportações Oracle ou conteúdo de credenciais:

- [estado_inicial.json](evidencias_auditoria_gs_2026_2/estado_inicial.json): HEAD, hashes dos arquivos protegidos e estado inicial.
- [verificacoes.json](evidencias_auditoria_gs_2026_2/verificacoes.json): qualidade, comparação HEAD/local, AST, duplicatas, links e logs das dez suítes.
- [validacao.json](evidencias_auditoria_gs_2026_2/notebooks/validacao.json): estrutura dos notebooks e ausência de execução.
- [inventario_entrega.json](evidencias_auditoria_gs_2026_2/notebooks/inventario_entrega.json): insumos e situação Git atual.
- [inventario_local.json](evidencias_auditoria_gs_2026_2/inventario_local.json): nomes/tamanhos dos backups, temporários e diretórios vazios.
- [reproducao_links.json](evidencias_auditoria_gs_2026_2/reproducao_links.json): dependências EDA e link local fora do Git.
- [fechamento.json](evidencias_auditoria_gs_2026_2/fechamento.json): conferência final de preservação e hashes dos novos artefatos, excluindo a própria identidade.
- [verificar_lote.py](evidencias_auditoria_gs_2026_2/verificar_lote.py): verificador usado; cria arquivo novo e recusa sobrescrever verificacoes.json. Nova execução requer cópia/destino de evidência novo, sem remover os resultados anteriores.

O inventário gerado pelo validador inclui hashes/status de documentação antiga, mas suas sugestões de destinação são genéricas históricas. Ele não autoriza publicação de exportações nem substitui as decisões deste relatório.

## 8. Conformidade com o enunciado fornecido

A matriz distingue evidência de implementação de evidência de entrega. Nenhuma funcionalidade nova foi imposta só por aparecer entre os exemplos do enunciado.

| Exigência GS 2026.2 | Evidência examinada | Situação / ação necessária |
| --- | --- | --- |
| Problema real, público-alvo, justificativa e necessidades | Problema territorial, produção SUS e gestores no README original; limites e objetivo no revisado | Parcial. Explicitar necessidades levantadas, beneficiários diretos/indiretos e justificativa verificável. |
| Atores/ecossistema e ampliação do impacto | Gestores/serviços identificados; contrato de frentes | Parcial. Explicar uso por gestores, papel de comunidades/poder público e condições de ampliação. |
| Dados reais ou demonstração identificada, origem/qualidade/limites | CSV, manifesto, EDA e contratos; Oracle com divergências registradas | Evidência presente com ressalvas. Não certificar toda a proveniência operacional nem equiparar fontes. |
| POC funcional e abordagem recente justificada | Rede neural LSTM acadêmica, EDA, SQL e API/React documentados | Implementação presente; demonstrabilidade integrada atual não verificada. Justificar a LSTM e a comparação com baselines, inclusive seus limites. |
| EDA/visualização/preparação pertinentes | EDA com resultados e oito PNG; dashboard espacial documentada | Evidência descritiva presente; validação interativa da dashboard é da outra frente. |
| Integração SQL/NoSQL/cloud/sensores conforme pertinência | Oracle/SQL e infraestrutura existente | Não é obrigatório implementar todas as tecnologias citadas. Explicar escolhas e não anunciar deploy sem teste. |
| Testes, resultados, limites, segurança/privacidade | Testes locais, documentos e dados agregados; exclusão de .env | Parcial para a solução completa. Separar teste de software, desempenho histórico e impacto real; integração/deploy não certificados aqui. |
| Pelo menos um ODS, contribuição e método de medir impacto | ODS 3/meta 3.8 e ODS 10 | ODS identificados; falta protocolo de impacto. MAE e índice não provam benefício social. |
| Documentação organizada e colaboração interdisciplinar | Contrato de frentes, histórico Git e auditorias | Parcial. Consolidar contribuições reais e relacionar disciplinas às decisões, no PDF. |
| Grupo de 3 a 5 e nomes no README raiz | Original identifica dois; revisado tem cinco placeholders | Pendência objetiva. Resolver composição real ou comprovar exceção formal, sem inventar integrantes. |
| Estrutura/readmes conforme template FIAP | Logo/créditos e árvore do projeto | Não verificado contra template externo. Confronto pendente, sem reorganizar pastas neste lote. |
| Repositório privado, acesso da tutoria e integrantes | Declaração no original e URLs divergentes | Privacidade, colaboradores e convite aceito não verificados. Definir URL canônica e conferir acesso da fiap-tutoria. |
| Prazo oficial e nenhuma alteração depois dele | READMEs narram marcos; enunciado remete à plataforma | Confirmar prazo na plataforma. Não afirmar que 19/11 é o prazo oficial só pelo histórico local. |
| Vídeo obrigatório de até 5 minutos | Placeholder sem link final | Pendente. Demonstração acessível; YouTube não listado se usado. “QUERO CONCORRER” apenas para pódio. |
| PDF único, capa com nomes e turma | Nenhum PDF final localizado | Pendente. Produzir Introdução, Desenvolvimento, Resultados Obtidos ou Esperados e Conclusões. |
| PDF: problema, público, objetivo, funcionamento e tecnologias | Conteúdo parcial em READMEs/docs | Consolidar no artefato exigido e preencher lacunas. |
| PDF: origem/tratamento, códigos principais, testes e visuais | Código, tabelas e gráficos existentes | Selecionar evidências; código em texto legível. Screenshots de código e ZIP não substituem a documentação. |
| PDF: ODS e medição de impacto; todos os links vídeo/repositório | ODS presentes; vídeo/referências pendentes | Completar e conferir acesso de todos os links de correção. |
| Funcional só quando testado; simulados/esperados identificados | Ressalvas presentes, mas narrativas históricas podem confundir | Rotular demonstrações, hipóteses e resultados esperados. Não chamar integridade local ou baixo volume de prova assistencial. |

Uma proposta de medição a documentar, ainda **não realizada**, é avaliar com gestores tarefas como localizar territórios e interpretar ausências, medindo tempo, taxa de conclusão e compreensão das limitações, com amostra/critério definidos. Impacto em acesso à fisioterapia exigiria indicadores externos e acompanhamento, não deriva automaticamente da produção aprovada ou do ranking.

## 9. Próximas ações por prioridade

| Ordem | Ação concreta preparada | Responsabilidade sugerida / aceite |
| --- | --- | --- |
| P0-1 — concluído | Preservação CRLF e exceção de atributos incorporadas à main pelo PR #3, commit 70d93f0 | Hash da fonte e dados tabulares preservados; ensaios de checkout e validadores registrados no relatório da correção. Evidência LF histórica mantida. |
| P0-2 | Preparar pequena alteração de orquestração/publicação conjunta conforme seção 2.2 | Pipeline: mocks de falha/rollback e mesmos insumos; nenhum DDL/API. Até lá, não anunciar publicação consistente ou executar reprocessamento para demonstração. |
| P0-3 | Resolver equipe real e a exigência de 3–5 integrantes | Responsáveis acadêmicos: nomes verdadeiros ou exceção formal, com capa/README consistentes. |
| P0-4 | Produzir PDF único e vídeo obrigatório com links finais | Equipe: conteúdo da rubrica, vídeo ≤5 min acessível, repo privado compartilhado corretamente e prazo confirmado. |
| P1-1 | Revisar o candidato de README sem substituição automática | Documentação: público/impacto, equipe, ambientes/kernels, comandos seguros, divergências, testes por lote e links. Preservar âncora usada pela frente web. |
| P1-2 | Preparar avaliação em cópia limpa e ambientes separados; correção de bytes do CSV já integrada pelo PR #3 | Reprodutibilidade: dependências/plataforma/kernel documentados; testar EDA em cópia sem sobrescrever notebooks históricos. ML em rodada independente autorizada. |
| P1-3 | Distribuir evidência mínima sanitizada e corrigir referências históricas/links | Auditoria: resumos versionáveis e diferenciação entre “existente local” e “em HEAD”; manter exports/backups excluídos. |
| P1-4 | Investigar origem das divergências com antecedentes/filtros verificáveis | Dados: prova semântica por fonte, sem transformar zeros/ausências nem editar o Oracle por comparação de chaves. |
| P1-5 | Receber evidências reais da dashboard e da implantação | Outra frente: capturas/testes/URLs com ambiente e versão; nenhuma alteração React realizada neste lote. |
| P2-1 | Integrar identificação de rodada e snapshots consistentes de leitura | Evolução própria: migrações/contratos/API só em etapa específica; sidecar sozinho não resolve. |
| P2-2 | Rever dependências opcionais, caches e fonte canônica de DDL | Higiene: decisão documentada antes de remover/mover qualquer arquivo. |
| P2-3 | Avaliação robusta de modelos e oferta/impacto | Pesquisa: protocolos justificados; conservar resultados anteriores, sem prometer superioridade da LSTM. |

O próximo lote deve partir deste diagnóstico e de uma cópia de entrega verificável. Não há justificativa para reconstrução integral da pipeline, saneamento de dados sem origem comprovada ou alteração das frentes consolidadas.

## 10. Atualização de 15/11/2026 — alinhamento EDA ↔ Oracle ↔ dashboard

Lote autorizado pela responsável pelo projeto: apagar e recarregar os dados do Oracle para que ingestão e treino sigam as etapas e os resultados da EDA. Trabalho feito em branch local (`feature/alinhamento-eda-oracle-dashboard`), sem push nem PR. Ambiente: Windows 10 Pro 10.0.19045, Python 3.12.10, TensorFlow 2.21.0 e scikit-learn 1.9.1. Horários em America/Sao_Paulo (UTC-3).

| Etapa | O que foi feito | Resultado observado |
| --- | --- | --- |
| Backup | [backup_reabmap.py](../scripts/oracle/backup_reabmap.py) exportou todas as tabelas `REABMAP_*`, com DDL e manifesto SHA-256, para `backups/oracle_20261115_113105/` (ignorado pelo Git) | MUNICIPIO 5.571, SIA 14.364, PREDICAO 1.197, INDICE 399, LOG 184; todas as exportações conferidas |
| Migração | [migrar_alinhamento_eda.py](../src/db/migrar_alinhamento_eda.py): `ATENDIMENTOS` passa a aceitar nulo; nova coluna `STATUS_DADO` com restrição de coerência; `PREVISTO_LSTM` e `MODELO_PRINCIPAL` em `REABMAP_PREDICAO` | 5 passos aplicados, de forma idempotente |
| Carga | [carga_eda.py](../src/ingestao/carga_eda.py): confere o hash do CSV, apaga previsões, índice e SIA e insere a série numa única transação, relendo para conferir | 14.292 linhas, 397 × 36, 10.658 observados, soma 7.335.994, 3.634 `NULL` declarados, igualdade par a par de 100% |
| Treino | [protocolo_eda.py](../src/modelo/protocolo_eda.py) e [treino_eda.py](../src/modelo/treino_eda.py): protocolo do notebook 02, rodada acadêmica e rodada operacional | Acadêmico (197 municípios, 591 observações): MM 212,60/603,81, LSTM 249,14/1.315,10, Ridge 328,64/1.649,72, **idênticos à EDA**. Operacional: 216 municípios, 648 previsões ago–out/2026, 216 índices; 181 sem previsão ou índice |
| API e React | Board com ausências nulas, ago/2026 incompleto, unidade, período e fonte por indicador, escopo 397/399, métricas acadêmicas separadas das operacionais, índice rotulado como experimental | README §8.1 e §8.2: 18/18 verificações integradas; 458 testes aprovados e 6 ignorados |

Os registros JSON da execução estão em [evidencias_alinhamento_eda/](../assets/evidencias_alinhamento_eda/), e as evidências da dashboard em [evidencias_dashboard/](../assets/evidencias_dashboard/).

**Situação dos achados:**

- **Diferenças CSV/Oracle (P1 da seção 1 e seção 3.3):** a série operacional agora é a do CSV, hash verificado. A divergência antiga (1.546 pares, CSV−Oracle = 18.679, sempre CSV ≥ Oracle) tem duas causas prováveis: só arquivos `PAPR` e filtro `PA_CMP` igual ao mês do arquivo. Nenhuma foi comprovada.
- **P-01 a P-03 (publicação parcial):** foram mitigados, não resolvidos. A carga apaga previsões e índice na mesma transação da série, de modo que não sobram produtos de uma série diferente. Treino e índice rodam na mesma execução, a partir das previsões em memória, e `metricas.json` registra `commit_codigo` e `gerado_em`. Mas previsões e índice ainda são confirmados em transações separadas, e não há identificador de rodada persistido no Oracle.
- **P-05 (leituras da API):** a validação passou a exigir status declarado para cada ausência, índice contido no painel e previsões só de municípios do cadastro. As leituras continuam em consultas separadas.
- **P1-5 (evidências da dashboard):** há evidência local (README §8.2). A publicação não foi validada: o domínio previsto não respondeu em 15/11.

Limitações que permanecem:

- As lacunas do TabNet podem ser zeros ou dados não informados.
- Agosto/2026 é parcial.
- A elegibilidade por série completa gera viés de seleção (216 de 397).
- O índice é relativo e experimental.
- O CNES conta a oferta cadastral total, não só a do SUS.
- Os pesos LSTM operacionais não são versionados.
