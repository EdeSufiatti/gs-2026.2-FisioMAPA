# Evoluções futuras da frente de dados — FisioMAPA

Referência: 14/11/2026. Este registro complementa a [auditoria consolidada](AUDITORIA_CONSOLIDADA_DADOS.md), sem substituir o histórico técnico. Benefícios abaixo são hipóteses a medir; as propostas não foram implementadas por esta rodada. As prioridades são de trabalho técnico, sem classificar necessidade assistencial dos municípios.

## Estado atual e pendências da entrega

**Implementado e conferido:** camada CSV com ausência distinta de zero, fonte identificada por hash, manifesto e testes; EDA descritiva temporal/territorial com coortes explícitas, mesorregiões e 397 encaminhamentos documentais; experimento LSTM comparado a média móvel/Ridge, com resultados preservados. O código de ingestão possui guardas de quantidade, calendário, arquivos ambíguos, revisões e painel; sua existência não comprova saneamento do Oracle histórico.

**Documentação entregue nesta auditoria:** guia para gestores, contrato de interpretação, este registro e relatório consolidado. **Pendentes para integração:** disponibilização dos artefatos ainda locais/ignorados, declaração das dependências dos notebooks, revisão coordenada dos rótulos assistenciais e vínculo verificável entre dados, modelos, métricas e resultados servidos.

**Atualização do lote 2 (14/11/2026):** leitura Oracle autorizada e executada (20 SELECTs), correspondência IBGE6/7 validada no catálogo oficial, QD-01 implementada e EDA integral reproduzida (15 células/8 gráficos). As conversões CNES ausente→zero foram corrigidas localmente e testadas sem gravação; o acervo antigo permanece preservado. A conciliação aritmética de previsões/índice foi comprovada no snapshot exportado, sem vínculo de modelo identificado. Consulte a seção K do relatório consolidado para o checklist vigente; as 16 propostas abaixo continuam futuras.

**Dependências externas ou metodológicas abertas:** conciliação semântica e causal dos pares Oracle–CSV, processamento/realização e instrumentos de residência; referências populacionais/CNES compatíveis; enunciado oficial FIAP não localizado; avaliação com gestores e dados independentes de necessidade. A revisão de zeros históricos, a representação persistida de ausências e o tratamento controlado de revisões exigem planejamento próprio, sem substituir bases automaticamente. Autorização de leitura deixou de ser impedimento; não autoriza saneamento ou novos treinos.

## Propostas

### 1. População e envelhecimento compatíveis

**Estado/prioridade:** futura, dependente de fontes externas; alta para liberar taxas. **Problema/benefício esperado:** snapshots de anos distintos limitam comparações; referências coerentes podem tornar denominadores interpretáveis. **Dados/dependências:** população municipal por ano, estrutura etária, metadados IBGE e correspondência territorial. **Validação:** cobertura, unicidade, ano e fórmula reproduzíveis; confrontar resultados com referência oficial. **Limites/riscos:** interpolação etária ou estimativa não é observação; não multiplicar proporção de 2022 por população de outro ano como contagem observada.

### 2. CNES, SUS e estabelecimentos

**Estado/prioridade:** futura, dependente de fonte externa e método; alta. **Problema/benefício esperado:** IDs distintos CBO 2236 não medem oferta efetiva; caracterizar vínculos e estabelecimentos pode qualificar a descrição. **Dados/dependências:** competência CNES, IDs, CBO, estabelecimento, vínculo SUS, jornada e regras de deduplicação. **Validação:** reconciliar contagens de pessoas, vínculos e estabelecimentos separadamente; testar casos sem ID e cobertura. **Limites/riscos:** cadastro não comprova disponibilidade real; não converter ausência em zero; preservar proteção dos identificadores.

### 3. Filas, espera, capacidade e necessidade

**Estado/prioridade:** investigação futura, fonte externa; alta para qualquer alegação assistencial. **Problema/benefício esperado:** produção não revela pessoas sem atendimento; dados próprios podem permitir investigar esse fenômeno. **Dados/dependências:** filas deduplicadas, entradas/saídas, tempos de espera, critérios clínicos, capacidade e governança. **Validação:** auditar cobertura, duplicidades e definição de caso com gestores; confrontar medidas independentes. **Limites/riscos:** fila registrada pode omitir necessidades não manifestadas; questões de acesso, autorização e proteção de dados precisam de tratamento específico.

### 4. Fluxos residência–atendimento

**Estado/prioridade:** estudo futuro, fonte externa; média. **Problema/benefício esperado:** residência do paciente e localização da oferta diferem; fluxos podem explicar parte da distribuição administrativa. **Dados/dependências:** pares de município de residência e estabelecimento/atendimento, competência e referência de aprovação/processamento compatíveis. **Validação:** reconciliar margens municipais e totais da mesma fonte sem dupla contagem. **Limites/riscos:** fluxo registrado não revela motivo, qualidade ou barreira; agregação e sigilo devem ser preservados.

### 5. Regiões e macrorregiões de saúde

**Estado/prioridade:** futura, dependente de catálogo oficial; média. **Problema/benefício esperado:** mesorregiões históricas não refletem a organização assistencial; um recorte próprio pode apoiar interlocução regional. **Dados/dependências:** mapeamento oficial versionado município–região/macrorregião de saúde e vigência. **Validação:** correspondência única, cobertura, preservação dos totais e períodos comparáveis. **Limites/riscos:** não renomear mesorregiões nem presumir que composição regional seja constante no tempo.

### 6. Indicadores padronizados por população

**Estado/prioridade:** futura, condicionada aos itens 1 e 4; alta após harmonização. **Problema/benefício esperado:** volume absoluto depende do porte; taxas coerentes podem melhorar comparações descritivas. **Dados/dependências:** numeradores por residência, população compatível, anos, coortes e eventualmente idade. **Validação:** fórmulas, denominadores e intervalos reproduzíveis; análise de estabilidade em municípios pequenos. **Limites/riscos:** taxa de procedimentos não é cobertura de pessoas ou necessidade; padronização etária exige dados adicionais e método explícito.

### 7. Moran e LISA

**Estado/prioridade:** investigação metodológica futura; baixa antes de resolver fontes. **Problema/benefício esperado:** padrões espaciais aparentes podem resultar de acaso/composição; inferência espacial pode examinar associação. **Dados/dependências:** malhas e matrizes de vizinhança versionadas, indicadores comparáveis e tratamento de ausências. **Validação:** sensibilidade à vizinhança, permutações, múltiplas comparações e estabilidade temporal. **Limites/riscos:** autocorrelação não estabelece causa nem vazio assistencial; áreas pequenas, faltantes e escolha da matriz afetam resultados.

### 8. Novos modelos com referências simples

**Estado/prioridade:** evolução futura; média, após rastreabilidade. **Problema/benefício esperado:** um trimestre não demonstra estabilidade; novos modelos e baselines podem esclarecer desempenho relativo. **Dados/dependências:** séries versionadas, origens de previsão múltiplas, média móvel/ingênuo/sazonal quando aplicável, orçamento e protocolo congelado. **Validação:** backtesting temporal, mesmas observações por método, scaler apenas no ajuste, métricas por horizonte e território. **Limites/riscos:** seleção de hiperparâmetros no teste e múltiplas tentativas causam otimismo; complexidade não garante ganho. Nenhum novo treinamento integra esta entrega.

### 9. Faixas de incerteza preditiva

**Estado/prioridade:** investigação futura; média. **Problema/benefício esperado:** previsão pontual esconde dispersão; faixas empiricamente verificadas podem comunicar erro. **Dados/dependências:** resíduos fora da amostra em várias origens e método de intervalos apropriado. **Validação:** cobertura e largura por horizonte, escala e município, sem calibrar no teste final. **Limites/riscos:** MAE/RMSE não são intervalos; amostra pequena e mudanças de processo limitam cobertura futura.

### 10. Critérios para suprimir previsões frágeis

**Estado/prioridade:** investigação e implementação futura; alta antes de uso operacional. **Problema/benefício esperado:** publicações sem confiabilidade demonstrada podem induzir erro; regras verificadas podem limitar exposição inadequada. **Dados/dependências:** qualidade de entrada, erros retrospectivos, intervalos validados, critérios definidos antes da avaliação. **Validação:** reportar desempenho e cobertura também das previsões suprimidas; avaliar estabilidade e aprovação de uso. **Limites/riscos:** limiar arbitrário ou exclusão seletiva pode ocultar municípios com registros frágeis; ausência de previsão deve vir acompanhada de motivo.

### 11. Monitoramento de revisões DATASUS

**Estado/prioridade:** evolução futura; guardas locais já implementadas, monitoramento durável ainda não; alta. **Problema/benefício esperado:** revisões detectadas em memória não compõem histórico auditável; manifestos podem permitir rastreamento. **Dados/dependências:** arquivo/versão/hash, competências, escolhas PAPR, campos, plano anterior/proposto e política aprovada. **Validação:** detectar alteração sob o mesmo nome, repetir processamento e testar falha transacional em ambiente isolado. **Limites/riscos:** o produtor atual só insere novos e bloqueia revisões; não substitui controle de versão nem saneia zeros históricos. Conciliar PA_CMP/PA_MVM antes de automatizar.

### 12. Degradação preditiva

**Estado/prioridade:** futura, dependente de observações posteriores; média. **Problema/benefício esperado:** o erro pode mudar com o tempo; acompanhamento pode identificar degradação. **Dados/dependências:** previsões congeladas por origem, alvos posteriormente publicados/revisados e baseline na mesma janela. **Validação:** avaliar erro e cobertura após a chegada dos alvos, com registro de revisões e política de alerta testada. **Limites/riscos:** mudança no registro pode parecer degradação; monitorar não autoriza retreinamento automático ou troca de modelo.

### 13. Validação com gestores

**Estado/prioridade:** investigação externa futura; alta para utilidade gerencial. **Problema/benefício esperado:** clareza documental não prova utilidade em trabalho real; entrevistas e tarefas podem avaliar compreensão. **Dados/dependências:** participantes autorizados, protocolo, exemplos reais e critérios de entendimento. **Validação:** verificar identificação de município/período, distinção ausência/zero e produção/necessidade, e justificativa dos encaminhamentos. **Limites/riscos:** amostra de conveniência, respostas induzidas e concordância não demonstram eficácia assistencial.

### 14. Tempo economizado

**Estado/prioridade:** mensuração futura, depende do item 13; média. **Problema/benefício esperado:** não há evidência de economia de trabalho; uma comparação pode quantificar eventual efeito. **Dados/dependências:** tarefas equivalentes com/sem ferramenta, tempos, acertos e experiência dos participantes. **Validação:** protocolo prévio, ordem controlada e análise conjunta de tempo e qualidade. **Limites/riscos:** aprendizagem e dificuldade desigual confundem o resultado; não anunciar economia antes de medi-la.

### 15. Inconsistências e encaminhamentos úteis

**Estado/prioridade:** mensuração futura, depende de equipes locais; média. **Problema/benefício esperado:** quantidade de alertas não demonstra qualidade; validação de casos pode estimar utilidade. **Dados/dependências:** registro de evidência, conferência independente, resposta, duplicidade, falsos alertas e desfecho documental. **Validação:** definições prévias de inconsistência confirmada e encaminhamento útil; dupla revisão e denominadores explícitos. **Limites/riscos:** contagens não medem benefício clínico; não premiar geração excessiva de alertas ou somar o mesmo caso repetido.

### 16. Índice assistencial com evidência independente

**Estado/prioridade:** investigação futura; prioridade condicionada à obtenção dos itens 1–4 e validação externa. **Problema/benefício esperado:** o índice atual combina variáveis relativas sem validar necessidade; um estudo próprio pode examinar se existe medida defensável de priorização. **Dados/dependências:** filas/espera/necessidade/capacidade independentes da produção prevista, governança e critérios pactuados. **Validação:** validade de construto e externa, sensibilidade dos pesos/cortes, estabilidade territorial, equidade e revisão por gestores/especialistas. **Limites/riscos:** circularidade, viés territorial e confusão com urgência clínica. Não chamar o índice existente de medida validada nem assumir benefício de sua implantação.
