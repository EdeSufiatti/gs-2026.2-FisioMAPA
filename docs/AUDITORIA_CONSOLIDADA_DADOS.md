# Auditoria consolidada da frente de dados — FisioMAPA

## Resumo executivo vigente — lote 4, 14/11/2026

**Entrega acadêmica local preparada para revisão, com distribuição e reprodução independente ainda pendentes. A ferramenta assistencial integrada permanece sem certificação semântica e de linhagem.** A seção M é o checklist vigente. As seções A–J preservam a auditoria anterior ao lote 2; K e L preservam os lotes 2 e 3. Números de células, hashes, testes, estados Git e pendências ali descritos pertencem àquelas versões e datas; não substituem o fechamento atual.

| Frente | Estado no fechamento do lote 4 |
| --- | --- |
| EDA | 48 células, 15 Python. As referências às 14 células pré-QD-01 foram identificadas como históricas; a última execução integral foi a do lote 2, com kernel limpo, contadores reais 1–15 e zero erros. Nenhuma célula foi reexecutada neste lote documental. Oito PNG, tabela municipal e demais outputs foram preservados integralmente. |
| QD-01 | Mantida: 172 aptos/225 não conclusivos no contraste anual; história de 35 meses com 130 aptos/267 sob cautela; elegibilidade preditiva 197 principais/18 complementares/182 sem teste completo; indicadores com população/CNES seguem não conclusivos para os 397. “Apto” é específico à pergunta, sem certificação assistencial. |
| LSTM | 93 células, 33 Python; uma nova célula Markdown de leitura estática. Identidade da fonte, calendário e seleção EDA–LSTM já conferidos no lote 2. Principal 197 municípios/591 alvos e complemento 18/54 separados. Média móvel conserva menor MAE/RMSE agregado nos dois grupos. Código, métricas, saídas e contadores históricos intactos. |
| Widgets e leitura | Cinco referências MIME preservadas, sem `metadata.widgets` ou estado correspondente aos cinco modelos. Interação não testada/certificada. Seção 23 da LSTM reúne tabelas históricas e roteiro estático para resultados, horizontes, backtesting, sementes, sensibilidade e diagnósticos municipais. |
| Verificação deste lote | 23 testes locais aprovados; JSON/nbformat e AST das 48 células Python aprovados. Comparação integral das células Python e metadados contra backups iniciais, incluindo 58 outputs EDA e 92 LSTM. Nenhum treino, inferência ou consulta Oracle. Os 388 testes do lote 2 e 177 do lote 3 são registros históricos, não foram somados a esta rodada. |
| Reprodução e integração | Todos os insumos EDA existem localmente, com hashes inventariados. Um clone do HEAD local **ainda não reproduz a EDA**: arquivos essenciais não integram HEAD e o derivado é ignorado. A recuperação exata da LSTM ajustada continua bloqueada por pesos/scalers identificados ausentes; nova execução e correspondência numérica são verificações futuras distintas. |
| Correções anteriores mantidas | Tratamento de ausências CNES/IBGE, guardas censitárias, preservação de baseline zero e contrato local de rastreabilidade permanecem registrados no lote 3; nenhuma auditoria dessas frentes foi repetida aqui. O contrato local ainda depende de integração aos produtores/consumidores. |
| Limites científicos e operacionais | Semântica CSV–Oracle não conciliada; agosto/2026, origem externa das ausências e dois municípios ausentes continuam limitados. Denominadores/territórios assistenciais e vínculo modelo–métricas–previsões servidas não certificados. Produção administrativa e índice relativo experimental não demonstram falta de atendimento, oferta insuficiente ou demanda reprimida. |

Backups e inventário inicial foram criados antes das alterações, com SHA-256 conferidos, em `logs/auditoria_20261114_lote4/backups/` e `data/auditoria_20261114_lote4/manifesto_inicial.json`. Evidências finais e inventário de entrega estão em `data/auditoria_20261114_lote4/`. README, `.gitignore`, requisitos operacionais, CSVs, modelos, API, dashboard e índice Git foram preservados. Não houve instalação, staging, commit ou operação remota.

**Registro histórico do lote 3, sucedido pelo resumo acima:** baseline zero corrigido na persistência; guarda censitária ampliada e confirmada com metadados oficiais; 177 testes pertinentes aprovados. Diagnósticos dos 1.546 pares divergentes e contrato local de rastreabilidade concluídos. Não houve nova consulta Oracle, treinamento ou alteração dos notebooks naquele lote. **A frente assistencial integrada continuava sem certificação semântica/linhagem.** A seção L conserva aquele relatório e checklist; a seção K conserva os resultados do lote 2 (QD-01, EDA executada e 388 testes).

**Início do registro histórico anterior ao lote 2 (seções A–J):** os parágrafos seguintes conservam o parecer e o escopo daquela auditoria. Por exemplo, a afirmação abaixo de que não houve consulta Oracle refere-se àquela rodada; as consultas autorizadas posteriores constam na seção K. Hashes e contadores antigos não descrevem os notebooks do lote 4.

Data: 14/11/2026. Branch mantida: `feature/auditoria-indice-fisiomapa`.

**Parecer:** a EDA está apta ao encerramento como análise descritiva do CSV identificado, com limites explícitos e encaminhamentos verificáveis. A integração como ferramenta de interpretação assistencial ainda não atende ao aceite: permanecem a conciliação do Oracle, a rastreabilidade dos produtos servidos e rótulos de interface que extrapolam a evidência. A LSTM permanece experimento documentado; não demonstrou superioridade agregada sobre a média móvel.

Não houve conexão ou consulta Oracle, ingestão, download, instalação, treinamento, troca de modelo, alteração da API/interface/README ou operação Git de staging/publicação. A execução integral anterior da EDA não foi repetida.

## A. Arquivos, preservação e escopo das alterações — histórico pré-lote 2

O inventário inicial registrou os arquivos da frente de dados e consumidores locais, com impressão SHA-256 de 119 arquivos preexistentes. O apêndice lista seus caminhos e identidades iniciais; inclui arquivos examinados somente quanto à existência/integridade, sem afirmar revisão integral de todo seu conteúdo.

Além do inventário, foram lidos `config/contrato.md` e os textos contextuais fornecidos em `C:\Users\Georgia\.codex\attachments\<identificador>\Pasted text.txt`, com identificadores `2e9e1762-fad3-407f-80de-cfd8fc315716`, `177b2c51-df16-4acd-b9ec-b63d320b51cb`, `e53cd3a4-4586-4d47-b091-7ce6ba97455d`, `705b37c4-ee0f-43e2-a3d8-76a99816da81`, `ee23ad84-96aa-421a-bc86-4b7e37d32caa`, `415a3f55-30f9-4afc-8b27-b01e68950392`, `c78ac480-58de-4f23-8297-b0192a14be37` e `15d050cb-7fc1-4a71-93f5-d8eca9cc0e8f`. O documento local `C:\Users\Georgia\Desktop\Qualidade e engenharia de dados.docx` foi lido como checklist de pendências, sem conter rubrica oficial. Esses arquivos externos foram somente lidos.

Foram lidos em detalhe os notebooks, os três artefatos CSV/manifesto, o script e testes de qualidade, a documentação técnica existente e os módulos de planejamento/qualidade SIA, ingestão DATASUS/IBGE, revisão/persistência, preparação do painel, treinamento/validação temporal, índice, API e rótulos dos consumidores. Os testes executados são discriminados na seção H. `config/contrato.md`, requisitos e regras Git foram preservados.

| Arquivo alterado/criado nesta rodada | Justificativa e limite |
| --- | --- |
| `notebooks/01_crisp_dm_eda.ipynb` | Ajuste dos 110 encaminhamentos genéricos; somente células `eda-gestao-metodo`, `eda-gestao-codigo` e `eda-gestao-resultados` diferem do backup. A única célula Python alterada foi a da tabela municipal; seus outputs e execução foram renovados. |
| `docs/GUIA_INTERPRETACAO_GESTOR.md` | Guia acessível de interpretação, exemplos e investigação administrativa. Não havia documento específico equivalente. |
| `docs/CONTRATO_DADOS_E_INTERPRETACAO.md` | Dicionário semântico por indicador e condições de publicação; complementa o contrato de entregas existente, sem alterar integrações. |
| `docs/EVOLUCOES_FUTURAS_DADOS.md` | Separa implementações, entrega pendente e as 16 propostas futuras solicitadas. |
| `docs/AUDITORIA_CONSOLIDADA_DADOS.md` | Relatório único desta rodada e ponte para evidências detalhadas já existentes; não substitui registros históricos. |

Antes da alteração, foi criada cópia integral e exclusiva em:

`C:\Users\Georgia\AppData\Local\Temp\FisioMAPA_auditoria_consolidada_20261114_kbi8v7q1\01_crisp_dm_eda_antes_auditoria_consolidada.ipynb`

Backup: 2.020.231 bytes; SHA-256 `bf5772b9040b0af0e2f71910db8733ee093a4a3199a6e2b0765dc9bcd3d02165`, idêntico ao notebook no início. Esse backup permanece fora do Git, em diretório temporário, sujeito à limpeza do sistema; não substitui os backups anteriores da Área de Trabalho, que não foram alterados. O registro local da validação parcial também foi conservado nesse diretório.

O CSV original já estava adicionado ao índice Git antes desta rodada. EDA modificada, LSTM/script/teste/documentação de qualidade não rastreados e derivado ignorado também eram situações preexistentes. O diff contra HEAD inclui trabalho anterior; não representa o tamanho da correção atual. Nenhum desses estados foi revertido ou preparado para commit por esta auditoria.

## B. Encaminhamentos administrativos — histórico pré-lote 2

| Grupo principal | Municípios | Critério conferido |
| --- | ---: | --- |
| Verificar lacunas da comparação | 225 | Pelo menos um dos 12 valores ausente. |
| Revisar alterações sem seis sinais iguais | 110 | Comparação completa, sem seis sinais estritamente iguais e sem concentração residual ≥50%. |
| Conferir redução em seis pares | 25 | Todos os seis contrastes anuais estritamente negativos. |
| Conferir elevação em seis pares | 19 | Todos os seis contrastes anuais estritamente positivos. |
| Conferir concentração temporal | 17 | Combinações restantes com um par representando ≥50% da soma das diferenças absolutas. |
| Registrar igualdade observada | 1 | Seis diferenças iguais a zero. |

As seis categorias decorrem da mesma função aplicada aos dados, são mutuamente exclusivas e totalizam 397. Os 172 completos correspondem à soma dos cinco grupos avaliáveis; os 225 incompletos permanecem separados. Não houve imputação ou criação de quantidade zero. A concentração pode coexistir no detalhamento de elevação/redução sem mudar sua categoria principal; os 17 representam a categoria residual.

A deficiência comprovada era a orientação genérica nos 110 casos: contava sinais, mas não mostrava quais competências e valores sustentavam a ação. O ajuste lista todos os pares por aumento/redução/igualdade, valores antes/depois e diferenças; mostra a maior sequência de cada sinal e o número de alternâncias diretas entre pares vizinhos. Igualdades interrompem sequências e não contam como alternância. Esses descritores se referem às diferenças entre anos, sem teste de persistência ou interpretação como variação mês a mês.

Os 12 valores completos são identificados explicitamente; lacunas em outros meses continuam listadas. Não há regra especial por nome, prioridade, causalidade ou orientação de contratação. Preservaram-se os 397 registros, os 24 campos anteriores, tipos/ausências e os demais 287 textos. Nenhum indicador numérico ou categoria foi modificado.

**Validação proporcional:** reconstituição em memória das cinco células de preparação necessárias e da tabela anterior; reexecução isolada da célula alterada em kernel Python novo; comparação integral dos 24 campos com `pandas.testing.assert_frame_equal`; confirmação das categorias, dos 110 textos modificados e dos seis pares em cada texto. Passaram os dez casos de regressão já existentes e dois casos adicionais de alternância/igualdade, usados exclusivamente para software. Nenhum exemplo sintético integrou os dados reais.

O notebook mantém 45 células, sendo 14 Python. A execução integral anterior, com contadores 1–14, continua preservada nas demais células. A célula da tabela tem agora **contador 1 da execução parcial real**; os contadores são `[1,2,3,4,5,6,7,8,9,10,11,12,1,14]`. Não foram renumerados artificialmente. A célula de validação geral conserva o registro anterior, sem ser apresentada como uma nova execução integral. Os dois textos Markdown afetados explicam essa proveniência.

## C. Situação da EDA e integridade das fontes — histórico pré-lote 2

Fonte correta reconferida no caminho `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv`: **720.910 bytes**, **14.292 registros**, **397 municípios**, **36 competências** e **3.634 quantidades ausentes**, sem duplicatas município/mês e sem zero observado. SHA-256 encontrado igual ao informado pela responsável:

`376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`

A origem antecedente declarada é `sia_cnv_qbpr172611177_12_157_238.csv`, por processamento, município de residência, quantidade aprovada e SIGTAP 0302. O arquivo antecedente e o dicionário do extrator não foram reabertos; hash comprova identidade, sem substituir prova independente de procedência. A extração de agosto isolado e `sia_cnv_qbpr235113177_85_73_46.csv`, por atendimento, não foram usadas como substitutos.

| Evidência | Resultado e limite |
| --- | --- |
| Período principal | Set/2023–jul/2026; 13.895 linhas, 3.536 ausências, preservadas. |
| Coorte histórica | 130 municípios completos em 35 meses; concentração dos dez maiores volumes 61,75%, sem generalizar para os 397. |
| Comparação anual | 172 com 12 valores: 1.204.439 → 1.170.586, −2,81%. Os demais 225 não recebem contraste completo. |
| Compatibilidade de elegibilidade | 252 com alvos completos, 215 com entrada+alvos completos, 197 elegíveis principais e 18 complementares. A lista de 197 coincide com o manifesto. |
| Catálogo regional | Mapa local de 399 códigos, dez mesorregiões; o CSV tem 397, excluindo Flórida e Rio Bom. O mapa foi conferido localmente; nenhuma API geográfica foi consultada nesta rodada. |
| Agosto/2026 | Preservado e separado. No grupo comum de 260, julho 205.741 → agosto 87.498, −57,47%; 46 têm somente julho e 39 somente agosto. Isso não prova incompletude oficial nem queda da necessidade. |

EDA e LSTM passam em `nbformat`; todas as fontes Python dos notebooks passam em análise sintática com `ast`. A comparação dos objetos JSON contra o backup restringe a correção às três células indicadas; metadados globais e todas as demais células permanecem iguais, inclusive outputs. Não há caminhos absolutos da máquina em literais Python ativos dos notebooks; caminhos nos registros de ambiente documentam a execução e não são usados para localizar os dados.

SHA-256 final da EDA: `f5653d7a2c5b991ce82e0f22ec54fdb1649a273c6b554fa07d91307f76e8cff6`.

O encerramento da EDA é defensável para exploração descritiva dessa extração e investigação documental. Não abrange inferência clínica, taxas populacionais ainda não harmonizadas, regiões de saúde, explicação causal, inferência espacial ou certificação do Oracle. Para reprodução por outro avaliador, os arquivos e dependências da seção H precisam acompanhar a entrega.

## D. LSTM, comparabilidade e limites de reprodução — histórico pré-lote 2

O notebook LSTM foi inspecionado em leitura e permanece byte a byte igual: SHA-256 `724ff61a43799e68d61f6974f4c8e090aa972619a4939e3c51aa1ad18dc8ea25`. São 91 células, 33 Python. A célula `07bc882b`, seção 21.6 de painel interativo territorial, tem contador nulo e outputs preservados; portanto, não se certifica execução integral limpa de todas as células LSTM.

O fluxo final utiliza o mesmo CSV e exclui agosto. Janelas têm três entradas e três alvos consecutivos, sem preencher ausências. O critério de elegibilidade exige ≥8 janelas históricas terminadas até abril/2026 e seis valores completos fevereiro–julho/2026. Isso seleciona 197 municípios e 4.622 janelas históricas; não significa oito janelas de ajuste efetivo por município.

A recontagem local, sem modelos, confirma **4.066 janelas de ajuste**, com último alvo até janeiro/2026; **187 de validação**, com alvos fevereiro–abril/2026; **369 descartadas** com últimos alvos fevereiro/março. Teste: entradas fevereiro–abril e alvos maio–julho/2026. O `scaler_final` usa apenas `log1p(X_ajuste)`; LSTM e Ridge finais usam esse objeto, incluindo inversão de escala. O scaler intermediário anterior, ajustado sobre o conjunto histórico até abril, não é o consumido na avaliação final.

Não foi identificado uso direto dos alvos de teste no ajuste final pelo fluxo inspecionado. As janelas se sobrepõem e compartilham municípios/histórico; separação cronológica não estabelece independência estatística. Os 187 casos de validação não abrangem necessariamente todos os 197. A elegibilidade condicionada à disponibilidade até julho é retrospectiva, limita representatividade e não deve ser confundida com seleção inteiramente prospectiva.

A arquitetura registrada é LSTM de 16 unidades + Dense de três saídas, 1.203 parâmetros, semente 42; treinamento com validação explícita e `shuffle=True` dentro das janelas já separadas. Foram registradas 50 épocas, melhor na 50; Early Stopping não acionado. Isso não comprova convergência ou superioridade. A Ridge usa alpha=1 e as mesmas 4.066 janelas; a média móvel repete a média das três entradas para os três horizontes.

| Teste principal: 197 municípios, 591 alvos, maio–julho/2026 | MAE | RMSE |
| --- | ---: | ---: |
| Média móvel | 212,60 | 603,81 |
| LSTM | 249,14 | 1.315,10 |
| Ridge | 328,64 | 1.649,72 |

**A LSTM tem MAE 17,19% maior que a média móvel e não demonstrou superioridade agregada.** A comparação é descritiva de um trimestre, sem teste de significância ou garantia futura. No complemento de 18 municípios, disjuntos dos códigos do ajuste original, os modelos/scaler foram reutilizados sem novo fit: MAE média móvel 14,89, Ridge 16,26 e LSTM 16,56, em 54 alvos. Não é novo teste temporal nem amostra estatisticamente independente; escalas e composição diferem.

`models/metricas.json` declara outro universo, 399 municípios, origem Oracle e MAE 180,87 / 200,46 / 209,35 (média móvel / Ridge / LSTM). Não contém período, hash e vínculo de modelo suficientes. A API lê esse arquivo por padrão, ou outro diretório via `MODELS_DIR`; o ambiente do processo da auditoria não define essa variável, mas o ambiente implantado não foi consultado. Não há correspondência demonstrada entre esses números, o notebook e as previsões servidas.

O módulo atual `src/modelo/validacao_temporal.py` possui outra metodologia: painel completo de pelo menos nove meses, holdout dos três últimos, scalers municipais para LSTM, sem `log1p`, oito épocas e novo ajuste prospectivo após avaliação. Não é reprodução do experimento do notebook. Escolher LSTM quando TensorFlow está disponível é configuração do produtor, sem significar menor MAE.

Há somente `.gitkeep`, `metricas.json` e `modelo_baseline.joblib` em `models/`; não foram encontrados pesos `.keras`/`.h5` da LSTM. O joblib não foi desserializado. Código, semente e outputs não permitem recarregar exatamente a rede avaliada sem pesos/scalers correspondentes. Nenhum treinamento ou inferência de modelo foi executado nesta auditoria; as métricas LSTM/Ridge são resultados preservados e conferidos documentalmente, sem reprodução numérica nova.

## E. Engenharia atual, histórico e Oracle — registro pré-lote 2

### DATASUS e persistência: o que mudou no código

| Tema | Implementação atual conferida | Situação restante |
| --- | --- | --- |
| Ausência SIA | `completar_grade_sia` cria NA/qualidade ausente; não fabrica zero. Quantidade inválida bloqueia. | Não reclassifica zeros antigos; ausência não é linha persistível no schema de quantidade NOT NULL. |
| Campos e agregação | Exige `PA_QTDAPR`, `PA_MUNPCN`, `PA_PROC_ID`, `PA_CMP`; sem fallback para quantidade realizada/local do estabelecimento. Quantidade inteira não negativa, competência e contadores validados. | Relação de `PA_CMP`, processamento/movimento e extrator precisa de dicionário/evidência; igualdade obrigatória com mês do arquivo pode bloquear divergências legítimas, sem impacto empírico demonstrado aqui. |
| Competências | `_competencias_completas` retorna conjunto vazio: presença de linhas deixou de certificar completude. Plano confere calendário e cobertura observada. | Não verifica publicação/revisão oficial; referência temporal inferida do acervo não identifica meses externos ausentes. |
| PAPR sobrepostos | Planejamento exige uma escolha explícita e justificada por competência; a/b não estabelece precedência. | Não há chave de microregistro validada para deduplicar arquivos; escolha precisa de evidência de origem/conteúdo. |
| Revisões | Plano compara quantidade, fonte e flag; classifica revisado/metadados/classificação/histórico sem coleta e bloqueia todo o lote antes da escrita. Só insere novos; rollback em falha. | Revisões são detectadas, mas não aplicadas. Plano em memória e fonte textual não constituem histórico durável de versões. |
| Duplicatas | Grade/persistência rejeitam pares agregados duplicados, sem somar ou descartar silenciosamente. | Registros de procedimentos repetidos antes da agregação não são necessariamente duplicatas; não deduplicar por município/mês/quantidade. |
| Rastreabilidade | Fonte SIA registra arquivo, competência, campos e versão da regra; há contadores e relatório de cobertura. | Ausentes hashes/versionamento dos microdados e plano de revisão persistido. Logs da ingestão são gravados depois da transação SIA, sem garantia de atomicidade conjunta entre dados e logs. |
| Leitura e painel | SIA usa LEFT JOIN; painel bloqueia NA/duplicatas/lacunas/divergência cadastral sem imputar, remover ou somar. | Validade estrutural não comprova procedência; zeros antigos válidos numericamente continuam dependentes de investigação. |

Esses mecanismos mitigam falhas silenciosas no caminho atual. Não são migração, saneamento do banco ou prova de que cada zero histórico foi produzido pelo mecanismo antigo. Os relatórios anteriores continuam como evidência histórica, sem serem promovidos a diagnóstico empírico atual.

### Divergência histórica, não reconferida no banco nesta rodada

Conforme [auditoria CSV existente](qualidade_datasus_csv.md): Oracle 399 municípios/14.364 linhas; CSV 397/14.292; Flórida e Rio Bom somente no Oracle; 3.634 ausências CSV correspondendo a zero Oracle e 204 pares zero Oracle/positivo CSV. Os 3.910 zeros documentados se decompõem em 3.634 + 204 + 72 linhas exclusivas dos dois municípios.

Esses números são **históricos**, sem nova consulta. Não autorizam trocar todos os zeros por NA, completar o CSV pelo Oracle ou substituir histórico. Permanecem sem conciliação plena a origem, referência temporal, instrumentos de registro e equivalência territorial efetiva.

### CNES e IBGE: problema atual ainda confirmado

IBGE consulta população do último período do agregado 6579/variável 9324 e proporção de 60+ no Censo 2022/SIDRA 9514. O ano populacional não foi consultado nesta rodada; o cadastro replica snapshot em todo o histórico. `pct_idosos` é proporção 0–1; conversão para percentual somente na apresentação. População de outro ano combinada com proporção censitária não produz contagem observada contemporânea de idosos.

CNES conta IDs profissionais distintos CBO 2236 por município; bloqueia registros sem identificador no processador atual. Não filtra oferta SUS, jornada/capacidade ou estabelecimentos. O mesmo ID pode aparecer em mais de um município. Competência e rastreabilidade do estoque não estão estruturadas adequadamente no cadastro servido.

**Persistem conversões ausente→zero no CNES:** `http_ibge.py` inicia fisioterapeutas/taxa como zero provisório; `baixar.py::_enriquecer_cnes` usa `fillna(0)`; `gravar_municipios` grava contagem ausente como zero. Falhas parciais de obtenção também exigem cuidado antes de interpretar o merge. Coerência aritmética de `fisios_por_10k` não comprova oferta, SUS ou compatibilidade temporal. Nenhuma taxa nova foi calculada para a EDA com esses snapshots.

### Plano de leitura posterior, sem execução

Reutilizar o plano existente [VAL-01](PLANO_VALIDACAO_REAL_VAL01.md) e seu [SQL somente SELECT](../scripts/auditoria/val01_select.sql), sem duplicar executor. Proposta de parâmetros para o confronto histórico: `:inicio='2023-09'`, `:fim='2026-08'`, `:uf_ibge='41'`; confirmar pertinência e obter autorização antes de qualquer conexão.

Q00 deve validar parâmetros; Q01–Q02 devem confirmar schema/constraints; Q03–Q10 inventário, chaves, cobertura, ausências e zeros; Q12–Q15 fontes, datas, cadastro e taxas; Q16 produtos derivados. Resultados esperados são tabelas de exceções e referências, sem assumir que reproduzirão os números antigos. Exportações futuras devem preservar NULL, parâmetros, horários, revisão e hashes; confrontar chaves/valores localmente com o CSV somente após conciliar os conceitos. A relação exata índice–previsões–métricas exigirá complemento SELECT revisado sobre o schema confirmado. Nenhum desses comandos foi executado.

## F. Utilidade gerencial: casos reais — histórico pré-lote 2

Contrastes anuais referem-se sempre a fevereiro–julho/2025 versus fevereiro–julho/2026.

| Município/região → evidência | Motivo para investigar | Conferência sugerida | Limite |
| --- | --- | --- | --- |
| Curitiba, 410690 → +128.997, +53,30%, seis aumentos | Magnitude influencia o agregado regional | Seis pares mensais, aprovação/processamento e contexto documental de fluxos | Não demonstra expansão equivalente do acesso. |
| Almirante Tamandaré, 410040 → −28.037, −79,24%, seis reduções | Queda aparece em todos os pares, especialmente março–julho/2026 | Registros e documentos de processamento dessas competências | Não prova interrupção de serviço ou causa da queda. |
| Floraí, 410780 → 34/35 ausentes, apenas junho/2026=1 | Histórico não permite trajetória ou contraste completo | Conferir 11 ausências dos dois períodos, abrangência da extração e demais lacunas | Não equivale a ausência de assistência. |
| Metropolitana de Curitiba → 30 comparáveis, +61.220; capital +128.997 | Capital domina a contribuição líquida | Confrontar capital com os outros 29, diferença conjunta −67.777 | Não significa queda em cada um dos 29 ou efeito populacional. |
| Norte Pioneiro Paranaense → dez de 46 comparáveis, −27.614 (−52,56%) | Cobertura de 21,74% limita interpretação regional | Investigar os dez e disponibilidade dos demais, exibindo n/46 | Não extrapolar aos 46 ou chamar de queda da necessidade. |
| Abatiá, 410010 → fevereiro 3→1; cinco aumentos março–julho; diferença total +16 | A soma esconde um contraste negativo e lacunas fora da janela | Conferir cada par e as seis lacunas históricas listadas | Comparação de 12 valores é válida; não completa o restante do histórico. |

O [guia](GUIA_INTERPRETACAO_GESTOR.md) traduz esses exemplos e o procedimento de investigação sem orientar conduta clínica. Não foram medidos tempo economizado, impacto ou utilidade com gestores.

## G. Contrato, semântica e consumidores — histórico pré-lote 2

O [contrato por indicador](CONTRATO_DADOS_E_INTERPRETACAO.md) registra nome técnico preservado, rótulo recomendado, fórmula/unidade, fonte, tempo, território, ausências, limites, condições de exibição/atualização e riscos Oracle.

`demanda_3m` é soma de produção prevista; `demanda_por_10k` é essa soma por população; `demanda_obs_3m` é soma dos meses finais observados. O índice atual é `z(produção prevista/10mil) − z(fisios/10mil) + 0,5×z(idosos)`, normalizado por extremos da rodada em 0–100. `prioridade` usa cortes 33 e 66, não percentis. Pesos, cortes e conceito assistencial não têm validação externa demonstrada.

Risco concreto: `web/src/components/MunDetail.tsx` traduz faixa alta como **“falta atendimento aqui”**; `MapPanel.tsx` e `App.tsx` usam “Índice de vazio”/“Maiores vazios”. Streamlit legado apresenta produção como demanda e meses observados como completos. São alegações acima da evidência; a interface continua inalterada e o impedimento permanece aberto para integração com o responsável.

A API confere domínios/cobertura/cadastro, mas não recalcula o índice nem garante que sua soma/horizonte corresponda às previsões carregadas. Tampouco vincula métricas ao modelo/base/período servido. Isso não comprova erro nos valores existentes; impede certificá-los. Recomenda-se revisão coordenada dos rótulos e da rastreabilidade, preservando campos até demonstrar compatibilidade.

## H. Reprodução e preparação para publicação — histórico pré-lote 2

### Validações executadas

- `nbformat` nos dois notebooks e `ast` nas 14/33 fontes Python, sem executar LSTM.
- Kernel parcial da tabela EDA e verificações de invariância descritas na seção B; outputs sem erro.
- **113 testes aprovados, zero falhas, zero erros, zero ignorados**, nas quatro suítes abaixo. Incluem geração determinística em diretórios temporários novos, recusa de sobrescrita, fonte divergente, ausência/zero, sobreposição, revisão e persistência com Oracle substituído. Não houve acesso a banco/rede.
- Recontagem independente das coortes e dos cinco casos obrigatórios a partir do CSV/mapa local, sem modelo.
- Hashes de fonte/derivado/manifesto/script/mapa/LSTM e conferência final contra o inventário inicial.

A conferência posterior confirmou **118 dos 119 arquivos preexistentes byte a byte iguais**. A única diferença nesse conjunto é a EDA; surgiram somente os quatro documentos listados em A, nas pastas inventariadas. Segredos e caches foram excluídos do inventário de conteúdo. O índice Git continua contendo somente a adição do CSV original já preparada antes desta rodada.

Comandos locais reproduzíveis, sem pipeline ou banco:

```powershell
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
python -B -X utf8 -m unittest discover -s tests -p test_sia_qualidade.py -v
python -B -X utf8 -m unittest discover -s tests -p test_sia_planejamento.py -v
python -B -X utf8 -m unittest discover -s tests -p test_sia_persistencia.py -v
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
```

O teste de qualidade executou sua CLI em validação e gerou saídas somente em diretórios temporários exclusivos; as bases existentes não foram sobrescritas. A inspeção das versões do ambiente ML foi feita por `importlib.metadata`, sem importar TensorFlow nem treinar.

### Ambientes e dependências

| Ambiente conferido | Versões |
| --- | --- |
| EDA/validação local | Python 3.14.4; pandas 3.0.2; NumPy 2.4.4; Matplotlib 3.10.9; scikit-learn 1.8.0; nbformat 5.10.4; nbclient 0.10.4; ipykernel 7.2.0; jupyter-client 8.8.0; IPython 9.13.0. |
| Ambiente ML existente fora do repositório | Python 3.11.9; NumPy 2.4.6; pandas 3.1.1; TensorFlow 2.21.0; scikit-learn 1.9.1; Plotly 7.1.0; ipywidgets 8.1.9; anywidget 0.11.0; nbformat 5.11.1. Correspondem ao registro de ambiente salvo na LSTM. |

TensorFlow e anywidget estão ausentes no interpretador padrão da EDA, e seu Plotly é 5.22.0. Não é o ambiente para repetir integralmente a LSTM. O ambiente ML externo existe nesta máquina, mas não acompanha o clone. A presença das versões não prova disponibilidade dos pesos avaliados nem determinismo numérico.

`requirements.txt` não declara dependências usadas pelos notebooks/reprodução: `plotly`, `ipywidgets`, `anywidget`, `nbformat`, `nbclient`, `ipykernel`, `jupyter-client` e `IPython`. As versões também não estão congeladas. O arquivo foi preservado; declarar/compatibilizar esses requisitos é pendência antes de prometer reprodução por terceiros. Nada foi instalado.

### Artefatos indispensáveis e reproduzíveis

Entrega EDA: notebook, CSV original, CSV de qualidade, manifesto, script, teste, mapa `src/ingestao/mesorregioes_pr_map.py` e documentação. A ausência do derivado no clone impede a célula de leitura: ele não é opcional para o notebook atual. O catálogo deve acompanhar o módulo/caminho esperado. A LSTM precisa do notebook e da mesma fonte; recarregar a execução exata exigiria seus pesos/scalers e identificação, hoje não disponíveis nos artefatos locais.

Derivado e manifesto podem ser reproduzidos com fonte e bytes do script idênticos. A CLI recusa diretório existente; se apenas o manifesto for versionado em `data/qualidade_datasus/`, a geração direta nessa pasta falhará. Para testar geração futura, usar pasta nova e conferir os hashes antes de qualquer promoção. Nenhuma promoção foi feita aqui.

`.gitignore` cobre `*.csv`, microdados DBC/DBF, modelos Keras/H5, caches, logs e segredos. O CSV original está excepcionalmente no índice preexistente. O derivado continua ignorado; manifesto, documentação de qualidade, LSTM, script e teste ainda não rastreados precisam de decisão explícita de entrega. Não incluir `.env`, ambientes, caches, microdados, backups ou exportações Oracle sem política própria. O bloqueio de leitura de `.pytest_cache/` foi observado no inventário; não foi alterado nem necessário aos testes `unittest`.

O README principal ainda contém afirmação de ausência de CSV em qualquer etapa e instruções ligadas ao fluxo Oracle. Essa descrição não cobre os experimentos atuais por CSV. O contrato antigo também descreve o envelope operacional sem CSV; ele não substitui as referências específicas dos notebooks. Ambos foram preservados conforme o escopo. Um avaliador deve usar os caminhos e artefatos deste relatório e não executar o pipeline Oracle para reproduzir a EDA; a revisão coordenada dessa documentação fica para outra rodada.

### Comandos recomendados, não executados para staging/publicação

Primeiro revisar o trabalho anterior e esta correção:

```powershell
git --no-optional-locks status --short --untracked-files=all
git diff -- notebooks/01_crisp_dm_eda.ipynb
git diff --cached --name-status
```

Após revisão pela responsável, para entregar os artefatos atualmente exigidos pelo notebook:

```powershell
git add -- notebooks/01_crisp_dm_eda.ipynb notebooks/02_treinamento_lstm_auditoria.ipynb scripts/qualidade_datasus_csv.py tests/test_qualidade_datasus_csv.py data/qualidade_datasus/manifesto_qualidade.json docs/qualidade_datasus_csv.md docs/GUIA_INTERPRETACAO_GESTOR.md docs/CONTRATO_DADOS_E_INTERPRETACAO.md docs/EVOLUCOES_FUTURAS_DADOS.md docs/AUDITORIA_CONSOLIDADA_DADOS.md
git add -f -- data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv
git diff --cached --stat
```

O original já está no índice; não foi executado `git add` novamente. Em outro checkout, se não estiver rastreado, a mesma regra `*.csv` exige decisão explícita para incluí-lo. As sugestões não autorizam nem executam commit/push/merge. Como alternativa futura, pode-se distribuir o derivado fora do Git com manifesto e procedimento de reprodução/promoção validado; não basta omiti-lo e declarar que o notebook funciona em um clone limpo.

## I. Evoluções e confronto FIAP — histórico pré-lote 2

O documento [EVOLUCOES_FUTURAS_DADOS.md](EVOLUCOES_FUTURAS_DADOS.md) contém as 16 propostas solicitadas, cada uma com problema, benefício esperado, dados, dependências, validação, riscos e prioridade. Prioridade imediata: referências populacionais/CNES, rastreabilidade/revisões, critérios de publicação e validação de uso. Novos modelos, Moran/LISA e índice assistencial dependem de fontes e métodos adequados, sem serem apresentados como capacidades existentes. Impacto e tempo economizado ainda não foram medidos.

**Enunciado oficial GS 2026.2 não localizado** no repositório/contexto documental local examinado: nenhum PDF/DOCX/ODT e nenhum arquivo de enunciado identificado. README e contrato de entregas são documentação do projeto, sem substituir a rubrica oficial. Logo, a conformidade formal com o enunciado fica pendente. A matriz abaixo classifica evidência da frente de dados, não certifica avaliação oficial:

| Item solicitado para confronto | Estado da evidência local | Evidência/limite |
| --- | --- | --- |
| Uso de dados reais | Parcialmente atendido | CSV identificado e origem oficial declarada/conferida pela responsável; procedência e equivalência do Oracle não conciliadas. |
| Coleta/tratamento | Parcialmente atendido | Implementações e 113 testes locais; não houve ingestão real nem saneamento histórico nesta rodada. |
| EDA/visualização | Comprovadamente atendido no recorte declarado | Notebook, outputs anteriores, invariâncias e atualização parcial verificadas; sem inferência clínica. |
| Modelagem/avaliação | Parcialmente atendido | Experimento documentado, mesmas 591 observações por método; pesos e reprodução numérica integral pendentes. |
| Redes neurais | Comprovadamente atendido quanto à implementação e resultados registrados | Arquitetura e treinamento LSTM no notebook; não houve novo treinamento ou certificação de execução integral limpa. |
| SQL/Oracle | Parcialmente atendido | Schema, persistência, leitores e plano SELECT; validação empírica atual do banco não realizada. |
| Integração disciplinar | Parcialmente atendido | Código produtor/consumidor e contratos existem; equivalência de fontes e rótulos ainda impedem aceite pleno. |
| Resultados verificáveis | Parcialmente atendido | CSV/EDA/qualidade rastreáveis; LSTM com outputs preservados e métricas servidas sem vínculo completo. |
| Testes | Comprovadamente atendido nos cenários executados | 113 testes, invariâncias e validação estrutural; não demonstram toda a operação do produto. |
| Limitações | Comprovadamente atendido documentalmente | EDA, guia, contrato e relatório explicitam restrições e pendências. |
| Utilidade para beneficiados | Parcialmente atendido | Seis exemplos e encaminhamentos; compreensão/uso real ainda não medidos com gestores. |
| Mensuração de impacto | Pendente de validação | Protocolo futuro para tempo, inconsistências e encaminhamentos úteis; não há benefício medido. |
| Correspondência com rubrica oficial | Pendente de validação | Depende do enunciado oficial local, ausente. |
| Conclusão da interface, vídeo e PDF final | Fora do escopo desta frente | Não avaliados como entregas da autora; nenhuma análise de quantidade de integrantes. |

## J. Checklist final daquela rodada — histórico pré-lote 2

| Pendência | Estado | Evidência ou dependência |
| --- | --- | --- |
| Preservar fonte correta e conferir hash | RESOLVIDA | 720.910 bytes e SHA-256 esperado; nenhuma base alterada. |
| Categorias e 397 encaminhamentos | RESOLVIDA | Seis grupos exclusivos; 172/225 separados; invariâncias. |
| Detalhar 110 orientações | RESOLVIDA | Seis pares, magnitudes, sequências/alternâncias e ausências explícitas; demais textos preservados. |
| Backup e integridade da EDA | RESOLVIDA | Cópia byte idêntica, `nbformat`, AST, três células diferentes. |
| Guia, contrato e 16 evoluções | RESOLVIDA | Documentos específicos criados; histórico preservado. |
| Testes locais proporcionais | RESOLVIDA | 113 aprovados e validação parcial da tabela. |
| Correspondência da seleção EDA–LSTM | RESOLVIDA | Mesma fonte, 197 códigos e recontagem 4.066/187/369; não inclui nova reprodução das métricas. |
| Superioridade LSTM | RESOLVIDA como conclusão negativa | Média móvel com menor MAE/RMSE no teste principal e menor MAE no complemento. |
| Conciliação Oracle/zeros/revisões históricas | BLOQUEADA | Dependência de autorização de leitura e comprovação das fontes/semântica; plano existente indicado. |
| Processamento versus PA_CMP/PA_MVM | PENDENTE | Dicionário e evidências da extração/microdados; não presumir equivalência. |
| CNES ausente→zero e oferta efetiva | PENDENTE | Mecanismos atuais identificados; metodologia, competência, SUS/jornada/estabelecimentos faltantes. |
| Taxas temporal/territorialmente compatíveis | BLOQUEADA | Denominadores e referências harmonizadas ainda indisponíveis. |
| Índice/faixa como medidas assistenciais | BLOQUEADA | Falta validação independente; rótulos atuais extrapolam evidência. |
| Vínculo entre modelo, métrica, índice e previsões servidas | PENDENTE | Artefatos e banco sem identificação cruzada suficiente. |
| Reprodução exata da LSTM avaliada | BLOQUEADA | Pesos/scalers correspondentes não disponíveis em `models/`; nenhum treinamento autorizado nesta rodada. |
| Publicação reprodutível em outro clone | PENDENTE | Derivado ignorado, arquivos não rastreados e dependências não declaradas; comandos sugeridos, sem staging. |
| Conformidade formal FIAP | BLOQUEADA | Enunciado oficial não localizado. |
| Benefícios/impacto com gestores | PENDENTE | Requer estudo de uso e medidas independentes, ainda não realizados. |
| Alterar dashboard/API, treinar, consultar/gravar Oracle ou publicar Git | FORA DO ESCOPO | Restrições expressas desta rodada, respeitadas. |

O aceite técnico do recorte descritivo não certifica o produto assistencial integrado. A entrega registra seus impedimentos sem ocultar resultados, alterar contratos ou promover automaticamente dados/modelos.

## K. Lote 2 — conciliação Oracle, QD-01 e reprodução final — registro histórico

### K.1 Escopo, autorização, preservação e evidências

Pedido anexado “FisioMAPA — Auditoria Oracle, pipeline e fechamento dos notebooks”, recebido em 14/11/2026. A autorização explícita de leitura substituiu a espera registrada no plano VAL-01 anterior. Não foram executados DML, DDL, procedures, migrações, commit ou logs de aplicação no Oracle; nenhuma rotina operacional de ingestão/treino/persistência foi chamada contra o banco. Git foi usado somente para leitura; nenhum commit, staging, push, merge, branch/tag/PR ou ação de alteração remota foi realizado. React, Streamlit, contratos públicos da API, modelos e dados históricos permaneceram preservados.

Antes das edições, os **dois notebooks** foram copiados integralmente para `data/auditoria_20261114_lote2/backups/`, com igualdade SHA-256 conferida. Identidades iniciais: EDA `f5653d7a2c5b991ce82e0f22ec54fdb1649a273c6b554fa07d91307f76e8cff6`; LSTM `724ff61a43799e68d61f6974f4c8e090aa972619a4939e3c51aa1ad18dc8ea25`. O `manifesto_inicial.json` registra hashes/tamanhos dos arquivos preexistentes examinados, sem conteúdo de segredos. O `manifesto_fechamento.json` discrimina mudanças deste lote e integridades finais. Esses backups são locais e não devem ser publicados automaticamente.

Evidências estão concentradas em `data/auditoria_20261114_lote2/`: `oracle_leitura/manifesto.json` e seus 20 CSVs; catálogo `ibge_municipios_pr.json`/manifesto; `correspondencia_ibge.csv`; `conciliacao_chaves.csv` e `conciliacao_resumo.json`; `auditoria_produtos_derivados.csv`; `eda_execucao.json`; `testes.log`/`testes_resumo.json`; manifesto final. Campos NULL foram exportados vazios, nunca como zero. Fonte/versão/hash garantem identidade local, sem substituir autenticidade oficial. Os arquivos de evidência são locais, não uma nova fonte operacional.

### K.2 Consultas realmente executadas

Primeira conexão no ambiente restrito: impedida por **DPY-6005**, sem executar consulta. Repetição com acesso à rede autorizado: **14/11/2026, 06:14:18–06:14:52, America/Bahia**, driver python-oracledb 3.4.2. Binds `inicio=2023-09`, `fim=2026-08`, `uf_ibge=41`, para as 36 competências do CSV. Revisão local observada: `acd5828` (sem alterar branch). Senha, usuário e DSN não foram registrados. Não houve download de microdados nem instalação; a única obtenção de dados externa adicional foi o pequeno catálogo público municipal IBGE necessário à correspondência.

O SQL VAL-01 foi inspecionado antes: somente SELECT/CTEs e funções nativas revisadas, sem sequências, funções de aplicação, escrita ou bloqueio de linhas. SHA-256 do SQL preservado: `45a613ceb213ced0dd503aa0cbb095c854044f9502b8cf3ccd944a1cb8c8f27c`. Q00 validou parâmetros; Q01–Q02 conferiram estrutura antes das demais consultas. Encontradas 41 colunas nas cinco tabelas previstas; tipos NUMBER/VARCHAR2/DATE compatíveis, `ATENDIMENTOS NOT NULL`, contagem/taxa CNES anuláveis e `MESORREGIAO` presente. Restrições encontradas estão ENABLED/VALIDATED; isso não certifica conteúdo oficial.

| Consulta | Execução/evidência |
| --- | --- |
| Q00 | Parâmetros válidos e instante do banco. |
| Q01–Q02 | 41 colunas; 19 linhas de metadados de restrições, incluindo PK/FK e estado. |
| Q03 | Cadastro **global 5.571**, SIA 14.364, previsão 1.197, índice 399; flags armazenadas zero. |
| Q04–Q06 | Nenhuma competência inválida, código SIA inválido/órfão ou chave SIA duplicada nos respectivos escopos. |
| Q07–Q08 | 36 competências com 399 pares por mês no PR, nenhuma chave ausente da grade cadastral; não certifica quantidade observada/completude oficial. |
| Q09–Q11 | Distribuições/zeros/lacunas e diferenças adjacentes, exportadas sem reclassificar zeros. |
| Q12–Q13 | 45 combinações mês/fonte; todas as 14.364 linhas sem `arquivo=` e `cmp=` na fonte legada; nenhuma data futura sinalizada. |
| Q14–Q15 | 399 municípios PR; domínios e aritmética da taxa válidos; nenhuma duplicata cadastral. Fonte declara população 2026, idosos 2022 e CNES sem competência. Um zero CNES legado, sem origem comprovada. |
| Q16 | 399 previsões para cada mês set/out/nov de 2026 e 399 índices. |
| C01–C03 | SELECTs adicionais fixos de SIA, previsões e índice, para chaves, quantidades e consistência dos derivados. SQL literal e hashes dos arquivos no manifesto. |

Cada SELECT tem consistência individual. Não foi controlada uma janela sem escritores nem obtido snapshot global por SCN; não se afirma atomicidade entre tabelas/consultas. As conclusões se referem às exportações identificadas, não a uma certificação contínua do banco ou da aplicação implantada.

### K.3 CF-01 — resultados da conciliação por chave

O [catálogo oficial municipal IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios) foi obtido e identificado por hash/data no manifesto. Seus 399 códigos de sete dígitos e os prefixos de seis são unívocos. Cobertura: 399/399 SIA Oracle e 397/397 CSV, sem grafia divergente após normalização de acentos/caixa. A relação IBGE7–mesorregião coincide integralmente com o mapa estático local. Portanto, a associação não acrescenta dígito arbitrário; a equivalência de **identificadores municipais** está comprovada neste catálogo, sem conciliar automaticamente o conceito territorial de cada registro.

| Situação numérica atual | Pares | Interpretação |
| --- | ---: | --- |
| Quantidades iguais, ambas positivas | **9.112** | Igualdade numérica; equivalência semântica ainda não comprovada. |
| Quantidades positivas diferentes | **1.342** | Oracle inferior ao CSV em todos esses pares; soma CSV 3.911.445 versus Oracle 3.894.145, diferença −17.300. |
| CSV positivo / Oracle zero | **204** | Soma positiva CSV 1.379; não substituir nem validar o zero automaticamente. |
| CSV ausente / Oracle zero | **3.634** | Diferença de disponibilidade/representação, sem comprovação da causa individual. |
| Exclusivos Oracle | **72** | Flórida (4108106) e Rio Bom (4122107), 36 meses cada, todos zero; CSV não recebeu linhas novas. |
| Exclusivos CSV | **0** | As 14.292 chaves do CSV encontram correspondência Oracle. |

Reconfirmados: CSV 14.292/397/3.634 ausências, Oracle SIA 14.364/399/3.910 zeros. Os **10.454 pares positivos em ambos os lados**, documentados anteriormente, não eram prova de igualdade: 9.112 iguais + 1.342 diferentes. Os 3.910 zeros se decompõem em 3.634 + 204 + 72. As diferenças ocorrem em todas as 36 competências. Exemplo verificável: União da Vitória (4128203), novembro/2024, CSV=2.153 versus Oracle=1.916. Todos os pares e suas fontes estão no CSV de conciliação, sem sumariar/descartar duplicatas.

Classificação das divergências, distinguindo unidade de evidência:

| Classe solicitada | Evidência e limite |
| --- | --- |
| **Explicadas e comprovadas** | Diferença de formato IBGE6/7 resolvida pelo catálogo; partição de contagens/chaves comprovada. Nenhuma divergência de quantidade recebeu explicação causal definitiva. |
| **Potencialmente explicadas, exigindo evidência adicional** | 3.634 pares ausência/zero: mecanismo histórico de preenchimento é hipótese compatível, não prova por registro. Diferenças de processamento, instrumentos, seleção/revisão de arquivos também são hipóteses para os demais valores, sem atribuição causal automática. |
| **Inconsistências confirmadas de transformação ou persistência** | Conversões locais IBGE/CNES ausente→zero, população `clip(lower=1)` para taxa, descarte de falhas CNES por UF e colisão silenciosa IBGE6 eram mecanismos comprovados no código e foram corrigidos/testados. Isso não prova que produziram cada zero ou diferença SIA armazenados. Risco adicional `previsto_baseline or previsto` confirmado no produtor, com correção/incidência pendentes. |
| **Não conciliadas** | 1.342 positivos diferentes + 204 positivo/zero + 72 exclusivos = **1.618 pares**, sem reconstrução causal. Os 9.112 iguais também não recebem certificação semântica. |

**Conceitos confrontados:** o [Informe Técnico SIA/SUS, pp. 3–4, de autoria DATASUS/MS, cópia consultada](https://rfsaldanha.github.io/sis/assets/sia/Informe_Tecnico_SIASUS_2019_07.pdf) distingue PA_MVM (processamento/movimento) de PA_CMP (realização/competência), e quantidade aprovada de apresentada. PA_MUNPCN pode usar o município do estabelecimento quando falta identificação do paciente. Logo, o campo não assegura residência individual em todos os instrumentos. A origem oficial do documento consta no próprio PDF; o endereço FTP oficial indicado pelo MS não abriu no navegador desta auditoria. Não se certificou um layout revisado específico de 2026.

O CSV declara processamento/residência/aprovada/SIGTAP 0302. O produtor atual usa PA_CMP, PA_MUNPCN, PA_QTDAPR e prefixo 0302, exigindo PA_CMP igual ao mês do arquivo; não usa PA_MVM/PA_DOCORIG para conciliar movimentos e instrumentos. Não basta igualar rótulos mensais. Sem antecedente TabNet reaberto, microdados originais/versionados, hashes, escolhas PAPR e metadados de revisão, não se pode atribuir as diferenças ao mês, ao filtro, à revisão ou à persistência individual. Não houve nova agregação de microdados.

**Saneamento recomendado:** obter/identificar os antecedentes e versões, congelar conceito temporal/territorial e instrumentos, reproduzir agregação aprovada por chave em ambiente isolado e emitir plano de diferenças antes de qualquer correção persistida. Manter CSV e Oracle separados e rotular seus limites. **CF-01: identificação e conciliação numérica concluídas; conciliação semântica/causal pendente.**

### K.4 PL-01 — cadeia completa e qualidade CNES/IBGE

| Etapa | Evidência atual e limite |
| --- | --- |
| Fontes/ingestão | Catálogo municipal confirmado; calendário/quantidades/fontes guardados no código. Seleção PAPR bloqueia alternativas ambíguas sem justificativa. Não há prova de versão/hash dos arquivos efetivamente persistidos; sufixos a/b não comprovam revisão/substituição. PA_CMP/PA_MVM e instrumentos exigem decisão metodológica. |
| Oracle/persistência | Grade SIA atual preserva NA e bloqueia revisões antes da transação; banco legado tem zeros e fonte genérica. Ausência não cabe como quantidade nula no schema SIA atual. Novas competências podem ser inseridas; revisões detectadas não são saneadas automaticamente. Logs de ingestão são posteriores à transação SIA, sem atomicidade conjunta. |
| Preparação | LEFT JOIN mantém órfãos; painel rejeita nulos, duplicatas, lacunas e inconsistências municipais, sem imputar/somar/excluir. Coerência estrutural não comprova origem de zeros. Cadastro atual é snapshot replicado no histórico. |
| Treinamento | Notebook CSV e módulo Oracle diferem em amostra, corte, transformação, scalers e épocas. Nenhum treinamento, ajuste de scaler ou inferência de modelo foi executado neste lote. Métricas históricas preservadas. |
| Previsões | 1.197 pares/399 municípios, set–nov/2026, compatíveis com três meses após agosto. Falta ligação verificável ao modelo/scaler/base/avaliação; `models/metricas.json` é outro experimento. Persistência usa DELETE/INSERT e arquivo de métricas separado: cadeia não é uma transação única. |
| Índice | Nos 399 exportados, somas, taxa por 10 mil, componentes, fórmula e faixas coincidem com o recálculo local. `demanda_3m` difere no máximo ≈1,82×10⁻¹² e taxa ≈0,000050, apenas representação/arredondamento NUMBER(14,4). Não houve alteração do índice ou validação assistencial. |
| API/consumo | Mantém guardas locais e HTTP 503 para fontes inválidas. Não comprova procedência/modelo e não repete vínculo aritmético entre cada nova rodada do índice/previsão/métrica. Não foi iniciada aplicação nem consultado deploy; testes com fontes substituídas, contratos inalterados. |

**Fluxo experimental:** CSV identificado → camada de qualidade → EDA → experimento LSTM histórico. **Fluxo operacional:** DATASUS/IBGE → ingestão → Oracle → tratamento → novos ajustes/avaliação → previsões → índice → API. A API não importa a QD-01 ou os 397 encaminhamentos. O sucesso offline da EDA não valida o fluxo operacional, e contagem 399 não valida sua equivalência ao CSV.

Correções locais comprovadas, sem executá-las contra o Oracle:

- `http_ibge.py`: contagem e taxa CNES começam em NA anulável; IBGE não observa profissionais.
- `baixar.py`: merge unívoco, ausências preservadas, contagens inválidas bloqueadas, taxa somente com população finita positiva; retirado `clip(lower=1)`.
- `persistencia.py`: contagem ausente recebe bind None, preservando zero explícito. A coluna encontrada já admite NULL.
- `datasus_pr.py`: falha de listagem/processamento CNES em qualquer UF interrompe consolidação; duplicata municipal entre arquivos não é somada; catálogo IBGE rejeita formato/colisão/duplicidade em seis dígitos.

Distinções preservadas: zero explicitamente recebido não equivale a município sem linha; falta de correspondência permanece NA; falha de obtenção gera erro; registro elegível sem ID gera `ContagemCNESIncompletaError` com resumo, sem expor IDs. O processador deduplica identificadores CBO 2236 dentro do município; vínculos repetidos não contam como pessoas novas, mas a mesma pessoa pode contar em municípios diferentes. Não filtra comprovadamente SUS, jornada, estabelecimento ativo/capacidade ou exercício efetivo.

**Pendências estruturais/metodológicas:** competência comum e rastreabilidade CNES por UF/atributo; metadados distintos para falha de correspondência/ausência/zero; regras SUS/jornada; versionamento de revisões e de rodadas; ano populacional por período; alteração planejada para ausência SIA. **Retificação documental no lote 3:** a soma censitária parcial já havia sido bloqueada no fechamento do lote 2; a frase anterior que mantinha essa correção pendente estava desatualizada. O lote 3 comprovou a guarda e ampliou a validação de recorte, período, variável e duplicatas. A reconstrução dos valores legados continua pendente, pois código corrigido não revalida o cadastro. O cadastro declara população 2026 e proporção 2022: não multiplicá-las e chamar o produto de contagem observada atual de idosos. A obtenção preliminar IBGE, SIA e CNES não é atômica; uma falha posterior pode deixar etapas anteriores persistidas numa execução operacional futura. Nenhuma dessa execução ocorreu aqui.

**PL-01: auditoria e integração local concluídas no escopo; correções de ausência testadas; saneamento/linhagem/versionamento e validação semântica pendentes.**

### K.5 QD-01 e estado final dos notebooks

QD-01 implementada na EDA por módulo puro `scripts/auditoria/suficiencia_eda.py`. Tabelas derivadas: `eda_suficiencia` (15.483 linhas = 397 × 39 perguntas/períodos, incluindo 34 pares adjacentes), `eda_suficiencia_regional` (20 linhas = dez regiões × dois escopos) e `eda_sintese_gerencial_qd01` (397 municípios). Incluem análise, código/nome/região, período, critério, classe, evidência, limitação e ação, com rastreabilidade e validade de interpretação separadas. Nenhum limiar novo de cobertura/confiança foi inventado. Oito janelas é o protocolo LSTM preexistente, sem validação como suficiência estatística.

| Pergunta (municípios, denominador 397) | Apto para análise descritiva | Interpretar com cautela | Não conclusivo |
| --- | ---: | ---: | ---: |
| Fev–jul/2025 versus fev–jul/2026 | 172 | 0 | 225 |
| História de 35 meses | 130 | 267 | 0 |
| Junho/julho de 2026 | 273 | 0 | 124 |
| Elegibilidade preditiva principal | 197 | 18 | 182 |
| Contribuição municipal à comparação regional anual | 0 | 172 | 225 |
| Indicadores com componentes IBGE/CNES compatíveis | 0 | 0 | 397 |

Histórico parcial permite descrever apenas meses/trechos disponíveis; não conclui trajetória integral. Nos 34 pares, aptos variam de 239 a 281 e não conclusivos de 116 a 158; não há cautela por base zero porque o CSV não tem zero observado. As dez coortes regionais comparáveis são aptas sobre si; os dez totais de universo regional são não conclusivos. Abatiá é apto ao anual e cauteloso no histórico; Curitiba tem série completa sem garantia preditiva; Floraí não permite contraste anual completo. Tabelas e exemplos reais integram a síntese das nove perguntas. Guia e contrato foram atualizados sem interface nova.

**EDA:** 48 células, 15 Python. Inspeção de todas as fontes Python e do módulo puro antes da execução; não havia chamadas de rede/Oracle/treino/gravação. Executada primeiro em cópia temporária com kernel Jupyter python3 novo, cwd `notebooks/`, sequencialmente, `allow_errors=False` e `force_raise_errors=True`. Contadores reais **1–15**, zero erros; uma célula temporária de verificação executou como 16 e foi removida, sem renumerar as 15 restantes. Os oito outputs PNG têm dimensões válidas e são **byte a byte iguais ao backup**. Quatro tabelas (matriz, padrões, evidências e encaminhamentos) foram comparadas por fingerprint contra reconstrução mínima em memória de seis células do backup, sem modelos; o kernel limpo confirmou igualdade integral. Permanecem 397 encaminhamentos, inclusive os 110 detalhes, seis categorias, coortes 130/172/197/18 e valores anteriores. Os 14 códigos Python anteriores são idênticos ao backup; uma célula QD foi acrescentada. Inventário de arquivos cresceu com evidências locais, sem promover essas exportações a denominadores certificados.

**LSTM:** 92 células, 33 Python. Apenas documentação ajustada: correspondência da seleção já comprovada, participação dos alvos de validação no monitoramento/seleção de época (sem gradiente), natureza retrospectiva e nota de fechamento. Fontes Python, outputs, contadores e métricas iguais ao backup. Nenhuma célula foi executada, inclusive comandos Git de leitura preservados. Principal 197/591 e complemento 18/54 permanecem separados; média móvel com menor MAE agregado nos dois. Pesos/scalers do experimento não localizados: reprodução exata pendente; joblib operacional não foi desserializado. Não se certifica execução integral limpa da LSTM.

### K.6 Testes, reprodução e arquivos para entrega posterior

**388 testes aprovados, zero falhas, erros ou ignorados**, em 11 grupos selecionados: qualidade CSV (14), SIA (116), CNES (32), painel (113), integração persistência (13), integração 36 meses (14), índice (32), API (37), SELECT VAL-01 (6), QD-01 (8), evidências/backup/leitura (3). Integrações substituem Oracle/rede/configuração e não treinam modelos. As suítes de treinamento e o teste de IBGE que acessa rede não foram executados. O total de 113 anterior continua histórico; o grupo painel foi novamente executado com 113, dentro dos 388. Evidências, duração e casos estão no JSON/log locais.

As verificações abrangem ausência versus zero, população inválida sem taxa, duplicata CNES, falha parcial por UF, bind NULL com Oracle falso, colisão IBGE, perguntas QD e limites sete/oito janelas, coorte versus universo regional, seleção real e integridade das exportações. JSON/nbformat/AST validam os notebooks; hashes conferem fonte, derivado, manifesto, script de qualidade, mapa e modelos preservados. Testes de software não autenticam fontes nem validam desempenho clínico. A execução Jupyter gerou avisos de permissões do perfil IPython e adaptação do event loop Windows, sem erro de célula; não houve instalação.

Reprodução EDA offline, com arquivos nas posições documentadas:

```powershell
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 scripts/auditoria/reproduzir_eda.py
python -B -X utf8 -m unittest discover -s tests -p test_suficiencia_eda.py -v
python -B -X utf8 -m unittest discover -s tests -p test_cnes_ausencias.py -v
```

`requirements-notebooks-eda.txt` declara as versões efetivamente observadas da EDA/runner em Python 3.14.4; nada foi instalado e esse arquivo não é ambiente validado da LSTM. Um avaliador necessita original, derivado, manifesto, script de qualidade, catálogo regional e módulos locais lidos pela EDA, além dos dois notebooks. Se não dispuser do backup desta rodada, o runner usa o notebook recebido como referência, registrando que não comparou o backup inicial; o teste específico de evidências ausentes é ignorado explicitamente, sem fabricar validação. O relatório desta rodada foi produzido com backup inicial presente e conferido. A LSTM histórica também depende de Plotly/ipywidgets/anywidget/TensorFlow e dos pesos/scalers ausentes; o arquivo de requisitos EDA não promete reproduzi-la.

**Arquivos alterados do lote:** os dois notebooks; `src/ingestao/http_ibge.py`, `baixar.py`, `datasus_pr.py`, `src/db/persistencia.py`; os seis documentos existentes de auditoria/qualidade/VAL-01/guia/contrato/evoluções. **Novos arquivos de implementação:** cinco scripts em `scripts/auditoria/` (`executar_val01_leitura.py`, `obter_catalogo_ibge.py`, `conciliar_fontes.py`, `suficiencia_eda.py`, `reproduzir_eda.py`), três testes (`test_cnes_ausencias.py`, `test_suficiencia_eda.py`, `test_auditoria_lote2.py`) e requisitos EDA. O manifesto final lista caminhos/hashes exatos. `val01_select.sql`, README, requisitos operacionais, CSV original, camada de qualidade, modelos e interfaces não foram alterados.

Para disponibilização **posterior**, revisar esses arquivos junto dos artefatos locais preexistentes indispensáveis (original já no índice antes do lote; derivado ignorado, manifesto, script/teste de qualidade e LSTM ainda locais). Evidências agregadas podem acompanhar por meio autorizado com seus manifestos; não publicar automaticamente exportações Oracle, backups, perfil Jupyter, temporários ou segredos. Nenhum arquivo foi preparado para commit nesta execução. O repositório remoto permaneceu inalterado.

### K.7 Checklist vigente no lote 2 e encaminhamento à interface

| Pendência | Estado exigido | Evidência ou próximo passo |
| --- | --- | --- |
| Backups, fonte e preservação de resultados/397 encaminhamentos/110 casos | **Resolvido e comprovado** | Hashes, quatro fingerprints, gráficos idênticos e invariantes. |
| QD-01 na EDA, síntese, guia e contrato | **Resolvido e comprovado** | Regra executada, contagens reais e oito testes específicos. Validação de uso com gestores permanece própria. |
| Reprodução integral EDA | **Resolvido e comprovado** | Kernel novo, 15 células, contadores reais 1–15, zero erros. |
| Leitura Oracle/VAL-01 e conciliação numérica/IBGE6–7 | **Resolvido e comprovado** | 20 SELECTs, catálogo oficial e exportações identificadas. Não encerra semântica. |
| CF-01: causas individuais, PA_CMP/PA_MVM, instrumentos, versões/revisões | **Bloqueado por dependência externa** | Antecedente do extrator e microdados/manifestos originais não disponíveis; 1.618 pares não conciliados e 3.634 com hipótese. |
| PL-01: exame da cadeia e integrações locais | **Resolvido e comprovado** | Matriz K.4 e testes sem banco/treino. Aceite do produto integrado continua pendente. |
| Conversões CNES ausente→zero e falhas parciais | **Resolvido e comprovado no código local** | Sete novos testes de ausência/integração; nenhum saneamento histórico. |
| Aplicação controlada das correções operacionais | **Implementado, aguardando validação** | Requer ambiente isolado e política de promoção, sem autorização de gravação neste lote. |
| Zeros SIA/CNES legados e ausência persistida SIA | **Pendente de correção** | Reconstituir origens e aprovar plano estrutural/metodológico; não converter zeros globalmente. |
| População/60+/CNES harmonizados, categorias etárias completas e competência comum por UF | **Pendente de correção** | Categorias incompletas no acumulador IBGE podem gerar proporção parcial; snapshots e metadados precisam ser revistos antes de taxas. |
| Aritmética de previsão/índice do snapshot | **Resolvido e comprovado** | Soma, taxas, fórmula e faixas dos 399 conferidas; sem validação do conceito assistencial. |
| Modelo↔métrica↔previsão e bug baseline zero na persistência | **Pendente de correção** | Identificação de rodadas/artefatos e revisão do fallback por verdade lógica; não inferir incidência histórica. |
| Reprodução exata da LSTM avaliada | **Bloqueado por dependência externa** | Pesos/scalers correspondentes ausentes; treinamento proibido neste lote. |
| Rótulos da dashboard e publicação reprodutível dos artefatos | **Pendente de correção** | Encaminhamentos abaixo; publicação e interface fora desta execução. |
| Validação assistencial/índice, gestores, impacto, filas, regiões de saúde | **Evolução futura** | Métodos/fontes independentes e propostas já registradas em EVOLUCOES_FUTURAS_DADOS. |
| Conformidade formal FIAP | **Bloqueado por dependência externa** | Rubrica/enunciado oficial não localizado; não se afirma aderência formal. |

Encaminhar ao responsável pela dashboard: revisar “falta atendimento aqui”, “Índice de vazio” e “Maiores vazios”; rotular procedimentos registrados/previstos, “índice relativo experimental” e “faixa do índice da rodada”; mostrar competência/horizonte, unidade, fonte, coorte/cobertura e limitações; distinguir ausência de zero; apresentar QD-01 por pergunta se houver integração posterior; identificar a média móvel como referência histórica de menor MAE, sem misturar principal/complemento ou métricas Oracle/CSV. Os nomes técnicos da API foram preservados e a documentação não altera a interface.

**Impedimentos para encerrar a frente integrada:** equivalência semântica e origem das diferenças/zeros, referências CNES/IBGE, reconstrução/versionamento de dados e rodadas, vínculo modelo–métricas–produtos, pesos/scalers ausentes e rótulos assistenciais atuais. O encerramento deste lote cobre a implementação/reprodução descritiva e a auditoria identificada, sem declarar saneamento ou validade assistencial que as evidências não sustentam.

## L. Lote 3 — correções finais, semântica e rastreabilidade — registro histórico

### L.1 Escopo e preservação

Continuidade da seção K em 14/11/2026. Foram reutilizados e conferidos por hash os 36 artefatos locais do lote 2, inclusive as 20 exportações Oracle. **Não houve nova conexão/SELECT Oracle**, ingestão, execução operacional, treinamento, inferência, desserialização de modelos, recálculo dos 399 índices ou execução dos notebooks. Não houve staging, commit, merge, publicação ou alteração remota; interfaces e contratos públicos da API permaneceram preservados.

Antes de alterar código/documentação, inventário de **162 arquivos** em `data/auditoria_20261114_lote3/manifesto_inicial.json`. Seis arquivos afetados tiveram cópias verificadas por SHA-256 em `logs/auditoria_20261114_lote3/backups/`, pasta abrangida pela regra Git preexistente `/logs/` e **excluída da entrega**. Evidências novas e manifesto final estão em `data/auditoria_20261114_lote3/`. Os notebooks, QD-01, 397 encaminhamentos, 110 detalhes, gráficos, CSVs originais, camada de qualidade e modelos foram protegidos por comparação byte a byte ao final; nenhuma reexecução acadêmica era necessária.

### L.2 Proporção de idosos: correção já existente e endurecimentos

Confirmada a contradição entre a frase antiga de K.4 e o código final do lote 2. A exigência das nove categorias e o bloqueio de soma parcial **já existiam**. K.4 foi retificada explicitamente, sem apagar o histórico. Neste lote foram obtidos somente **8.542 bytes de metadados e 3.628 bytes de exemplo municipal**, por consulta oficial de leitura IBGE; nada foi integrado ao cadastro ou ao Oracle. URLs, data, bytes e hashes em `ibge_consulta_manifesto.json`; os testes posteriores usam esses arquivos, sem nova rede.

A [API oficial de metadados da tabela 9514](https://servicodados.ibge.gov.br/api/v3/agregados/9514/metadados) confirma pesquisa Censo Demográfico, período 2022, variável 93 “População residente”, unidade Pessoas. As categorias da classificação Idade (287) são: **93095=60–64; 93096=65–69; 93097=70–74; 93098=75–79; 49108=80–84; 49109=85–89; 60040=90–94; 60041=95–99; 6653=100+**. O denominador é **100362=Total** da mesma população municipal/consulta de 2022. Sexo **2[6794]** e declaração da idade **286[113635]** são ambos “Total”; não há recorte apenas masculino/feminino nem apenas de uma forma de declaração.

Em `http_ibge.py`, além das nove faixas distintas, agora se exige resposta da variável/unidade correta, exatamente os três recortes previstos e nenhum período diferente de 2022. Duplicatas município/categoria são identificadas **antes** de descartar valor indisponível, evitando que uma linha repetida ausente seja aceita. Faixa ausente mantém NA; total ausente ou zero não gera proporção; contagem negativa, fracionária, não finita, categoria desconhecida ou soma superior ao total bloqueia. Nove zeros explicitamente observados, com total positivo, continuam produzindo zero válido. Nenhuma estimativa populacional de 2026 entra nesse denominador.

O exemplo oficial de Curitiba retornou os dez blocos esperados e passou pelo processador sob teste, sem rede. Isso valida o recorte consultado e o cálculo local, **sem reconstruir nem certificar os 399 valores censitários legados**. Harmonização entre anos, CNES e produção histórica continua necessária.

### L.3 Baseline zero: defeito corrigido

Busca nos produtores/consumidores localizou uma única expressão ativa com a substituição por verdade lógica, em `gravar_predicoes`: `float(rec.get("previsto_baseline") or rec["previsto"])`. Os consumidores API/índice já permitem baseline opcional ausente; não exigem completar pelo principal.

Foi acrescentado `_valor_previsao` e removido o fallback. Regras verificadas antes de qualquer conexão:

| Entrada | Resultado |
| --- | --- |
| Baseline numérico zero, principal positivo | Baseline 0, preservado. |
| Principal zero, baseline positivo | Principal 0 e baseline independente. |
| Baseline sem coluna, None, NA ou NaN | Bind NULL; não vira principal/zero. |
| Baseline negativo, infinito, texto (inclusive texto numérico), booleano ou coleção | Erro; lote não abre conexão nem executa DELETE. |
| Principal ausente ou inválido | Erro; não usa baseline como substituto. |
| Última linha inválida | Todo o lote bloqueado antes da conexão. |
| DataFrame vazio | Retorno 0, sem apagar previsões existentes. |

Schema e resposta pública da API não foram alterados. Os testes invocam persistência somente com conexão falsa. A exportação legada contém **zero baselines iguais a zero e zero baselines ausentes**; isso não permite contar quais valores zero foram anteriormente substituídos. Sem previsão original anterior à persistência, a incidência histórica permanece indeterminada. **Nenhuma previsão Oracle foi corrigida.**

### L.4 CF-01: investigação dirigida e limite das evidências

O antecedente exato `sia_cnv_qbpr172611177_12_157_238.csv` não foi localizado no projeto nem na árvore de anexos fornecidos. Registro em `busca_antecedente.json`. Não foram pesquisados diretórios pessoais externos nem usada outra extração como substituta. Também não foram encontrados microdados DBC/DBF, definição CNV/DEF ou manifesto que comprove os parâmetros e versões do extrator antecedente nos diretórios examinados. As referências documentais existentes continuam declarações, não o arquivo antecedente.

Os diagnósticos offline em `diagnostico_lote3.py` preservam ausência e associam o catálogo regional já validado. Saídas: diferenças por **36 competências**, **397 municípios com observação disponível**, **dez mesorregiões**, períodos equivalentes e exemplos com chave/arquivo/hash. Relativo à base Oracle é indefinido nos 204 zeros; relativo ao CSV positivo pode ser 100%, explicitamente outra base.

| Diagnóstico | Evidência numérica, sem equivalência presumida |
| --- | --- |
| Chaves com dois valores disponíveis | 10.658: 9.112 iguais e **1.546 com CSV maior**, sem par com Oracle maior. |
| Divergências | 235 municípios; todas as 36 competências; 1.342 ambos positivos + 204 Oracle zero. |
| Saldo nas chaves observadas comuns | CSV 7.335.994; Oracle 7.317.315; diferença **18.679**, sendo 17.300 + 1.379. |
| Relativo agregado | 0,2546% da soma CSV disponível nessas chaves, sem certificar proximidade de conceitos ou completude. |
| Concentração municipal | União da Vitória: 4.637 (24,82% da diferença), Curitiba 1.456, General Carneiro 805, Londrina 584 e Cruz Machado 557. Cinco maiores=43,04%; dez=54,84%. |
| Concentração regional | Sudeste Paranaense 7.516 (40,24%); Metropolitana de Curitiba 3.474 (18,60%); Norte Central 2.102 (11,25%). Há divergência nas dez mesorregiões. |
| Maiores saldos mensais | Dez/2025=800; nov/2024=791; jul/2025=774. Nenhum mês apresenta saldo de sinal oposto. |
| Exemplo positivo/positivo | União da Vitória, nov/2024: CSV 2.153, Oracle 1.916, diferença 237; 11,01% da base CSV. |
| Exemplo positivo/zero | General Carneiro, ago/2024: CSV 48, Oracle 0; 100% da base CSV, relativo Oracle indefinido. |

O percentual global pequeno não exclui diferenças locais grandes: General Carneiro apresenta diferença de 75,30% de sua soma CSV disponível. Não se usa tolerância global para declarar os registros equivalentes.

Comparação acumulada **na mesma coorte fixa de 172 municípios**, com seis valores em cada janela:

| Período equivalente | Pares | CSV | Oracle nas mesmas chaves | CSV−Oracle |
| --- | ---: | ---: | ---: | ---: |
| Fev–jul/2025 | 1.032 | 1.204.439 | 1.201.539 | 2.900 |
| Fev–jul/2026 | 1.032 | 1.170.586 | 1.168.721 | 1.865 |

Não houve compensação observada entre meses na grade comparável. **Uma simples redistribuição temporal fechada dentro dessas mesmas chaves, conservando quantidades e território, não explica o saldo positivo.** Isso não elimina movimentos fora das bordas temporais, universos territoriais diferentes, filtros ou revisões; tampouco prova erro de persistência.

Evidências documentais e hipóteses ficaram separadas:

- O [Informe Técnico de autoria DATASUS/MS, pp. 3–4, cópia consultada](https://rfsaldanha.github.io/sis/assets/sia/Informe_Tecnico_SIASUS_2019_07.pdf) distingue processamento PA_MVM de realização PA_CMP, aprovada PA_QTDAPR de apresentada PA_QTDPRO e descreve o instrumento PA_DOCORIG. PA_MUNPCN pode referir estabelecimento quando não há identificação individual; “residência” não é garantia universal desse campo. Não foi localizado layout/manifesto específico dos arquivos usados em 2026.
- Código histórico **848198f** admitia alternativas PA_QTDPRO/PA_UFMUN, valores ausentes convertidos em zero e precedência por presença de coluna. O agregador usava PA_CMP; `_completar_grade` descartava a coluna temporal do agregado ao unir apenas por município à grade do mês do arquivo. Também somava partes PAPR da competência sem prova de não sobreposição. Trechos, revisão completa e hashes estão em `evidencias_historico_git.json`. São mecanismos históricos comprovados, **não identificação de qual revisão executou cada registro**.
- O código atual exige PA_QTDAPR/PA_MUNPCN/PA_CMP e 0302, bloqueia quantidade/competência inválida e seleção PAPR ambígua. Esses bloqueios não reconstituem os dados antigos. Sem os arquivos/manifestos de origem não se pode demonstrar se diferenças são aprovadas/apresentadas, movimento/competência, instrumentos ou revisões.
- **Hipótese territorial prioritária, ainda não comprovada:** ingestão operacional escolhe exclusivamente arquivos **PAPR**. Se o extrator por residência incluir produção de residentes PR executada fora da UF, há universos diferentes que podem gerar CSV sistematicamente maior. A concentração em União da Vitória torna pertinente verificar esse recorte; o [IBGE documenta o arranjo União da Vitória(PR)–Porto União(SC)](https://www.ibge.gov.br/apps/ligacoes_rodoviarias/pdf/9_LRH_Anexos.pdf), mas isso não prova fluxo de fisioterapia. Confirmar requer parâmetros do extrator e agregação controlada por UF de origem/residência/estabelecimento; não foi presumido nem realizado download de outras UFs.

**Conclusão da investigação disponível:** formato IBGE e diagnóstico numérico explicados; causa dos 1.546 pares ainda não identificada. As 3.634 ausências/zero e os 72 exclusivos permanecem nas classes anteriores. Nenhuma correção futura de quantidade Oracle está suficientemente fundamentada por estas exportações. Antecedente/definição de extração e microdados/versões são dependências objetivas; novas leituras das mesmas tabelas não as substituem. Investigação local encerrada neste ponto, sem fabricar causalidade ou ampliar coleta indefinidamente.

### L.5 Rastreabilidade modelo–métricas–previsões

`rastreabilidade_atual.json` inventaria hashes/bytes de `models/` e declara as lacunas sem desserializar o joblib. O JSON de métricas identifica 399 municípios, modelo principal declarado LSTM e os MAEs históricos operacionais já registrados; **não informa rodada, período do teste, hash dos alvos/painel ou ID dos modelos**. Seu formato coincide com o produtor histórico examinado (72c49d1), mas não comprova a mesma execução. O produtor atual tem outra metodologia/formato. Não se atribuiu o experimento CSV aos produtos Oracle.

As 1.197 previsões set–nov/2026 registram `2026-11-11 11:05:53` e os 399 índices `11:05:56`; os horários são armazenados sem fuso estruturado, que não foi inventado. Proximidade temporal/cardinalidade e a aritmética já validada no lote 2 **não demonstram modelo ou avaliação geradora por previsão**. Não há pesos LSTM identificados em `models/`; o hash do joblib opaco não identifica seu conteúdo nem o vincula à exportação. A API lê métricas de arquivo e resultados de tabelas distintas, sem ID de rodada comum. Não foi consultado o deploy ou a resposta efetiva da API.

Implementado um verificador **puro e opt-in**, `scripts/auditoria/rastreabilidade_operacional.py::validar_manifesto_rodada`, para o contrato mínimo documentado no contrato de indicadores. Verifica campos, hashes, datas, referências de modelos/coortes/alvos, métricas finitas, cronologia, horizonte, cardinalidade e ligação declarada índice→previsões/API→rodada. Distingue modelos de avaliação e prospectivos quando forem reajustados; não exige exclusão dos mesmos municípios em um teste temporal. O legado falha como manifesto de rodada, sem preenchimento de lacunas. Mesmo uma fixture completa recebe `execucao_comprovada=false` e `procedencia_oficial_certificada=false`: valida declaração, sem executar ou autenticar modelo/dado. Não houve integração no produtor, schema ou API.

Plano futuro, **não executado**: (1) gerar rodada/IDs antes da execução operacional autorizada, congelando hashes de fontes/painel/código/coortes; (2) associar cada ajuste retrospectivo/prospectivo aos próprios pesos, parâmetros, transformações e scalers; (3) gravar métricas/alvos/horizontes/saídas e estados de confirmação em sidecar preservado; (4) projetar migração coordenada de chaves de rodada Oracle e validação do consumidor, sujeita a autorização própria. As transações de previsões/índice atuais são separadas; não declarar promoção atômica. Testes de falha entre etapas, artefato divergente, rodada/coorte trocadas e resposta API de outra rodada devem ocorrer em ambiente isolado antes da integração. Nenhum novo ajuste de modelo faz parte deste lote.

### L.6 Testes, arquivos e checklist vigente no lote 3

**177 testes aprovados, zero falhas, erros ou ignorados**, sem rede/banco/treino durante os testes: 22 novos de correção/contrato/diagnósticos; CNES/IBGE 32; leitura persistência 13; API 37; persistência SIA 38; índice 32; integridade lote 2/SELECT 3. O último grupo verifica evidências/contrato, não repete os SELECTs. Os 388 do lote 2 continuam referência histórica; não foram todos repetidos. Comandos, casos e tempos em `testes.log`/`testes_resumo.json`. As exportações foram verificadas por hash, sem novo recálculo dos índices. SHA-256 dos dois notebooks e demais artefatos protegidos permaneceu idêntico ao início do lote 3.

Alterados: `src/db/persistencia.py`, `src/ingestao/http_ibge.py`, `tests/test_cnes_ausencias.py`, este relatório, contrato e guia. Novos: `tests/test_lote3_correcao.py` e três scripts (`diagnostico_lote3.py`, `rastreabilidade_operacional.py`, `metadados_ibge_lote3.py`). Este último só foi usado para as duas pequenas leituras IBGE justificadas; não é necessário para os testes offline com evidências já disponíveis. Manifestos discriminam caminhos/hashes e saídas diagnósticas. Backups em logs/ não integram entrega. Nenhum arquivo foi preparado para publicação.

| Item | Estado vigente | Evidência/limite |
| --- | --- | --- |
| Guarda das nove faixas etárias | **Resolvido e comprovado localmente** | Já existia; contradição retificada; variável, unidade, recortes, duplicatas e período reforçados/testados. |
| Universo/denominador censitário 2022 da consulta | **Resolvido e comprovado documentalmente** | Metadados oficiais e dez blocos de exemplo; não certifica cadastro legado. |
| Baseline zero e ausência sem substituição | **Resolvido e comprovado localmente** | Zero preservado, NULL explícito, inválidos/última linha bloqueiam antes da conexão. |
| Aplicação operacional das correções | **Implementado, aguardando validação** | Código/testes locais; nenhum dado persistido saneado ou pipeline executado. |
| QD-01, EDA, LSTM, encaminhamentos e gráficos | **Resolvido e preservado** | Bytes e resultados do lote anterior mantidos, sem reexecução. |
| Diagnósticos dos 1.546 pares e acervos anteriores | **Resolvido e comprovado no escopo numérico** | Distribuições, relativas, coortes fixas e exemplos rastreáveis. |
| CF-01: causa/semântica e saneamento Oracle | **Bloqueado por dependência externa** | Antecedente/parâmetros e arquivos/versões indisponíveis; hipóteses não autorizam correção. |
| Rastreabilidade legada modelo–avaliação–previsão–API | **Não demonstrada; pendente de integração** | Modelo declarado/horários não vinculam uma rodada. Não inventar IDs retrospectivos. |
| Contrato/verificador local de sidecar | **Implementado e testado** | Apenas consistência declarada; geração, preservação e validação operacional futuras. |
| Migração de rodadas e promoção coordenada | **Evolução futura dependente de autorização** | Plano L.5; sem schema/API/persistência modificados para isso neste lote. |
| Rótulos e interpretação assistencial da dashboard | **Pendente de correção pelo responsável** | Instruções no guia/contrato; nenhuma interface alterada. |

Continuam **sem certificação semântica** os agregados Oracle como equivalentes ao CSV, as previsões/erros como pertencentes a um modelo identificado e o índice como medida assistencial. Limitações que podem acompanhar a entrega descritiva: coortes parciais, ausência de valores, processamento versus realização, viés de seleção e métricas históricas de um experimento delimitado. Fontes compatíveis de população/CNES, filas/espera, validação de necessidade/índice, intervalos preditivos e avaliação com gestores permanecem evoluções próprias; não são trabalho artificial a concluir neste lote.

Encaminhar à interface: “falta atendimento aqui” → explicação de faixa experimental sem afirmar carência; “Índice de vazio” → “Índice relativo experimental”; “Maiores vazios” → “Maiores valores do índice experimental”. Mostrar fonte, período, horizonte/coorte, ausência versus zero e limitações; manter principal/complemento separados e a média móvel como referência de menor MAE histórico. Campos internos permanecem preservados. **Encerrado o lote local de correções/investigação; a integração assistencial não está liberada.**

## M. Lote 4 — fechamento documental e checklist vigente de entrega

### M.1 Escopo, alterações e preservação

Antes de editar, foram inventariados 167 arquivos e copiados os dois notebooks e este relatório para `logs/auditoria_20261114_lote4/backups/`, preservando caminhos relativos. Os três backups conferem com os hashes do `manifesto_inicial.json`. Não foram reabertas as investigações Oracle/IBGE ou repetidos os diagnósticos do lote 3.

| Arquivo alterado ou novo | Resultado concreto |
| --- | --- |
| `notebooks/01_crisp_dm_eda.ipynb` | Somente os textos `eda-validacao-resultados` (6.2) e `eda-reproducao-historico` (6.4): execução histórica pré-QD de 14 células distinguida da posterior de 15; inventário completo e limite de clone limpo. Nenhum código/output alterado. |
| `notebooks/02_treinamento_lstm_auditoria.ipynb` | 17 células Markdown harmonizadas; uma célula Markdown adicionada (`lstm-leitura-estatica-lote4`, seção 23). Seleção EDA–LSTM atualizada, quatro níveis de reprodução e cinco widgets inventariados. Tabelas centrais copiadas literalmente das tabelas históricas e roteiro estático das demais evidências. As 33 células Python completas permanecem iguais. |
| `docs/AUDITORIA_CONSOLIDADA_DADOS.md` | Resumo vigente no início, registros antigos explicitamente históricos e este checklist. Os dados, pareceres e hashes históricos não foram apagados. |
| `requirements-notebooks-ml.txt` | Novo inventário ML separado da EDA e dos requisitos operacionais; pins históricos reconferidos por metadados locais, com ferramentas de kernel identificadas separadamente. Não é lock integral nem instalação independente testada. |
| `scripts/auditoria/validar_entrega_notebooks.py` | Novo validador offline: JSON/nbformat, AST, preservação opcional contra referência, MIME/widgets e inventário dos 43 caminhos de entrega/integração. Não executa células ou módulos científicos, não importa ML e não acessa Oracle. Recusa sobrescrever os arquivos de evidência. |
| `data/auditoria_20261114_lote4/` | Novos manifestos inicial/final, inventário de entrega, verificação dos notebooks, metadados ML e resumo dos testes. Não substituem artefatos de lotes anteriores. |

O auxiliar local de edição e os backups em `logs/auditoria_20261114_lote4/` são material de trabalho excluído pelo Git, não dependências da entrega. A edição foi revisada por comparação dos objetos JSON: fontes Python, outputs, contadores e metadados iguais aos backups, incluindo objetos MIME completos e QD-01. Os hashes dos notebooks mudaram por documentação. A saída histórica da EDA que afirma preservação da LSTM descreve a execução do lote 2; as duas revisões documentais atuais não alteram seus resultados nem reescrevem aquele registro.

### M.2 Reprodução da EDA e insumos indispensáveis

**Conclusão:** a EDA foi executada integralmente no ambiente local no lote 2. A versão atual preserva aquelas 15 células e seus resultados. Não houve nova execução neste lote. Um clone do HEAD local `acd5828b43f7e3f8235954e32e9862f6e7ba24bd` não contém os insumos suficientes; o pacote de entrega ainda precisa incorporar os caminhos abaixo e suas versões atuais. “Em HEAD” não significa que a versão modificada do arquivo já esteja registrada em commit. Não se consultou o remoto.

| Caminho relativo indispensável à execução EDA | Uso efetivo | Estado local a resolver na sincronização |
| --- | --- | --- |
| `notebooks/01_crisp_dm_eda.ipynb` | 15 células EDA, saídas armazenadas e documentação | Caminho em HEAD; versão atual modificada, sem staging deste lote. |
| `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv` | Entrada agregada, 14.292 linhas/397 municípios/36 competências | Adição já existente no índice, fora de HEAD; regra geral `*.csv`. Não confundir índice com publicação. |
| `data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv` | Leitura das seis colunas originais e flags | Existe, ignorado por `.gitignore:16:*.csv`, fora de HEAD/índice. Pendência real de entrega. |
| `data/qualidade_datasus/manifesto_qualidade.json` | Hashes, resultados e lista dos 197 elegíveis | Existe, não rastreado. |
| `scripts/qualidade_datasus_csv.py` | Bytes/hash confrontados com manifesto; geração separada opcional | Existe, não rastreado; usa somente biblioteca padrão. Não é executado pelo notebook. |
| `scripts/auditoria/suficiencia_eda.py` | Módulo QD-01 importado dinamicamente; depende de pandas/NumPy | Existe, não rastreado. Pendência real: sem ele a célula QD-01 falha. |
| `notebooks/02_treinamento_lstm_auditoria.ipynb` | Leitura JSON da documentação/seleção | Existe, não rastreado. É insumo EDA sem executar TensorFlow, treino ou inferência. |
| `src/ingestao/mesorregioes_pr_map.py` | Leitura de bytes e AST do catálogo histórico regional | Em HEAD/índice; preservar versão/hash e literais dos 399 códigos/dez regiões. |
| `src/ingestao/http_ibge.py` | Leitura textual dos metadados de população/idosos | Caminho em HEAD; código local corrigido em lotes anteriores ainda modificado. Não é importado/executado pela EDA. |
| `src/ingestao/datasus_pr.py` | Leitura textual do processamento CNES | Caminho em HEAD; versão local modificada em trabalho anterior. Não é executado pela EDA. |
| `src/ingestao/cnes_contagem.py` | Leitura textual do critério de contagem | Em HEAD/índice; não é executado pela EDA. |
| `src/db/schema.sql` | Leitura textual dos nomes/metadados de campos | Em HEAD/índice; não é executado nem aplicado ao Oracle. |

Hashes de identidade do conjunto de dados preservado:

| Insumo | SHA-256 |
| --- | --- |
| CSV original | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |
| CSV derivado | `bfc8deec8241f2736a6ef6b74752597de1aef894a16d44da3f55476bae557c60` |

Os hashes de todos os demais caminhos, tamanho, existência, presença em HEAD/índice, estado de trabalho e regra de exclusão estão em [inventario_entrega.json](../data/auditoria_20261114_lote4/inventario_entrega.json). Todos os insumos obrigatórios existem localmente. O inventário separa o papel de cada arquivo; a existência de um arquivo não comprova sua publicação ou validade semântica. A conferência dos três hashes previstos no manifesto de qualidade (original, derivado, script) foi aprovada. Não foram criados snapshots populacionais ou CNES para preencher dados indisponíveis.

**Ambiente EDA:** Python 3.14.4; pandas 3.0.2, NumPy 2.4.4, Matplotlib 3.10.9 e IPython 9.13.0. Para validação/execução automatizada: nbformat 5.10.4, nbclient 0.10.4, ipykernel 7.2.0 e jupyter-client 8.8.0. Pins no arquivo `requirements-notebooks-eda.txt`, preservado neste lote. Não são necessários TensorFlow, Oracle, credenciais, módulos de ingestão em execução ou download. As dependências internas dos quatro arquivos lidos como texto também não são importadas.

**Procedimento futuro de avaliação:** obter o pacote com os caminhos acima; conferir os hashes; instalar os requisitos EDA em ambiente separado; abrir o notebook a partir da raiz ou de `notebooks/` e executar suas 15 células na ordem. Estes são procedimentos para outra cópia, não ações realizadas neste lote. `scripts/qualidade_datasus_csv.py --validar-apenas` verifica a fonte sem gravar; sem essa opção o script só aceita uma pasta nova e pode gerar derivado/manifesto. Para usar artefatos gerados futuramente, conferir as identidades e manter os caminhos exigidos pela EDA. A entrega pode fornecer os dois arquivos diretamente, evitando uma etapa adicional para o professor.

A célula de denominadores enumera **nomes e tamanhos** em `data/`/`models/`. Essa listagem muda conforme os arquivos locais e não será idêntica em um pacote reduzido; seus valores não alimentam os cálculos científicos. Exportações Oracle, backups, diagnósticos e modelos operacionais não precisam acompanhar a EDA. Os outputs históricos dessa enumeração foram preservados. O runner `reproduzir_eda.py` é evidência do lote 2, não dependência do notebook; grava a EDA e evidências naquela pasta, portanto uma reprodução futura deve usar uma cópia de trabalho e não sobrescrever o arquivo de auditoria original.

### M.3 LSTM: quatro níveis de reprodução e widgets

| Nível | Estado real |
| --- | --- |
| Nova execução de processamento/avaliação | Código e CSV disponíveis localmente; exigiria executar novamente treino/avaliação em ambiente ML adequado. Não realizada nem certificada em ambiente independente. Uma nova rodada deve ter identidade própria. |
| Recuperação exata do modelo histórico ajustado | Bloqueada pela ausência de pesos e scalers identificados como correspondentes a este experimento. O joblib operacional não estabelece essa correspondência. Não foram produzidos arquivos substitutos. |
| Reprodução dos números registrados | Não garantida por código/semente. Requer correspondência de dados, transformações, ambiente e condições de execução; as tabelas históricas exibem valores arredondados. Não houve regeneração de previsões/métricas. |
| Visualização sem execução | Disponível nas tabelas Markdown/texto/HTML armazenadas, com roteiro e resumo na seção 23 da LSTM. Essa consulta não exige os pesos ou TensorFlow. Widgets continuam não certificados. |

**Ambiente ML separado:** `requirements-notebooks-ml.txt` contém os oito pins impressos no output histórico `4693a931`: NumPy 2.4.6, pandas 3.1.1, TensorFlow 2.21.0, scikit-learn 1.9.1, Plotly 7.1.0, ipywidgets 8.1.9, anywidget 0.11.0 e nbformat 5.11.1. Uma consulta apenas a `importlib.metadata`, no Python ML local 3.11.9, confirmou esses metadados; IPython 9.18.1, ipykernel 7.4.0 e jupyter-client 8.10.0 foram identificados nessa consulta atual e rotulados separadamente. TensorFlow/modelos não foram importados. Não houve teste de instalação, frontend, inferência ou treinamento. Não confundir esse inventário com um lock completo ou com o ambiente EDA. O kernelspec histórico é `fisiomapa-ml`; a configuração do kernel e o frontend do avaliador ainda precisam de instruções e teste posterior. Não se exige o caminho pessoal gravado nos outputs.

Foram inspecionadas **todas as cinco** saídas `application/vnd.jupyter.widget-view+json`, células `8671825f`, `419b210a`, `e5fbce4c`, `0b8b2fe9` e `07bc882b`. As cinco referências usam MIME 2.0, têm metadados de saída vazios e nenhum estado de modelo correspondente em `metadata.widgets`, ausente no notebook. Os IDs e contadores estão preservados e registrados em `validacao.json`; a última célula conserva contador nulo com saídas salvas. Isso não demonstra interação ao reabrir e não autoriza declarar execução integral limpa.

A seção 23 copia literalmente as tabelas históricas principal/complementar e aponta as tabelas estáticas já existentes de horizontes, backtesting, sementes, influência de Curitiba e diagnósticos municipais. Elas permitem compreender os resultados essenciais sem widgets. A alternativa não pretende reconstituir cada seletor ou gráfico municipal. Não foram simulados resultados, gerados novos gráficos científicos ou substituídas saídas históricas. Os relatos antigos de validação visual foram explicitamente datados como históricos em seu contexto; o funcionamento atual permanece não testado.

### M.4 Checklist de arquivos para equipe e avaliador

Os 43 caminhos existentes estão discriminados no inventário JSON com seus hashes e estados Git. A tabela M.2 é a lista obrigatória de leitura EDA; os grupos abaixo completam a entrega metodológica e a integração. Marcar um item como candidato à entrega não significa que ele foi adicionado ao índice ou publicado.

- [ ] **Notebooks e dados:** os dois `.ipynb` e os três artefatos de dados da M.2 (original, derivado e manifesto), nos caminhos exatos. Dados são agregados; definir distribuição documentada dos CSVs ou exceções específicas no futuro `.gitignore`, sem liberar todos os CSVs. Não substituir o original por extração Oracle ou por outro mês/referência territorial.
- [ ] **Módulos lidos/importados:** todos os seis arquivos de script/catálogo/ingestão/schema discriminados em M.2, além de `scripts/auditoria/suficiencia_eda.py`; conferir a tabela inteira, evitando omitir os arquivos de leitura textual. Não é preciso executar a ingestão para avaliar a EDA.
- [ ] **Requisitos separados:** `requirements-notebooks-eda.txt` e `requirements-notebooks-ml.txt`. Manter `requirements.txt`/`requirements-api.txt` da integração operacional e revisar compatibilidade após sincronização, sem misturar os ambientes dos experimentos.
- [ ] **Validação mínima:** `tests/test_qualidade_datasus_csv.py`, `tests/test_suficiencia_eda.py` e `scripts/auditoria/validar_entrega_notebooks.py`. `tests/test_auditoria_lote2.py` tem uma verificação adicional de preservação com backups locais; seus outros métodos dependem de evidências Oracle e não são requisito de execução EDA. Não distribuir exports apenas para evitar testes opcionais ignorados quando os arquivos locais faltam.
- [ ] **Evidências:** `data/auditoria_20261114_lote2/eda_execucao.json` e os manifestos/inventário/verificação/resumo de testes do lote 4. Revisar caminhos de máquina em registros antes da distribuição; não copiar runtimes, credenciais ou exportações Oracle. O runner histórico `scripts/auditoria/reproduzir_eda.py` acompanha como procedimento documentado; executá-lo apenas em cópia futura.
- [ ] **Documentação:** `docs/qualidade_datasus_csv.md`, este relatório, `docs/CONTRATO_DADOS_E_INTERPRETACAO.md`, `docs/GUIA_INTERPRETACAO_GESTOR.md`, `docs/EVOLUCOES_FUTURAS_DADOS.md`, `docs/PLANO_VALIDACAO_REAL_VAL01.md` e `config/contrato.md`. README aguarda revisão posterior; não substitui esses documentos.
- [ ] **Integração das correções anteriores:** preservar as versões locais de `src/db/persistencia.py`, `src/ingestao/http_ibge.py`, `src/ingestao/datasus_pr.py` e `src/ingestao/baixar.py`; respectivos testes pertinentes `tests/test_cnes_ausencias.py`, `tests/test_lote3_correcao.py` e `tests/test_painel_leitura.py`. A lista serve à sincronização do trabalho já realizado; essas suítes e a pipeline não foram reexecutadas neste lote documental.
- [ ] **Scripts anteriores para rastreabilidade metodológica:** `diagnostico_lote3.py`, `rastreabilidade_operacional.py`, `metadados_ibge_lote3.py`, `conciliar_fontes.py`, `executar_val01_leitura.py`, `obter_catalogo_ibge.py` e `val01_select.sql`, sob `scripts/auditoria/`. São apoio à integração e às auditorias históricas, não dependências de execução dos notebooks. Alguns fazem rede/Oracle quando invocados; não os executar como etapa automática da avaliação EDA.

**Manter locais/excluídos:** `.env`, credenciais, `.aws/`, ambientes virtuais, caches, runtime Jupyter, logs, backups integrais, microdados DBC/DBF, exports Oracle e snapshots operacionais não necessários. Os modelos operacionais não devem ser apresentados como pesos da LSTM deste experimento. Se futuramente aparecerem os pesos/scalers corretos, verificar identidade, vínculo e política de entrega antes de incluí-los; sua existência não é presumida. O manifesto inicial conserva o inventário de trabalho, não é uma autorização para distribuir todos os arquivos enumerados.

### M.5 Sincronização posterior: Git, README, exclusões e requisitos

1. **Responsável pela integração:** partir do repositório atualizado pela equipe, registrar o commit de referência e comparar com o HEAD local identificado em M.2 e com os hashes do pacote. Resolver diferenças preservando as fontes e resultados científicos; não reaplicar cegamente arquivos sobre trabalho de outros integrantes. Nenhuma operação dessa sincronização foi realizada neste lote.
2. **Checklist Git:** revisar os 43 caminhos e os demais arquivos do trabalho anterior; decidir quais versões integrar. O CSV original já tinha blob no índice `1e180c5d52c37e3de24e2ad4a24ed42551ca8306`, preservado. A manutenção dessa adição não equivale a autorização ou realização de novo staging. Notebooks, módulos, documentos e testes não rastreados precisam de inclusão posterior pela equipe.
3. **README:** documentar caminhos do pacote, hashes/manifestos, ambiente EDA e ambiente ML separados, ordem de execução, kernel/frontend e leitura estática. Explicar os quatro níveis de reprodução; não prometer recarregar o modelo sem os pesos/scalers. Identificar que o runner histórico grava arquivos e que validação/execução futura deve ocorrer em cópia. Incluir interpretação administrativa, médias móveis como referência histórica e limites assistenciais.
4. **`.gitignore`:** decidir exceções somente para os CSVs agregados auditados ou fornecer entrega externa identificada e acessível ao avaliador. Preservar exclusões de segredos, logs, caches, microdados e modelos sem política própria. Confirmar que módulos QD, manifestos e requisitos entram no pacote; a regra genérica `*.csv` hoje exclui o derivado necessário.
5. **Requisitos:** integrar os dois arquivos de notebook sem modificar inadvertidamente os requisitos da API/pipeline. Verificar resolução/compatibilidade em ambientes novos, registrar dependências transitivas e instruções do kernel/frontend. Metadados locais e pins não comprovam disponibilidade em um novo ambiente. Uma futura reprodução integral ML exige autorização própria e identidade de nova rodada; não é condição artificialmente declarada concluída neste lote.
6. **Aceite da cópia de entrega:** conferir hashes, executar testes locais e EDA numa cópia limpa com os artefatos autorizados, verificar a leitura estática sem kernel e registrar nova evidência. Se qualquer arquivo ou documento mudar depois, emitir novo manifesto de entrega. Responsáveis e local de distribuição ainda precisam ser definidos pela equipe; nenhum link público ou publicação foi criado.

### M.6 Encaminhamento editorial à dashboard — proposto, não aplicado

Responsável pela dashboard deve revisar os textos com base no contrato/guia, mantendo os nomes internos de campos até uma integração coordenada. O lote 4 não alterou React/Streamlit ou a API.

| Local/alegação existente | Substituição proposta | Evidência e condição de aceite |
| --- | --- | --- |
| `web/src/components/MunDetail.tsx`: “falta atendimento aqui” | “Faixa alta do índice relativo experimental; requer investigação local.” | Não afirmar carência, demanda reprimida ou contratação a partir da faixa. Mostrar fórmula/universo, referências e limites. |
| `web/src/components/MapPanel.tsx` e detalhe municipal: “Índice de vazio” | “Índice relativo experimental (0–100)” | Informar composição e rodada; sem validação como medida assistencial. |
| `web/src/App.tsx`: “Maiores vazios” | “Maiores valores do índice experimental” | Não transformar ranking relativo em prioridade clínica ou distribuição de recursos. |
| Streamlit legado: produção chamada de demanda e meses observados chamados de completos | “Produção aprovada registrada”; “meses com valor observado” | Identificar processamento, fonte e denominador de meses; valor observado não certifica completude administrativa. |

Exibir ausência separadamente de zero, fonte/período/horizonte/coorte e limitações. Manter avaliações principal e complementar separadas; a inclusão dos 18 no painel territorial exige implementação e avaliação próprias. Não associar os MAE do notebook às previsões operacionais sem linhagem comprovada. A média móvel permanece a referência com menor MAE histórico agregado; “confiabilidade” e WAPE não são percentuais de confiança calibrados. Esses critérios são encaminhamento, não validação da interface existente.

### M.7 Verificações executadas e limites que permanecem

**23 testes aprovados, sem falhas, erros ou ignorados**, com o comando:

```powershell
python -B -X utf8 -m unittest tests.test_qualidade_datasus_csv tests.test_suficiencia_eda tests.test_auditoria_lote2.TestAuditoriaLote2.test_backups_e_preservacao_python_outputs_lstm
```

A validação local abaixo confere JSON/nbformat, AST, todos os objetos das células Python e metadados, oito PNG, QD-01 e as cópias literais das tabelas principal/complementar; apenas lê notebooks, manifesto e Git. A opção `--referencia` depende dos backups locais deste lote e é dispensável para validação estrutural em outro ambiente. Sem ela, o resultado declara que não fez comparação histórica.

```powershell
python -B -X utf8 scripts/auditoria/validar_entrega_notebooks.py --referencia logs/auditoria_20261114_lote4/backups --saida data/auditoria_20261114_lote4
```

Resultados em `validacao.json`, `inventario_entrega.json` e `testes_resumo.json`. O validador recusa sobrescrever os dois arquivos de saída. O `manifesto_final.json` registra hashes finais, arquivos novos/alterados e a conferência de que todos os demais arquivos iniciais e o índice Git permaneceram iguais, incluindo README, `.gitignore`, requisitos operacionais, CSVs, pesos/modelos e evidências anteriores. Nenhuma célula foi executada neste lote; testes não equivalem a uma nova execução EDA ou LSTM. Não se testou frontend ou instalou dependências.

**Limitações científicas que acompanham a entrega:** ausências e seleção de coortes; só dois ciclos anuais completos para calendário; janelas sobrepostas; um trimestre principal e três rodadas de robustez; três sementes exploratórias; heterogeneidade de volumes; adequação de agosto e procedência externa ainda limitadas; erro preditivo sem intervalo calibrado; pesos/scalers históricos não identificados e reprodução numérica não garantida. Essas limitações estão documentadas, sem invalidar a leitura descritiva do CSV ou alterar resultados.

**Pendências operacionais que impedem certificar a ferramenta assistencial:** equivalência semântica CSV–Oracle não demonstrada; componentes populacionais/CNES e referências territoriais sem integração certificada; correções locais ainda sem validação do fluxo operacional completo; linhagem das previsões/métricas/modelos servidos não comprovada; contrato sidecar ainda não integrado aos produtores/consumidores; índice não validado contra necessidade/acesso/filas e rótulos da interface ainda pendentes. Esses pontos exigem evidências/integrações próprias e não foram declarados resolvidos pelo fechamento documental.

**Critério de encerramento deste lote:** notebooks coerentes, resultados preservados, leitura acadêmica essencial disponível sem widgets e relação precisa dos arquivos necessários. A preparação local está concluída nos limites registrados; distribuição do pacote e teste em cópia limpa continuam pendências reais da equipe. Nenhuma publicação ou certificação assistencial decorre deste relatório.

## Apêndice — inventário inicial de integridade — registro histórico pré-lote 2

Este apêndice conserva o inventário e o critério de alteração daquela primeira auditoria. As referências abaixo à EDA como único arquivo alterado não se aplicam aos lotes posteriores. Para o conjunto inicial/final do lote 4, consultar os manifestos atuais.

Os caminhos abaixo foram inventariados e tiveram seus bytes identificados antes das alterações. A leitura em detalhe restringiu-se aos arquivos indicados nas seções anteriores; arquivos binários/modelos não foram executados ou desserializados. A conferência final exige que somente a EDA difira neste conjunto; os quatro documentos novos estão fora do inventário inicial.

| Caminho relativo | SHA-256 inicial |
| --- | --- |
| `.gitignore` | `0f275dc2afbf22a485429925b1563189f875cd0b6ee3e9095ac6bbf348a0b72d` |
| `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv` | `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1` |
| `data/iniciar_ingestao_noturna.ps1` | `d36b3fd281fa71d61f79699363a874875833030a60758682c69068c4620e2976` |
| `data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv` | `bfc8deec8241f2736a6ef6b74752597de1aef894a16d44da3f55476bae557c60` |
| `data/qualidade_datasus/manifesto_qualidade.json` | `8ae7e0560bab327bcc0a5b5a505798505dccf74d6e9a2e89d0a41da956b210be` |
| `docs/AUDITORIA_INDICE_BLOCO3C.md` | `765eb0062e490ef7fdf738e8990d413578a577196744f140a1598cfe81e2b78d` |
| `docs/AUDITORIA_ML_BLOCO3B.md` | `50802c3bf57e385d3eadce56bf89c4f12d64541e32d5da4f7fd6d5ef02d73924` |
| `docs/COMPATIBILIDADE_SIA_BLOCO2.md` | `59052b338f9032dd5304b7ca51f95522f571159df4283400bc09f6e9ce942f76` |
| `docs/INTEGRACAO_MAIN_2026-11-11.md` | `881d624523e1dcf69de8f1315d3dac4a72cd9a285a652d54abdc5d538d58411d` |
| `docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md` | `aa2359f0e1b66d948383ce964a248179755561e7eb00b945528207f803d1cf0a` |
| `docs/PLANO_VALIDACAO_REAL_VAL01.md` | `a99e33101c55edc2c4bbcb23dee715cd713339318f8d1cce0cc83ff50f8d09f7` |
| `docs/qualidade_datasus_csv.md` | `e276b6b19a41b45749e4e90501494164b661c61a6c702d078338a62464992e67` |
| `docs/REGISTRO_MELHORIAS_GEORGIA.md` | `a6ea7089abd5897bfc0d9ed8ede3cabd01dd420ad56bdb2a4b1795ad88deca85` |
| `models/.gitkeep` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `models/metricas.json` | `f8305e0600199530e81759cc9520cc64cd7c7bfda3b2b6e61d231a101535e456` |
| `models/modelo_baseline.joblib` | `325fb553908f543ea142101d41f038844a6dddbdb1e17f264435c8ad5682ee63` |
| `notebooks/01_crisp_dm_eda.ipynb` | `bf5772b9040b0af0e2f71910db8733ee093a4a3199a6e2b0765dc9bcd3d02165` |
| `notebooks/02_treinamento_lstm_auditoria.ipynb` | `724ff61a43799e68d61f6974f4c8e090aa972619a4939e3c51aa1ad18dc8ea25` |
| `README.md` | `2e0a1ea3080235093ec5c666b0ca3f9b91cd897714c0534a1c890eb3cf3e4f61` |
| `requirements-api.txt` | `4b5bc7430165252971068274cff21f79b0f0be0bb357f3882a7b03cde900617b` |
| `requirements.txt` | `a7440164fa72e6fad680179f44e7e5e5355dbc58dd4a6253888ff765fb8e61c3` |
| `scripts/_audit_sia_competencias.py` | `bb5dcc990108776255f8dc771ccaadaf6ba46f0acd55daf70bad821943e7c8fa` |
| `scripts/_gen_meso_map.py` | `850d2a399d9bd18aa7a50451094212b851032511f4b2b67a93bfda1a2d4a0644` |
| `scripts/auditoria/val01_select.sql` | `45a613ceb213ced0dd503aa0cbb095c854044f9502b8cf3ccd944a1cb8c8f27c` |
| `scripts/deploy_fisiomapa_aws.ps1` | `691ee21e3d63294d2825a49ae1cb086a3887d391830f551d59d4de7b57076272` |
| `scripts/export_snapshot.py` | `58d9f5e53aacea07c6fb270335aba0aa8a029db3becf37bcb4308e3777d3fb6c` |
| `scripts/iniciar_ingestao_overnight.ps1` | `b52626262e37395f075c495031dfc56240edd7999263c1a60dedacbb85a1c30c` |
| `scripts/oracle/01_criar_tabelas.sql` | `f9beac62f31a9c97eee76314cd7ecb48d58391c6fd060c3065ed9bd0fbd83c46` |
| `scripts/oracle/02_consultar_objetos.sql` | `8ec9a261b29aa0e2c749c4cc1dbc6eb29d2b17a6e8e6cadc33d383109ec41376` |
| `scripts/oracle/03_apagar_tabelas.sql` | `ba58c0593cea314bfac5850c9a86df2f4ea56ab2ebc66557c0f1c5e83c6b4104` |
| `scripts/qualidade_datasus_csv.py` | `494b6aafaa240b8d6f1c4724618079dbfe118ee9720965b1c0c35a81e130eaf8` |
| `src/__init__.py` | `08406e6d9db74ec2afa81e007fcf3ffa7257ca20e0e2c255e0b81e73a16e54c2` |
| `src/api/__init__.py` | `c1e9d66604cef0a008835952c05cdb92e515593c19b89e94ff41dae4e54d42d3` |
| `src/api/.env.example` | `57f0220c3c73273ec82800bf09e87c363243e3a6284d9e3d9777821be6c4b9b9` |
| `src/api/app.py` | `a60c08b4e307f7d4bc69fd8919166e4a0834416c97f9c1093ef852d501f364d8` |
| `src/api/dados.py` | `a80661e45a0af164ffaa5400fe6d3d2b2a0cb32c9fbfb4a03804b2fc80bcfa5f` |
| `src/caminhos.py` | `809139424ac2207e3720c91fa111f5489156cca58338937e8777079a0985696a` |
| `src/dashboard/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/dashboard/app.py` | `fedcd01962585ee1c3d9e6f9775b4bc3475552c8b65911cfa940719631e08c48` |
| `src/dashboard/apresentacao.py` | `808bdc99df72cd67e9062cdf01ab170d13fb167888853cea99dfdb770c783163` |
| `src/dashboard/README_LEGADO.md` | `4e567081453a33d579083ecf00805f1382f2a62b2a0df7a6152170b9a51d74b9` |
| `src/db/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/db/conexao.py` | `6dae2c4b7f4402847b28615a59c0b6eed28bb805a46055f0d700e6b35814c50f` |
| `src/db/criar_schema.py` | `280a16d311cab31d1477c8b8543258bc67406a8ccb231ced6e5d87fb7b6ae0e2` |
| `src/db/persistencia.py` | `ec0bae5e15cb6a875ff10a38866d4582b9195d2445fdadb4ebdf26498ae9fccd` |
| `src/db/schema_sql.py` | `8cfee38e4f41d7d6c0e27558be92961cd1505e3d58010c3adaf02e7051decbe0` |
| `src/db/schema.sql` | `f9beac62f31a9c97eee76314cd7ecb48d58391c6fd060c3065ed9bd0fbd83c46` |
| `src/db/sia_revisao.py` | `70f4dec865ea4b1fcdc8e9acd4eff32b43276940b2dfb2ad822090d5a3b85067` |
| `src/indice.py` | `320d1c7bea9f51238ea78ce9cbf1976c6b13933c297a9951c67f4999ab2504df` |
| `src/ingestao/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/ingestao/baixar.py` | `735399c9fbb14457f30fc66dd2aa71653d2c7b68e3ef2b44f33b4d91bb566742` |
| `src/ingestao/cnes_contagem.py` | `ecc9316a9d4a75507455c8725ea67531a8ad06722e202b0b04150ed75520b1a6` |
| `src/ingestao/datasus_pr.py` | `9d1f3d8aa6b28909607d25b6de8851970be532acc200b0ee84e9cb549fdac556` |
| `src/ingestao/disco.py` | `f4c2de3f5fd666d9248d3e0bb7d565af00278f0850d1eeda6ee0cde3d99c367d` |
| `src/ingestao/http_ibge.py` | `47de4ea8c30d5d22249b79ce891872cf1c580140504dad4bbfd13a546d66bb61` |
| `src/ingestao/mesorregioes_pr_map.py` | `5d93de0464f4ceb7dce45250277002356747224b4fc369832c9b3d5af8cad984` |
| `src/ingestao/overnight.py` | `8c155fe382adb9a7e6e4c5c6fd9f514f1a280681a22ace2c9c99d5149434b28d` |
| `src/ingestao/recorte.py` | `e6535f00a997433cb856c632e69567d6d35d7dd7e8f90138c7362763b8ecb255` |
| `src/ingestao/sia_planejamento.py` | `384df22ba1d6707ad0a1c6ae2689c530de8a902dba4753395ea6337f5781d22e` |
| `src/ingestao/sia_qualidade.py` | `d531d5e0febcc5a5c1ef9f5707861e0a0cfc4b5fd54d9680fe6a53d74b4aa275` |
| `src/modelo/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/modelo/treino.py` | `0abc14383f7aa59da6b012fd9b800bf51a4379698b49460f39abcf0ba8913102` |
| `src/modelo/validacao_temporal.py` | `d745f719941f7de3a77e7a5c42b5537f289b754d1fd0d153b7cc5363a7391f5a` |
| `src/pipeline.py` | `bc764f87328e0367d9a7139a634905c1eb7fbd28a30609304cf20df9265e49aa` |
| `src/tratamento/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/tratamento/limpar.py` | `945583f777736b99efa038193555a0cba956b6eb9d17a83bb5cb538ef98eed6d` |
| `src/tratamento/painel.py` | `4935a179a4570ff5ae6cd7eeb30b3579b7a81ce4986e291fe84a4cffdde885d9` |
| `tests/test_api_integracao.py` | `d85300cf96d6219b783186d3ca9baf0a4e5d3840ff77a11843d302375de0d48b` |
| `tests/test_cnes_contagem.py` | `80c70dabd9b7aa55f6a930604206ea53c0f957840186954001382e1cae5c16b4` |
| `tests/test_cnes_integracao.py` | `282cee179d885d70f436a03a8689aa8e2b7c8e08daa8275cf57f9f8cb029260d` |
| `tests/test_dashboard_apresentacao.py` | `c81b75b18eddf95f0e8e3653d54116a0ed79cbb9fa8f477f701927e79c8aa9ef` |
| `tests/test_indice_auditoria.py` | `22ef027783cb150080323a37f7c66c16d19e289b5a0e6605d71480c1ef4314b7` |
| `tests/test_indice.py` | `ee5e9dee90b98419d01b959ddd85477473f51f53ced6e7a5f7de90dd6a66443d` |
| `tests/test_integracao_configuracao.py` | `cb8c7e80972e866ba06fbc8117db19b15c4e8c5426f7444d6687e1b46b20e099` |
| `tests/test_integracao_ingestao36.py` | `c34a529e7f58d834da3556fac1cfa87c6fc067dffb57131e503f52295e557fd7` |
| `tests/test_integracao_persistencia.py` | `8798a6b1d4d4e33af84b2a8b04e7f8775aa2c1bc834f14b532922c45e1a92381` |
| `tests/test_ml_temporal.py` | `b145ae39c10ceb8cf14b322990c133418e3746f053d9b57d9dd453026ec0fbe7` |
| `tests/test_oracle_contrato.py` | `9c1765b30d26957c26fb3bdf635ed4210d35ff1eb2f5ac6d6e500ea092a003e2` |
| `tests/test_painel_cadastro.py` | `1a35e24ecc37719691b75e60253e4189571463487c1c35a98dd3ca7982f6f3b6` |
| `tests/test_painel_historico.py` | `12da552d2cc87773663d2dfcaa5450038d5dcc2faef5dc088fec61ba5bea9887` |
| `tests/test_painel_leitura.py` | `bac5052790889081e5d0ef70b4fe18a3cbea2213f698b226293e82ba782de1f9` |
| `tests/test_painel_limites.py` | `3681dea6b307eef05ace938b706313bd88ae0a05fe5a90e0eea9dd9f6388a6db` |
| `tests/test_painel_tratamento.py` | `c774267dab822393ab92e4d913381c97e00649d9da2548dd8804d97bcaea46ca` |
| `tests/test_painel_validacao.py` | `515214d8f7028410f0071115b1bea6a1e63b3499ca9bf7cec5d818e0b85f2d67` |
| `tests/test_qualidade_datasus_csv.py` | `204aa69b1bc6f7c3a7c2ddbbbe7c4640f708489f2fd2768fd9f4956e1e3f8a60` |
| `tests/test_sia_consumidores.py` | `ca4d92600aaa050d7d5a6be8ee39e993dfe100339c6c8b25987de1e5c6df2107` |
| `tests/test_sia_integracao.py` | `dba9f18e45c34efd566f48ee3a6109f5dcc32aadc46c3bf61c5ac2c93f5bddcc` |
| `tests/test_sia_persistencia.py` | `f1741721b7cc569206790e8c6b65e9fe990602ffd95d8c2c8de2ca74bbdf0d9f` |
| `tests/test_sia_planejamento.py` | `6d1b6d60b92a0dfcd67fd8c5b4cc9bb8dd61fcc6020db22c954f2d30ed669b1d` |
| `tests/test_sia_qualidade.py` | `15e547af6e50adc2de574a27464e0d23287145648b063e0b8ae3c79bd8d87b53` |
| `tests/test_tratamento.py` | `03dd7c12d27cde54ffccf27b47c988109e04d177b17b0c2955e2ae0ef91fc8e7` |
| `tests/test_val01_select.py` | `d418ca10f551b1a8d4a20161056114354280fe55a9984e59216f6a28a5d3cfab` |
| `web/.env.production.example` | `4f925b7871dfbe04d5dea977f545909c16a0694693d456865e5b96a244c796ec` |
| `web/.gitignore` | `2031f2ff132c0e6ff35e38e7e32fbdd616f4a6a937d0b1b17423428cc7d1462b` |
| `web/.oxlintrc.json` | `b4d344818a1e1bf43997e4744a9153c8eef770c98b58229cd86363dabb85ded4` |
| `web/index.html` | `8f8c92fc6bb2481cc45eebb9f02bd080fa7236fe2ef8553f02bad633d9b31919` |
| `web/package-lock.json` | `9f8c241a7a814d4843af6c329951d1cd9ccf0fc62f1a74926a91a5ac897bbca8` |
| `web/package.json` | `f49a56af627446c4049bbf8fd627370841096e47df3eedd5c277fe36cef10934` |
| `web/public/favicon.svg` | `0313bc3240eba4e214b592bad16a35f4f45da0aed50fa700c402ea94290ceec0` |
| `web/public/icons.svg` | `b45fa506195cfcdef406ba9f0c77b36ddc1a7c224040926ec70abc2fdea7b93a` |
| `web/README.md` | `cb8a32b4cb0e9c3a1d9a0c77746942cde2cbf0d04489a53fb44b1551c1a220cf` |
| `web/src/api.ts` | `584ecd895e2c0cbc819762413c64febb6c24289fc3b0e1009cbf3e25a918b22b` |
| `web/src/App.css` | `28bdbb2183f0a55b88700b9a99a6050fb18f24f7e81d7352eab1675a868bc606` |
| `web/src/App.tsx` | `a43b731d117248d41bcb7f3226ce92dbb2481b2c4ec17d690cecbd29fd6d177c` |
| `web/src/assets/hero.png` | `881ffbcaafc212e49addad08846a5b82761355fa20624253af3477ba33262c5c` |
| `web/src/assets/react.svg` | `35ef61ed53b323ae94a16a8ec659b3d0af3880698791133f23b084085ab1c2e5` |
| `web/src/assets/vite.svg` | `5be21acd42eb7b896e517f4e0f0f11eb5c5d9e54fbbcebe9453f033008fcca6f` |
| `web/src/components/CompareBars.tsx` | `00dd0815f0815ac9c86912b6e4e4bf74e70c5d3729b7b38cd74c4fcf9ee9aec1` |
| `web/src/components/MapPanel.tsx` | `1202a69f08811ab891a642ebb1028ffc356e9f008f50f094f3a9330d05ec12e3` |
| `web/src/components/MunDetail.tsx` | `0e0a2658f260b1c8b17dd5c2c0a6387964243cfb591346371b13188f5e4438e0` |
| `web/src/components/SparkBars.tsx` | `eb46f4557c49b0c799477ea42237c07a97438896a96ceb536070211f080750f6` |
| `web/src/index.css` | `6d7d4a7f2653bc00a67b44fef63528b3a07ffb89ee9db78d6aa3374ffadc69af` |
| `web/src/main.tsx` | `d4f3a194baaa2acd3b537cb707d426e7c66c306578102de433b31f15e7cd6b00` |
| `web/src/types.ts` | `058358621990075206c276e6d0768a562e7647bc2a5931543ec69a828a70eb1d` |
| `web/src/utils.ts` | `122940d6456eebdcfb28d47200532542493bf254acfd855688d3bc9b502e14d9` |
| `web/tsconfig.app.json` | `8e5d12ba330e7d86409edec74b95451e0db22ee09b9426c94b5bf817571eddb0` |
| `web/tsconfig.json` | `770b4140bbb581e2dfd9ea9946ffc9c75a1d86ba7d2db5f77c83e37cbdf9d808` |
| `web/tsconfig.node.json` | `d366cc0827139db39c61815f22491bbfda56c654354a42ad7795143d314e45e8` |
| `web/vite.config.ts` | `1a5d5232a98a77369b9851426c5ceaa507a1a5879bd4ac5cd6a25eb9e0957964` |
