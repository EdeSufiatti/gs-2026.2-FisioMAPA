# FisioMAPA — Bloco 3C: auditoria do índice municipal

Data: 11/11/2026. Base: cópia fornecida do projeto após o Bloco 3B, branch local de destino `feature/auditoria-indice-fisiomapa`.

## Diagnóstico do código anterior

1. `populacao.clip(lower=1)` substituía população inválida por 1 e fabricava uma taxa utilizável para o índice.
2. `fisios_por_10k.fillna(0)` e `pct_idosos.fillna(0)` convertiam **dados ausentes** em indicadores válidos, aumentando ou alterando artificialmente o risco relativo.
3. Soma de previsões sem verificar **três meses posteriores** à última competência SIA, duplicatas, lacunas ou cobertura de municípios; previsões históricas/obsoletas podiam virar `demanda_3m`.
4. `merge(..., how="left")` sem referência auditada aceitava cadastro incompleto. O cálculo não exigia `preparar_painel` nem validava flags de simulação.
5. O rótulo "vazio assistencial" sugeria mensuração de **necessidade não atendida**, mas a entrada de demanda é a **produção SIA aprovada prevista**, que não equivale à necessidade clínica total. A presença de pessoal CNES tampouco comprova acesso efetivo.
6. O índice é min–max **relativo à rodada**, não comparável longitudinalmente como indicador absoluto. As faixas 33/66 são limites convencionais, não validados clinicamente.

## Correção realizada

- `src/indice.py`: separação entre `calcular_indice` **puro** (sem Oracle/arquivos/logs) e `executar` **operacional**, que só grava em Oracle após cálculo integral. Teste seguro exige 3 DataFrames injetados e `persistir=False`; injeção com gravação é bloqueada.
- Painel histórico passa por `preparar_painel`; cadastro deve coincidir 1:1 com os municípios e atributos validados. Os zeros **efetivamente registrados ou previstos** permanecem zeros.
- Previsões: exatamente três meses consecutivos imediatamente após a última competência SIA por município, sem duplicatas, inválidos, flags simuladas ou ausências. A soma mantém previsões não negativas e admite valores fracionários (previsão de produção estimada, não contagem observada).
- `demanda_por_10k` sem correção artificial de denominador; z-score populacional, pesos e min–max preservados por compatibilidade. Em empate geral, índice=50.
- Mantido o schema `codigo_ibge, municipio, demanda_3m, demanda_por_10k, fisios_por_10k, pct_idosos, indice_vazio, prioridade, simulado` para o Oracle e a API. `pct_idosos` continua de 0–1.
- Metadados locais em `saida.attrs['auditoria_indice']` indicam período, cobertura, pesos e que a origem oficial **não foi verificada**.
- README corrigido para classificar o indicador como **pressão potencial relativa**, não diagnóstico clínico de vazio assistencial.

## Testes locais

```powershell
python -m unittest discover -s tests -p 'test_indice_auditoria.py'
```

32 testes novos aprovados: reprodutibilidade, faixa 0–100, constantes, limites das prioridades, zero legítimo, três meses futuros, soma e taxa, ausência/duplicata, mês histórico ou irregular, valor negativo/nulo/infinito, flag simulada, cadastro divergente, população inválida, lacuna SIA, referência municipal, UF Paraná, cenário de **399 municípios × 36 competências sintéticas** e modo sem Oracle.

Regressão consolidada: **387 testes unittest** e **2 testes pytest locais** aprovados neste ambiente (389 distintos); não foram executados os testes pytest que consultam a rede/IBGE. Não houve testes de dados oficiais.

## Pendências antes de publicação ou atualização do Oracle

1. **VAL-01**: comprovar a identidade dos 399 municípios e a procedência/completude/revisões de 36 competências oficiais. Nem `simulado=0`, nem 399 linhas, nem 36 meses provam origem.
2. **Bloco 3B em produção**: treinamento retrospectivo e previsões reais com métricas aprovadas; sem TensorFlow neste ambiente, LSTM não foi validada empiricamente. `models/metricas.json` pode ser histórico.
3. **Coerência entre versões**: o Oracle grava índice, previsões e métricas em etapas separadas, sem versão conjunta nem atualização atômica. O painel pode ler um índice antigo ao lado de previsões novas. O Bloco 3C **não garante** que os índices já gravados no Oracle sejam atuais; a API ainda não valida o recálculo completo do índice frente às previsões.
4. **Semântica e transparência**: avaliar com gestores e especialistas se pesos (1, -1, 0,5), normalização e limites 33/66 são úteis e adequados; corrigir rótulos no React e em relatórios que afirmem mensuração de necessidade não atendida.
5. Validar quantitativamente possíveis efeitos de município pequeno, outliers, diferenças territoriais e instabilidade do min–max antes de usar o ranking para políticas públicas.
6. Realizar testes integrais FastAPI/React e persistência com dados autorizados, em ambiente controlado. Não executar `src.indice` ou `src.pipeline` durante auditoria local sem autorização, pois realizam escritas no Oracle.

**Escopo:** correção técnica e testes locais sem acesso ao Oracle, ingestão, treinamento real, instalações, merge, push ou implantação.
