# Contrato de dados e interpretação — FisioMAPA

Versão documental de 14/11/2026, proposta para integração. Nenhum campo Oracle/API, fórmula ou componente foi alterado nesta rodada. O [contrato de entregas](../config/contrato.md) permanece preservado; este documento especifica o significado dos indicadores. O [guia gerencial](GUIA_INTERPRETACAO_GESTOR.md) descreve seu uso, e o [relatório](AUDITORIA_CONSOLIDADA_DADOS.md) registra evidências e impedimentos.

## Regras comuns e estado da integração

**Atualização do lote 3 (14/11/2026):** `previsto_baseline=0` passa a ser preservado na persistência local; baseline ausente permanece NULL, sem usar o principal. Valores inválidos bloqueiam o lote antes da conexão. A proporção 60+ já exigia nove faixas; a validação agora também confere variável 93/Pessoas, período 2022, sexo total, declaração da idade total e duplicatas mesmo quando o valor está ausente. Não houve recálculo ou alteração do Oracle. A seção L da auditoria contém diagnóstico e checklist vigentes; os registros do lote 2 abaixo são históricos.

### Contrato mínimo de rastreabilidade operacional — proposta local v1

O sidecar deve ser criado por uma execução operacional futura autorizada, com identificação anterior ao processamento. **Não foi criado um manifesto fictício para os resultados legados.** O verificador puro `scripts/auditoria/rastreabilidade_operacional.py::validar_manifesto_rodada` recebe um dicionário, sem acessar arquivos, modelos, Oracle ou API. O resultado verifica estrutura e declarações, nunca certifica execução ou origem oficial.

| Campo do sidecar | Conteúdo exigido e vínculo |
| --- | --- |
| `versao_contrato`, `rodada_id`, `gerado_em` | `fisiomapa-rodada-v1`, ID criado antes da execução e data com fuso. |
| `fonte` | `origem`, `versao`, `painel_sha256`, `codigo_sha256`; manifesto dos arquivos oficiais e parâmetros da extração acompanha a fonte. Hash de consulta não substitui hash do painel. |
| `modelos`, por ID | `familia`, `versao`, `parametros`, `transformacoes`, `inicio`/`fim` de treino e `coorte_treino_sha256`. Modelo aprendido exige `pesos_sha256` e `scalers_sha256`; lista vazia exige `normalizacao="nenhuma"`. Média móvel registra janela/regra, sem inventar pesos/scaler. |
| `avaliacao` | `inicio`, `fim`, `coorte_sha256`, `alvos_sha256`, `n_alvos`, `unidade`, `metricas`. Coorte precisa preservar códigos e chaves das observações junto de seu manifesto. |
| `avaliacao.metricas[]` | `modelo_id`, mesma coorte/alvos/número/unidade da avaliação e MAE; RMSE e MAPE quando aplicáveis. MAPE exige `n_alvos_mape`, exclusões explícitas e NULL se nenhum alvo válido; não é acurácia. |
| `previsoes` | `modelo_id`, `baseline_id` quando disponível, `inicio`, `fim`, `n_municipios`, `n_linhas`, `coorte_sha256`, `sha256` da saída; três competências consecutivas, distintas da avaliação. |
| `indice` | `sha256`, `previsoes_sha256`, `coorte_sha256`, `formula_versao`; a referência deve apontar à mesma saída e população municipal daquela rodada. Referências IBGE/CNES e pesos ficam no manifesto da fórmula/entradas. |
| `api`, quando observada | `rodada_id`, `indice_sha256`, `resposta_sha256`; endpoint/data da observação devem acompanhar a evidência da resposta. Sem observação, manter etapa não verificada. |

Um ID de modelo identifica **um ajuste**, não apenas uma família. Se houver refit prospectivo, ele recebe outro ID/pesos/scalers e período; métricas apontam ao modelo retrospectivo, previsões ao prospectivo. A relação entre ambos e a política de refit deve constar da versão metodológica, sem apresentar pesos prospectivos como aqueles avaliados. O mesmo município pode estar no treino e teste temporal; chaves de observações e cortes devem permitir auditar separação, e a mera igualdade de contagens não basta. O verificador confere datas/referências declaradas; inspeção dos arquivos e das chaves efetivas continua necessária.

Validação local não garante que os hashes declarados existam, que o modelo foi executado, que fonte seja oficial, que Oracle e arquivos sejam atômicos ou que a API implantada use a mesma rodada. Isso exige conferência independente de bytes/observações da execução e resultados do consumidor. As fixtures completas nos testes são sintéticas e não integram os dados reais.

**Plano de integração, não executado:** gerar e preservar sidecars versionados; verificar falhas entre escrita de artefatos, previsões e índice em ambiente isolado; projetar vínculo Oracle por rodada e política de promoção/retorno; somente depois revisar produtor/consumidor e qualquer migração/campo público mediante autorização específica. Não sobrescrever histórico nem preencher `rodada_id` legado por proximidade de horários. Não mudar API pública ou schema para ativar esta proposta neste lote.

### Semântica ainda não certificada no legado

Os 1.546 pares em 235 municípios somam CSV−Oracle=18.679, sempre positivo, mas falta identificar a causa. O antecedente TabNet e seus parâmetros não foram localizados. Além de movimento/realização e instrumentos, deve-se confrontar **UF do arquivo PAPR** com o universo efetivo da extração por residência: a inclusão de atendimentos fora do PR permanece hipótese a verificar, sem prova de fluxo individual. Não usar saldos acumulados próximos para declarar equivalência.

`models/metricas.json` declara LSTM/399 municípios, sem período/alvos/ID suficientes. Não demonstra qual modelo gerou cada uma das 1.197 previsões ou qual avaliação corresponde a elas. Não há vínculo comprovado com a LSTM CSV. Aritmética do índice já conferida não valida o conceito assistencial. Taxas, previsões, erro servido e índice permanecem sujeitos às condições das fichas abaixo.

**Atualização de 14/11/2026, lote 2:** consultas somente leitura VAL-01 e conciliação foram realizadas; veja o [registro vigente](AUDITORIA_CONSOLIDADA_DADOS.md#k-lote-2--conciliação-oracle-qd-01-e-reprodução-final). Afirmações abaixo de “não consultado nesta rodada” pertencem ao levantamento anterior e ficam substituídas pelos resultados deste complemento: cadastro PR=399, SIA=14.364, previsões=1.197 (set–nov/2026) e índice=399. O cadastro global tem 5.571 municípios. A fonte textual declara população **2026**, Censo **2022**, CNES sem competência estruturada. Isso reconfirma metadados declarados, sem autenticar o conteúdo oficial.

As correções locais retiram os zeros provisórios do cadastro IBGE, preservam ausência no merge CNES e no bind municipal e interrompem obtenção CNES parcial. Não foram executadas contra Oracle nem saneiam o estoque anterior. `fisioterapeutas`/taxa já aceitam NULL no schema encontrado; não houve migração ou mudança do contrato público da API.

### Adequação de exposição por indicador

Esta matriz complementa as fichas de significado, fórmula, unidade, fonte, período, cobertura e limitações abaixo. **D** = adequado à descrição no recorte validado; **R** = depende de ressalvas e comprovação indicada; **I** = inadequado à interpretação assistencial atual. Uma exposição R não autoriza publicação enquanto sua condição estiver pendente.

| Indicador | Exposição e cobertura atual | Condição mínima de publicação além da ficha abaixo |
| --- | --- | --- |
| `qtd_aprovada` | D no CSV de 397; R para `atendimentos` Oracle 399 | Identidade da extração, processamento/território declarados, ausências visíveis; Oracle exige conciliação semântica e de zeros. |
| `demanda_obs_3m` | R, painel Oracle; últimos meses jun–ago/2026 neste acervo | Três competências explícitas, grade válida e origem comprovada; agosto não certificado como completo. |
| `demanda_3m` | R, 399 municípios/set–nov/2026 | Três previsões ligadas à mesma rodada/modelo/cadastro, sem soma parcial. |
| `demanda_por_10k` | R, 399 armazenados; I como necessidade populacional | Referências IBGE/numerador territorial e temporalmente compatíveis, ainda não comprovadas. |
| `fisioterapeutas` | R, 399 armazenados; I como oferta SUS efetiva | Competência CNES, IDs/filtros/cobertura e origem de zeros documentados. |
| `fisios_por_10k` | R; I como acesso/capacidade | Todos os requisitos CNES e população positiva/compatível; aritmética isolada não basta. |
| `previsto` / `previsto_baseline` | R, 1.197 pares operacionais | Modelo/scaler/dados/corte/horizonte e avaliação rastreáveis; distinguir Ridge de média móvel. |
| MAE, RMSE, MAPE | D como resultados históricos identificados; R para avaliar produtos servidos | Mesmos alvos/coorte/período, escala original, exclusões de MAPE e vínculo com artefatos. RMSE não consta do JSON operacional atual. |
| `indice_vazio` / `prioridade` | I como vazio ou prioridade assistencial; R apenas como composição experimental | Fórmula e universo da rodada, pesos/cortes/limites visíveis e vínculo entre componentes; validade assistencial externa pendente. |

### Suficiência QD-01 no contrato descritivo

As classes são “Apto para análise descritiva”, “Interpretar com cautela” e “Não conclusivo”, sempre para **pergunta + município/região + período**. Requisitos do contraste de duas janelas de seis meses: 12 valores (172 aptos/225 não conclusivos); história de 35 meses: 130 integrais/267 parciais sob cautela; elegibilidade preditiva: 197 principais/18 complementares sob cautela/182 sem teste completo. A pergunta com denominadores compatíveis continua não conclusiva para 397. Coorte regional apta não certifica universo regional. A regra está implementada e executada na EDA, sem integração visual nesta rodada; [o guia](GUIA_INTERPRETACAO_GESTOR.md) orienta a leitura.

O limiar de oito janelas é o protocolo histórico, não uma calibração de suficiência estatística. A descrição de trechos disponíveis não autoriza inferência sobre a trajetória integral. Nenhuma categoria indica confiança estatística, demanda reprimida, prioridade de contratação ou qualidade clínica.

### Evidência de consistência dos produtos armazenados

Na exportação do lote, os 399 índices coincidem com o recálculo da fórmula atual e as faixas armazenadas; `demanda_3m` coincide com a soma das três previsões, com diferença máxima de representação ≈1,82×10⁻¹². A taxa prevista difere no máximo ≈0,000050, compatível com NUMBER(14,4). Taxa CNES e idosos do índice coincidem com o cadastro exportado. Isso resolve a conferência aritmética **deste snapshot local**, sem identificar o modelo gerador, certificar semântica da fonte ou garantir consistência de futuras rodadas servidas. SELECTs individuais não constituem snapshot transacional global.

**Retificação no lote 3:** o risco `valor_baseline or previsto` foi corrigido localmente: zero é preservado, ausência vira NULL e inválido bloqueia antes da conexão. Não houve saneamento das previsões armazenadas, nem é possível inferir incidência histórica sem artefato anterior à persistência. A API não reconcilia aritmeticamente cada nova rodada; os requisitos de rastreabilidade continuam abertos.

Cada valor publicado deve acompanhar identificação da fonte/versão/hash, data da extração, referência temporal, território, unidade, cobertura, transformação e estado de validação. Atualização de um resultado exige preservar essas referências e verificar os consumidores. Não existe frequência automática certificada por esta auditoria.

O CSV de referência tem SHA-256 `376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1`, 397 municípios, setembro/2023–agosto/2026. Sua referência declarada é processamento, residência, SIGTAP 0302 e quantidade aprovada. Agosto está fora da análise principal. A API lê Oracle, sem importar a EDA ou a tabela de encaminhamentos. Igualdade de nomes de colunas ou códigos não estabelece equivalência entre essas fontes.

Ausência deve permanecer `null`/não disponível, acompanhada do motivo conhecido. Zero exige observação explícita e rastreável. Não somar ausências como zero nem emitir taxas com denominador ausente, não positivo ou temporalmente incompatível. `simulado=false` não comprova procedência oficial. A API atual declara procedência, completude e validação empírica não verificadas; uma lista `preliminares=[]` não certifica competências completas.

Códigos do CSV têm seis dígitos e os do Oracle/API sete. A correspondência exige catálogo validado, unicidade e cobertura, sem acrescentar um dígito arbitrariamente. Residência e localização de serviços são referências distintas. Mesorregiões históricas não devem receber o rótulo de região de saúde.

## Indicadores observados e descritivos

### `qtd_aprovada` / `atendimentos`

- **Exibição:** “Procedimentos de fisioterapia aprovados registrados”. **Descrição/unidade/cálculo:** quantidade de procedimentos, soma de quantidades aprovadas dentro do recorte; não é contagem de pessoas.
- **Fonte/tempo/território:** CSV SIA/SUS identificado acima, mês de processamento e município de residência. O produtor atual de microdados usa `PA_QTDAPR`, `PA_MUNPCN` e procedimentos iniciados em 0302; exige `PA_CMP` igual ao mês extraído do arquivo. A adequação dessa regra ao conceito de processamento ainda exige conciliação com `PA_MVM` e documentação oficial. O contrato do CSV não pode ser atribuído automaticamente ao Oracle.
- **Ausências:** 3.634 no CSV; nenhum zero observado. Grade criada atualmente usa NA; o schema Oracle de quantidade não nula não conserva esse estado como linha persistida.
- **Limites/não exibir:** não apresentar como pacientes, acesso, demanda reprimida ou atendimento ocorrido no mesmo mês. Não afirmar autenticidade de zero legado sem proveniência.
- **Atualização/Oracle:** nova extração requer versão, origem e política explícita de revisão; não sobrescrever o CSV nem usar o banco para completá-lo. Divergências históricas Oracle–CSV seguem abertas.

### `diferenca_equivalente`, `variacao_pct_equivalente` e diferenças adjacentes

- **Exibição:** “Diferença de produção registrada” e “Variação da produção registrada (%)”. **Cálculo/unidade:** B−A em procedimentos; 100×(B−A)/A em %. A comparação anual usa somas fevereiro–julho/2025 e fevereiro–julho/2026, nos mesmos 172 municípios; comparações adjacentes usam somente pares do mesmo município e meses consecutivos disponíveis.
- **Fonte/tempo/território:** CSV, processamento/residência; explicitar as duas janelas e a coorte. Resultados regionais somam somente sua parcela comparável, com n e universo visíveis.
- **Ausências:** suspender a comparação completa se faltar algum dos 12 valores; percentual indefinido quando A=0. Não atravessar lacunas temporais.
- **Limites/não exibir:** sem teste de significância ou causalidade; percentual grande com base pequena não mede urgência. Não comparar somas de conjuntos municipais diferentes como mudança homogênea.
- **Atualização/Oracle:** recalcular com a mesma regra após validar versão e cobertura. Não transplantar percentuais do CSV para séries Oracle sem equivalência demonstrada.

### `volume_observado`, disponibilidade e `encaminhamento_administrativo`

- **Exibição:** “Soma dos meses disponíveis”, “Meses com valor / 35” e “Conferência documental sugerida”. **Cálculo/unidade:** soma dos valores presentes com pelo menos uma observação; disponibilidade=100×n/35; maior lacuna=maior sequência de meses sem valor. Encaminhamento é texto determinístico, sem unidade ou pontuação de prioridade.
- **Fonte/tempo/território:** CSV, 397 municípios de residência, setembro/2023–julho/2026; contraste anual conforme seção anterior. Coorte histórica completa n=130.
- **Ausências:** preservar posição das lacunas; texto identifica ausências dentro e fora dos 12 valores. Ausência total não gera soma zero.
- **Limites/não exibir:** soma com exposições distintas não gera ranking de necessidade. Os seis grupos são descritores exclusivos; concentração ≥50% e sequências de sinais não são critérios assistenciais validados.
- **Atualização/Oracle:** atualizar junto da EDA, mantendo indicadores anteriores e controles de invariância. Tabela não exportada nem integrada à API; não presumir sua presença no banco.

### `demanda_obs_3m`

- **Exibição:** “Produção registrada nos três meses finais do painel”. **Cálculo/unidade:** soma de `atendimentos` por município nas últimas três competências observadas do painel preparado; procedimentos/intervalo informado.
- **Fonte/tempo/território:** Oracle via `src/api/dados.py::montar_board`; meses em `meta.meses_obs_3`; referência municipal do painel, cuja equivalência com residência/processamento do CSV continua pendente.
- **Ausências:** o painel atual bloqueia grade incompleta ou inválida; não aceitar um resultado parcial como três meses completos oficiais. Um intervalo com menos de três meses deve ser identificado como tal.
- **Limites/não exibir:** “observada” significa armazenada e validada localmente; não rotular “demanda” ou “três meses completos” oficiais sem comprovação.
- **Atualização/Oracle:** atualizar com o painel e suas datas; não confundir os últimos meses observados com os próximos meses previstos.

## Previsões e avaliação

### `previsto` / `previsto_baseline`

- **Exibição:** “Produção registrada prevista — modelo [nome]”. **Descrição/cálculo/unidade:** previsão mensal em procedimentos; `previsto_baseline` corresponde ao baseline Ridge no produtor atual. Não são observações nem pessoas.
- **Fonte/tempo/território:** produto derivado. Notebook: CSV, teste retrospectivo maio–julho/2026, 197 municípios; complemento 18. Módulo operacional: Oracle preparado, teste nos três últimos meses e projeção para os três seguintes; procedimento e escalas diferem do notebook.
- **Ausências:** não fabricar previsões para entrada inelegível; flag de disponibilidade e motivo de supressão devem ser explícitos. Baseline é opcional: campo ausente/None/NA/NaN produz NULL no produtor local corrigido, enquanto zero numérico é válido. Não há substituição pelo principal; valores negativos/não finitos/textuais/booleanos são rejeitados antes da persistência.
- **Limites/não exibir:** não publicar como necessidade futura, fila, demanda reprimida, capacidade ou previsão com confiabilidade garantida. Suprimir quando não houver vínculo verificável entre modelo, dados, horizonte e avaliação; critérios quantitativos de supressão ainda precisam de validação.
- **Atualização/Oracle:** registrar modelo/pesos/scalers, hash da base, corte, municípios, versão e horizonte. A validade da associação entre as previsões hoje armazenadas e os artefatos locais não foi demonstrada.

### `MAE`, `RMSE` e `MAPE`

- **Exibição:** “Erro absoluto médio (procedimentos)” e “Raiz do erro quadrático médio (procedimentos)”; MAPE deve ser “Erro percentual absoluto médio (%)”, nunca acurácia.
- **Cálculo/unidade:** MAE=média de |real−previsto|; RMSE=raiz da média de (real−previsto)², calculados na escala original. MAPE=100×média de |erro/real| somente nos alvos observados diferentes de zero, com essa exclusão documentada; o módulo operacional informa o total de alvos e quantos entram no MAPE, permitindo identificar a quantidade excluída. MSE das curvas LSTM está na escala transformada e não é comparável numericamente aos erros originais.
- **Fonte/tempo/território:** notebook principal, mesmos 591 alvos em 197 municípios, maio–julho/2026: média móvel 212,60/603,81; LSTM 249,14/1.315,10; Ridge 328,64/1.649,72 (MAE/RMSE). Complemento: 54 alvos em 18 municípios, sem combinar as coortes. A LSTM não supera a média móvel no resultado agregado.
- **Ausências/limites/não exibir:** alvos ausentes inviabilizam sua avaliação. Não transformar MAE/RMSE em intervalo preditivo ou erro garantido individual. MAPE é indefinido nos zeros e instável em bases pequenas; informar quantidade de exclusões.
- **Atualização/Oracle:** `models/metricas.json` consumido pela API declara 399 municípios: MAE média móvel 180,87, Ridge 200,46 e LSTM 209,35. Não traz período/hash/vínculo de modelo suficientes nem RMSE. Não substituir esses números pelos do notebook ou calcular evolução entre eles. Exibir desempenho de previsões servidas depende desse vínculo e de avaliação verificável.

### `demanda_3m`

- **Exibição:** “Produção prevista para três meses”. **Cálculo/unidade:** Σ `previsto` dos três meses; procedimentos no trimestre de previsão.
- **Fonte/tempo/território:** `src/indice.py::calcular_indice`, previsões por município do painel; produtor exige exatamente os três meses imediatamente após o último mês observado. Não é necessariamente trimestre civil.
- **Ausências:** produtor bloqueia mês faltante, duplicata, valor não finito/negativo ou município incompatível. Não calcular soma parcial.
- **Limites/não exibir:** não significa demanda futura total, pessoas ou necessidade não atendida. A conciliação local do lote 2 confirmou soma/horizonte do acervo exportado; a API continua sem repetir essa reconciliação aritmética para cada rodada carregada.
- **Atualização/Oracle:** exige a mesma rodada de previsões, corte e cadastro; nome interno preservado por compatibilidade. A interface deve usar o rótulo recomendado após revisão de integração.

### `demanda_por_10k`

- **Exibição:** “Produção prevista em três meses por 10 mil habitantes”. **Cálculo/unidade:** `demanda_3m`×10.000/população; procedimentos previstos/10 mil residentes/intervalo de três meses.
- **Fonte/tempo/território:** mesma previsão e cadastro populacional do índice; competência da previsão e ano populacional devem ser explicitados, com território compatível.
- **Ausências:** não calcular sem população positiva e validada ou com previsão incompleta.
- **Limites/não exibir:** não é taxa de pessoas necessitando atendimento nem taxa anual. Sua interpretação territorial depende de compatibilidade entre residência do numerador e população do denominador, atualmente não comprovada para o Oracle.
- **Atualização/Oracle:** recomputar na mesma versão da população e previsão; impedir publicação interpretativa enquanto referências temporais e semânticas estiverem sem comprovação.

## Denominadores e oferta

### `populacao`

- **Exibição:** “População residente — ano [referência]”. **Descrição/unidade:** residentes, inteiro positivo; não é produção. **Fonte/cálculo:** ingestão consulta IBGE agregado 6579, variável 9324, último elemento da lista de períodos retornada. Neste lote foram lidos valores e fonte armazenados no Oracle, sem obter nova série populacional do IBGE.
- **Tempo/território:** fonte textual dos 399 registros PR declara 2026, conferida em Q14; não há coluna estruturada específica para cada referência nem manifesto oficial que autentique essa versão.
- **Ausências:** sem imputação de população; ausência invalida taxas.
- **Limites/não exibir:** não apresentar a última estimativa como população observada em todos os 35 meses; não combinar com numerador de estabelecimento sem justificar o conceito.
- **Atualização/Oracle:** manter versão/ano e auditar revisão do cadastro; o join atual replica um snapshot municipal em todo o histórico, sem reconstruir denominadores anuais.

### `pct_idosos`

- **Exibição:** “Residentes com 60 anos ou mais — Censo 2022 (%)”. **Fonte/cálculo/unidade:** IBGE/SIDRA 9514, variável 93; soma de categorias de 60+ / total do mesmo Censo. Internamente proporção 0–1; multiplicar por 100 somente na apresentação, uma única vez.
- **Tempo/território:** 2022, município de residência, código IBGE de sete dígitos. Em Q14 foram conferidos os valores armazenados e sua faixa 0–1, sem reproduzir a extração censitária.
- **Ausências:** ausência bloqueia painel/índice; não inferir escala pela magnitude nem dividir automaticamente por 100.
- **Limites/não exibir:** proporção censitária não é estimativa atual de idosos nem medida de necessidade de fisioterapia. Não multiplicar por população de outro ano e chamar o resultado de contagem observada de idosos.
- **Atualização/Oracle:** preservar ano, categorias etárias, denominador e fonte. Não misturar versões ou tratar alterações de estimativa como mudança clínica.

### `fisioterapeutas`

- **Exibição:** “Identificadores profissionais distintos, CBO 2236, por município — competência [referência]”. **Fonte/cálculo/unidade:** CNES PF, IDs profissionais distintos dentro do município; não contagem de vínculos nem equivalentes de jornada. Mesmo profissional pode aparecer em municípios diferentes.
- **Tempo/território:** competência do arquivo CNES escolhido e município associado ao cadastro profissional/serviço; não residência do paciente. Não há evidência estruturada suficiente da competência do estoque hoje armazenado.
- **Ausências:** processador bloqueia registros filtrados sem ID; a correção local do lote 2 usa NA no cadastro IBGE e no merge sem correspondência, e None no bind municipal. Falha de obtenção/interpretação de uma UF interrompe a consolidação. Zero explícito recebido é preservado; ausência de registros não vira zero. Um zero CNES legado foi encontrado no Paraná, sem origem reconstituída.
- **Limites/não exibir:** não denominar oferta SUS, profissionais disponíveis, capacidade ou serviços. Não somar contagens municipais como total estadual de pessoas únicas. Não inferir falta de oferta de um zero sem origem demonstrada.
- **Atualização/Oracle:** preservar competência, regra de ID, CBO e cobertura; validar filtros SUS, estabelecimentos e carga horária antes de indicadores de oferta efetiva. O cadastro atual não atende esses requisitos.

### `fisios_por_10k` e outras taxas por 10 mil

- **Exibição:** “Profissionais identificados no cadastro por 10 mil residentes — referências [CNES/IBGE]”. **Cálculo/unidade:** fisioterapeutas×10.000/população; profissionais cadastrados/10 mil residentes. O produtor arredonda a duas casas e o painel confere coerência com tolerância absoluta de 0,005000000001.
- **Fonte/tempo/território:** CNES e IBGE das duas seções anteriores; explicitar competência do estoque, ano populacional e diferença entre localização de serviços e residência.
- **Ausências:** sem numerador rastreável ou denominador positivo, não emitir taxa. Zero produzido por merge/persistência não demonstra ausência de profissionais.
- **Limites/não exibir:** aritmética correta não comprova compatibilidade temporal, oferta SUS ou acesso. Taxa de produção observada por 10 mil ainda não foi implementada na EDA por falta de denominadores compatíveis; não inventá-la com o cadastro atual.
- **Atualização/Oracle:** recomputar após validar ambos os componentes; evitar recálculo independente na interface com fontes ou arredondamentos diferentes. Validade assistencial não demonstrada.

## Índice experimental e faixas

### `indice_vazio`

- **Exibição recomendada:** “Índice relativo experimental de pressão potencial (0–100)”. **Descrição/fonte:** composição em `src/indice.py`, calculada sobre cadastro e previsão validados localmente; não é diagnóstico de vazio assistencial.
- **Cálculo/unidade:** `b = z(demanda_por_10k) − z(fisios_por_10k) + 0,5×z(pct_idosos)`, com desvio populacional (`ddof=0`); série constante tem z=0. Índice=`100×(b−mínimo)/(máximo−mínimo)`, arredondado a uma casa. Quando b é constante, valor convencional 50. Unidade: pontos relativos à rodada, sem significado probabilístico.
- **Tempo/território:** três meses futuros + snapshots CNES/IBGE; comparação entre municípios presentes na mesma rodada. Alterar o conjunto ou seus extremos pode alterar o índice de um município sem mudar seus próprios dados.
- **Ausências:** produtor rejeita entradas inválidas ou incompletas; preservação e proveniência dos zeros CNES/SIA legados continuam pendentes.
- **Limites/não exibir:** pesos e composição não foram validados contra necessidade, filas, acesso ou desfechos independentes. Não usar “falta atendimento”, “vazio assistencial comprovado”, percentual de necessidade ou insuficiência. Não comparar pontos entre rodadas como uma escala absoluta. Uso assistencial/publicação sem ressalva está impedido; exibição experimental exige referências comprovadas e aviso explícito dos limites.
- **Atualização/Oracle:** vincular ao modelo/previsões/cadastro/coorte e versão dos pesos; preservar chave interna até migração coordenada. O recálculo local confirmou a fórmula atual nos 399 índices exportados. A API devolve valores armazenados sem repetir esse recálculo, e o vínculo ao modelo gerador continua sem comprovação.

### `prioridade`

- **Exibição recomendada:** “Faixa do índice relativo da rodada”. **Fonte/cálculo/unidade:** `pd.cut` do índice arredondado, intervalos `(-0,1;33]`, `(33;66]`, `(66;100,1]`, rótulos internos `baixa`, `media`, `alta`. São categorias ordinais, não percentis e não grupos de mesmo tamanho.
- **Tempo/território:** mesmas referências do índice. Índice constante=50 gera `media` por convenção, sem demonstrar pressão intermediária real.
- **Ausências:** não criar faixa quando o índice não puder ser publicado validamente.
- **Limites/não exibir:** cortes não foram validados como prioridade assistencial, urgência, indicação de contratação ou distribuição de recursos. Não transmitir rótulo clínico a partir dessa categoria.
- **Atualização/Oracle:** recalcular junto do índice da mesma rodada; domínio válido não comprova coerência com o valor armazenado. Mudanças de rótulo/semântica precisam de revisão coordenada do produtor, persistência, API e consumidores.

## Pendências concretas nos consumidores

`web/src/components/MunDetail.tsx` apresenta “falta atendimento aqui” para faixa alta; `MapPanel.tsx` usa “Índice de vazio”; `App.tsx` usa “Maiores vazios”. O Streamlit legado também denomina produção como demanda e meses observados como completos. Esses textos excedem os conceitos demonstrados e permanecem pendentes: **a documentação não altera o comportamento da interface**.

A API retorna HTTP 503 diante de inconsistências locais do painel/consumidores, mas não comprova correspondência entre índice, previsões e métricas. O contrato de entrega deve exigir essa reconciliação e a revisão dos textos antes de apresentar o produto como apoio a decisões assistenciais. Nenhum ajuste de campo ou interface foi realizado por esta auditoria.
