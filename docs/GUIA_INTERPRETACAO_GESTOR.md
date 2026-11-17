# Guia de interpretação para o gestor — FisioMAPA

Referência: auditoria local de 14/11/2026. Este guia acompanha a [EDA](../notebooks/01_crisp_dm_eda.ipynb); o relatório consolidado (registro histórico disponível no Git) registra as verificações e pendências técnicas.

**Complemento do lote 3:** a EDA/QD-01 e todos os resultados acadêmicos foram preservados. Houve correção local de baseline zero e reforço da validação censitária, sem alterar dados Oracle. A investigação numérica não demonstrou a causa das diferenças nem o modelo gerador de cada previsão operacional; não autoriza certificação assistencial.

## Finalidade e público

O FisioMAPA organiza registros municipais de produção ambulatorial de fisioterapia para ajudar gestores municipais e regionais, equipes de planejamento e responsáveis pela informação a localizar mudanças e lacunas que merecem conferência. O benefício esperado é facilitar a investigação documental; economia de tempo e melhoria de decisões ainda precisam ser medidas com usuários.

A análise permite perguntar onde, quando e quanto a produção registrada mudou. Ela não calcula a quantidade de pessoas que precisam de fisioterapia ou a quantidade de serviços que deveria existir.

## Fonte, território e períodos

A EDA usa o CSV `FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv`, cuja identidade foi conferida por SHA-256. A extração antecedente declarada é `sia_cnv_qbpr172611177_12_157_238.csv`: SIA/SUS, subgrupo SIGTAP 0302, quantidade aprovada, município de residência e **mês de processamento**. A declaração de origem foi fornecida pela responsável; o arquivo antecedente não foi reaberto nesta rodada.

São 397 municípios do Paraná e 36 meses, de setembro/2023 a agosto/2026. Flórida e Rio Bom não constam desse CSV; não foram criadas linhas para eles. A análise principal termina em julho/2026, totalizando 35 meses. Agosto permanece preservado e é examinado separadamente: a mudança dos valores e da disponibilidade exige investigação, sem comprovar que a competência esteja oficialmente incompleta.

As regiões apresentadas são as dez **mesorregiões históricas do IBGE**. Elas não equivalem às regiões de saúde nem às regiões geográficas imediatas e intermediárias. A análise regional depende dos municípios efetivamente comparáveis em cada grupo.

## O que é produção aprovada

O valor representa quantidade de procedimentos aprovada no registro administrativo. Uma pessoa pode contribuir com vários procedimentos. Produção aprovada não é número de pacientes, consultas solicitadas, pessoas na fila, capacidade instalada ou necessidade clínica.

Mês de processamento e mês de atendimento têm significados diferentes. Um registro processado em determinado mês não demonstra que todos os procedimentos tenham ocorrido naquele mês. Não se deve substituir essa série por uma extração de mês de atendimento e manter a mesma interpretação.

## Ausências e comparações

O CSV contém 3.634 campos de quantidade sem valor, em 14.292 registros. Não há quantidade zero observada. Campo ausente deve ser lido como **informação indisponível nessa extração**, sem afirmar ausência de atendimento, serviço ou necessidade. Uma eventual quantidade zero explícita seria uma situação diferente.

Uma soma dos meses disponíveis pode omitir períodos diferentes em cada município. Por isso, o volume histórico de séries incompletas não deve ordenar municípios por necessidade ou por desempenho.

Há três recortes principais:

| Recorte | Município e período que podem ser comparados | Limite |
| --- | --- | --- |
| História completa | 130 municípios com os 35 meses disponíveis | Não representa todo o Paraná. |
| Contraste anual | 172 municípios com os 12 valores: fevereiro–julho/2025 e fevereiro–julho/2026 | São duas janelas de seis meses do mesmo calendário. |
| Mudança entre meses vizinhos | Somente municípios com valor nos dois meses adjacentes | A composição pode mudar de um par para outro. |

Nos 172 comparáveis, as somas passaram de 1.204.439 para 1.170.586 procedimentos, diferença de −2,81%. Esse resultado descreve a coorte, sem demonstrar mudança equivalente no acesso ou na necessidade da população.

## Como usar a tabela municipal

### Suficiência por pergunta (QD-01, lote 2 de 14/11/2026)

A EDA acrescenta três classes: **Apto para análise descritiva** quando os requisitos daquela pergunta foram atendidos; **Interpretar com cautela** quando só o uso limitado explicitado é possível; **Não conclusivo** quando falta componente essencial. Elas não são notas gerais do DATASUS, probabilidades ou níveis estatísticos de confiança. Integridade documental, suficiência analítica e validade assistencial são verificações distintas.

| Uso avaliado | Aptos | Com cautela | Não conclusivos |
| --- | ---: | ---: | ---: |
| Contraste fev–jul/2025 versus fev–jul/2026 (12 valores) | 172 | 0 | 225 |
| Descrição da história de 35 meses | 130 | 267 | 0 |
| Par junho/julho de 2026 | 273 | 0 | 124 |
| Elegibilidade do teste preditivo principal | 197 | 18 | 182 |
| Contribuição municipal à comparação regional anual | 0 | 172 | 225 |
| Taxas/indicadores dependentes de população ou CNES compatíveis | 0 | 0 | 397 |

Cada linha soma 397 municípios; os demais 33 pares adjacentes têm tabelas próprias no notebook. Nos 267 históricos parciais, a cautela permite somente descrever os trechos disponíveis, sem concluir a trajetória integral. No teste preditivo, a classificação confere o protocolo existente, sem validar precisão: os 18 permanecem em complemento separado. As dez coortes regionais são descritivamente aptas sobre seus próprios integrantes; nenhum total do universo regional tem todos os municípios/valores necessários.

Por exemplo, Abatiá está apto ao contraste anual e exige cautela para o histórico de 35 meses. Curitiba tem história completa, mas isso não garante previsão precisa. Floraí não permite contraste anual completo; suas ausências não significam inexistência de atendimento. Consulte `eda_suficiencia` para critério, evidência, limitação e ação de cada pergunta, e `eda_sintese_gerencial_qd01` junto dos encaminhamentos anteriores.

Localize o município pelo nome e código IBGE de seis dígitos. Confira o período, os meses disponíveis, a maior lacuna e a limitação antes de interpretar a diferença. Leia a coluna `encaminhamento_administrativo` como uma proposta de conferência dos registros.

| Encaminhamento principal | Municípios | Como interpretar |
| --- | ---: | --- |
| Verificar lacunas da comparação | 225 | Falta pelo menos um dos 12 valores; o texto identifica as competências. |
| Revisar alterações sem seis sinais iguais | 110 | O texto discrimina aumentos, reduções e igualdades, seus valores, sequências e alternâncias. |
| Conferir redução em seis pares | 25 | Cada mês de 2026 tem valor inferior ao mesmo mês de 2025. |
| Conferir elevação em seis pares | 19 | Cada mês de 2026 tem valor superior ao mesmo mês de 2025. |
| Conferir concentração temporal | 17 | Nas combinações restantes, pelo menos metade do movimento absoluto está em um par mensal. |
| Registrar igualdade observada | 1 | Os seis pares têm valores iguais. |

As categorias são exclusivas e somam 397. Um encaminhamento pode detalhar concentração também quando há seis aumentos ou seis reduções, preservando sua categoria principal. O limiar de 50% é um descritor da distribuição das diferenças, sem validação como regra de decisão assistencial.

Uma sequência de diferenças anuais positivas ou negativas descreve os pares ordenados de fevereiro a julho. Ela não mede variação mês a mês, não constitui teste estatístico e não permite garantir persistência futura. Igualdades interrompem a sequência e não contam como alternância direta entre aumento e redução.

## Exemplos para investigar

As comparações anuais abaixo se referem a fevereiro–julho/2025 versus fevereiro–julho/2026.

| Município/região → evidência observada | Motivo para investigar | Verificação sugerida | Limite da conclusão |
| --- | --- | --- | --- |
| Curitiba, 410690 → +128.997 procedimentos, +53,30%; elevação nos seis pares | A magnitude influencia o resultado regional | Conferir os seis pares na extração de processamento, os registros locais e eventuais mudanças documentadas de processamento e fluxos | Não demonstra aumento equivalente de acesso ou de demanda. |
| Almirante Tamandaré, 410040 → −28.037, −79,24%; redução nos seis pares | A redução não se restringe a um único contraste mensal | Conferir especialmente março–julho/2026, a série de aprovação/processamento e os documentos administrativos disponíveis | Não prova interrupção de serviço ou causa da redução. |
| Floraí, 410780 → 34 dos 35 meses ausentes; somente junho/2026 tem valor, igual a 1 | A informação é insuficiente para caracterizar uma trajetória | Verificar as 11 competências ausentes do contraste e a abrangência da extração; preservar o estado ausente | Não se conclui que não houve fisioterapia. |
| Metropolitana de Curitiba → 30 comparáveis; crescimento líquido de 61.220, enquanto Curitiba aumentou 128.997 | O crescimento agregado oculta a contribuição dos demais municípios | Conferir Curitiba e a soma dos outros 29, cuja diferença conjunta é −67.777; analisar os municípios separadamente | Não significa que todos os outros 29 tenham caído. |
| Norte Pioneiro Paranaense → dez comparáveis de 46 municípios presentes no CSV; 52.538 → 24.924, −52,56% | A queda é grande, mas a comparação cobre somente 21,74% dos municípios da região | Conferir os dez pares de séries e as ausências dos demais; mostrar a cobertura junto ao resultado | Não extrapolar a diferença aos 46 municípios. |
| Abatiá, 410010 → fevereiro 3 → 1; março–julho aumentam, somando diferença de +16 | A soma positiva reúne comportamentos diferentes | Conferir o par de fevereiro e os cinco aumentos; o texto municipal identifica os valores e seis lacunas em outros meses históricos | Os 12 valores do contraste estão disponíveis, mas o histórico inteiro é incompleto. |

## Como encaminhar uma investigação

Registre município/código, fonte, competências, valores, ausência ou diferença observada e a pergunta a esclarecer. Encaminhe à equipe responsável pela informação ou planejamento local para confronto com documentos de processamento, aprovação, fluxos e oferta efetivamente disponíveis. Registre a resposta, sua evidência e a eventual necessidade de nova análise; não preencha valores nem atribua causas sem comprovação.

## Previsões e erros

O experimento LSTM procura prever **produção registrada**, usando três meses para estimar os três seguintes. No teste de maio–julho/2026, em 197 municípios e 591 valores, o erro absoluto médio foi de 212,60 procedimentos na média móvel, 249,14 na LSTM e 328,64 na Ridge. **A LSTM não superou a média móvel nesse teste.** Nos 18 municípios complementares, a média móvel também teve o menor MAE; essa avaliação tem outro volume e não equivale a um novo teste temporal.

MAE é a média da magnitude dos erros, na unidade de procedimentos por valor municipal mensal avaliado. RMSE penaliza mais os erros grandes. Nenhum dos dois é um limite garantido para o erro de um município ou uma faixa de incerteza. O resultado de um único trimestre não garante desempenho futuro.

O artefato de métricas consumido pela aplicação refere-se a 399 municípios e tem outros números. Sua correspondência com as previsões atualmente servidas não está demonstrada. O índice chamado internamente `indice_vazio` e a faixa `prioridade` não foram validados como medidas de vazio ou prioridade assistencial. Os rótulos atuais da interface que afirmam falta de atendimento excedem a evidência disponível e permanecem uma pendência de integração.

## Perguntas ainda sem resposta

### Encaminhamento objetivo à equipe da dashboard

| Texto atual | Orientação para a revisão futura |
| --- | --- |
| “falta atendimento aqui” | Remover a afirmação de carência; explicar apenas a faixa relativa experimental e seus limites. |
| “Índice de vazio” | “Índice relativo experimental”, com fórmula/universo e ressalva de ausência de validação assistencial. |
| “Maiores vazios” | “Maiores valores do índice experimental”, sem recomendar contratação ou prioridade clínica. |

Exibir fonte/versão, período, horizonte, unidade, coorte e disponibilidade junto ao valor. Preservar zero de baseline e distinguir NULL/ausência; o principal e o baseline são previsões diferentes. Separar testes histórico principal/complementar e não atribuir suas métricas às previsões Oracle. Uma resposta com dados servidos não comprova vínculo de modelo ou validade assistencial. Esta orientação é documental: nenhuma interface foi alterada.

Nos diagnósticos locais do lote 3, União da Vitória concentra 24,82% e Sudeste Paranaense 40,24% da diferença CSV−Oracle. Esses números orientam a conferência dos registros, sem explicar a causa. Mesmo uma diferença agregada de 0,2546% da soma CSV disponível pode coexistir com divergências locais grandes. A hipótese de universos territoriais distintos — arquivos PAPR versus eventual produção de residentes PR fora da UF — exige parâmetros e arquivos de origem; não se deduz fluxo de pacientes da proximidade geográfica.

Nas consultas somente leitura do **lote 2**, Q00–Q16 e C01–C03, foram encontrados 14.364 registros SIA de 399 municípios paranaenses. Elas não foram repetidas no lote 3. O cadastro global tem 5.571 municípios, dos quais 399 no Paraná; não confundir esse cadastro com o CSV de 397. A conciliação identificou 9.112 pares numericamente iguais, 1.342 positivos diferentes, 204 positivos no CSV/zero no Oracle, 3.634 ausências/zero e 72 exclusivos Oracle. As causas individuais continuam sem comprovação; o banco não foi corrigido. O catálogo municipal foi conferido com a [API oficial do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios).

O cadastro declara população de 2026 e proporção de idosos do Censo 2022; não identifica competência CNES por atributo. Isso não basta para harmonizar os denominadores. A distinção entre processamento e realização e as limitações territoriais estão detalhadas no relatório; os resultados do CSV permanecem descritivos da extração declarada.

Os dados atuais não determinam quantas pessoas aguardam atendimento, quanto esperam, quais necessidades estão sem assistência, quantas vagas SUS estão disponíveis, qual a capacidade em horas profissionais, onde contratar ou qual município deve receber prioridade clínica. Essas perguntas exigem dados de filas, necessidades, vínculos SUS, estabelecimentos, carga horária, população compatível e fluxos entre residência e serviço, com metodologia e validação próprias.
