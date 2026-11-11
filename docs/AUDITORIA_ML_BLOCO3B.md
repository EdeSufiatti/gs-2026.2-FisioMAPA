# FisioMAPA — Bloco 3B: auditoria e correção metodológica do Machine Learning

Data: 11/11/2026. Base de trabalho: ZIP da branch local `feature/auditoria-ml-fisiomapa`, originado do merge local `852656d`.

## Diagnóstico do treinamento anterior

1. `x[:-1]` / `x[-1:]` separava **janelas adjacentes**, mas as janelas de treino e teste possuíam **alvos comuns** (para horizonte de 3 meses).
2. O `StandardScaler` por município era ajustado com `valores` de toda a série, **incluindo os alvos de teste**.
3. As previsões da última janela de teste, que se referiam a competências históricas, eram gravadas com datas posteriores à última competência observada. Não eram previsões realmente prospectivas.
4. Treino isolado não passava pela validação rigorosa `preparar_painel`: lacunas, duplicidades e flags podiam contaminar as janelas.
5. A LSTM não era salva quando treinada, e a Ridge de contingência podia aparecer no campo historicamente denominado `lstm_ou_equivalente` sem identificação suficiente.
6. O MAPE omite observações cuja produção é zero; isso requer explicitação e não deve ser interpretado como uma métrica da totalidade da amostra.

## Implementação entregue

- `src/modelo/validacao_temporal.py`: cálculo **em memória**, sem banco, logs, ambiente ou arquivos. Exige painel válido via `preparar_painel()` e histórico de **pelo menos 9 competências contínuas** por município. Aceita catálogo de municípios e competências esperado explicitamente quando disponível.
- **Backtest temporal:** reserva os últimos três meses como **alvos de teste**. Todas as janelas de treino são construídas apenas com a série anterior ao corte; não há alvos compartilhados. A média móvel, Ridge e LSTM (se disponível) são avaliadas nos **mesmos três meses**.
- **Normalização:** os scalers municipais usados na avaliação só veem meses anteriores ao teste; o scaler de entrada da Ridge é ajustado apenas aos `X` de treino. A LSTM usa dados padronizados por município e realiza transformação inversa.
- **Projeção prospectiva:** após a avaliação, **outros modelos** são reajustados com o histórico **já observado por completo** e geram previsões para os três meses **após a última competência**. As previsões retrospectivas não são persistidas como se fossem futuras.
- **Transparência:** sem TensorFlow ou quando desabilitada, o modelo principal é identificado como `ridge`. A chave antiga `lstm_ou_equivalente` é mantida apenas para compatibilidade da interface, mas `modelo_principal`, `lstm` e `estado_lstm` indicam qual modelo foi realmente usado. `lstm_vence_media_movel_mae` é `null` se não houve LSTM.
- MAPE, quando não há qualquer alvo diferente de zero, é `null`, evitando JSON com `NaN`. Os números de observações totais e válidas para o MAPE são registrados.
- `src/modelo/treino.py`: adaptador do pipeline. `executar(painel, persistir=False, usar_lstm=False, codigos_esperados=...)` permite avaliação local em dados sintéticos **sem escrita**. `persistir=True` mantém a operação do pipeline histórico, com **acesso e escrita real no Oracle e artefatos**, e **não foi executado nesta auditoria**. O modelo LSTM treinado é salvo como `modelo_lstm.keras` somente quando TensorFlow está disponível; o artefato Ridge permanece no `.joblib`.

### Exemplo de separação, sem alegar período real do banco

Em série sintética de **2024-01 a 2026-12** (36 competências):

| Etapa | Competências | Uso |
|---|---|---|
| Histórico do backtest | 2024-01 a 2026-09 | Treina modelos e ajusta scalers retrospectivos |
| Avaliação independente | 2026-10 a 2026-12 | Três alvos usados **somente** na avaliação |
| Reajuste final | 2024-01 a 2026-12 | Ajusta novos modelos com observações conhecidas |
| Previsão futura | 2027-01 a 2027-03 | Saída prospectiva não observada no painel |

A readequação de modelos depois da avaliação é esperada. Não significa que os três meses de avaliação tenham sido usados como alvos nas amostras retrospectivas de treino.

## Testes executados neste ambiente

Comando local, usando somente dados sintéticos e simulações:

```powershell
python -m unittest discover -s tests -p 'test_ml_temporal.py'
```

Foram aprovados 19 testes específicos do Bloco 3B, incluindo 399 municípios × 36 competências **sintéticos**. As regressões existentes somaram mais 336 testes `unittest` aprovados neste ambiente (355 ao todo), além de 1 teste local `pytest` do contrato de schema. A coleta externa do IBGE e a dependência Oracle não foram exercitadas aqui.

Cobertura: datas futuras, ausência de sobreposição de alvos, independência das previsões retrospectivas perante alteração do holdout, escopo de `StandardScaler.fit`, período mínimo de 9 meses, zeros no MAPE, continuidade, duplicidade, valores inválidos e simulados, cobertura territorial, modo sem escrita e persistência com **Oracle simulado**/arquivos temporários.

**Não houve acesso ao Oracle, ingestão, treinamento com dados oficiais, instalação de dependências, alteração de artefatos de produção ou atualização de índices.** TensorFlow não está disponível neste ambiente e a LSTM **não foi treinada ou validada empiricamente** aqui.

## Ressalvas e pendências antes de publicar resultados

1. **VAL-01:** comprovar identidade, procedência, completude e revisões das competências e municípios oficiais (a flag `simulado=0` não comprova origem). Verificar a disponibilidade real de 399 municípios por 36 competências.
2. Reexecutar avaliação com dados reais já auditados e verificar MAE/MAPE por município, horizonte, variação temporal, possíveis outliers e baseline. Resultados antigos em `models/metricas.json` e README **não são métricas do código corrigido**.
3. Quando permitido, validar TensorFlow/LSTM e persistência real, inclusive o arquivo `.keras`, sob ambiente compatível. O treinamento de referência não foi executado neste ZIP.
4. O pipeline atual escreve previsão e artefatos em sistemas diferentes (Oracle e disco) sem transação conjunta; falha parcial e artefatos obsoletos exigem procedimento operacional de publicação/versão.
5. Sem catálogo municipal oficial explícito, mínimo 399 prova apenas contagem, não identidade do universo. Também não prova a revisão dos dados nem a completude oficial de competências.
6. O índice municipal (Bloco 3C) ainda precisa de auditoria e de vínculo com a versão de previsões/dados aprovada. A API também pode ler artefatos antigos enquanto não houver nova execução autorizada.
7. `python -m src.modelo.treino` e `python -m src.pipeline` **NÃO** são comandos de teste: podem ler/escrever Oracle. Usar apenas testes sintéticos com `persistir=False` até autorização específica.
