# Contrato de entregas — ReabMap PR

| Componente | Pasta / artefato | Entrega | Aceite |
|---|---|---|---|
| Análise exploratória | `notebooks/01_crisp_dm_eda.ipynb` | CRISP-DM + EDA com fontes oficiais | Notebook com IBGE/DATASUS/CNES, qualidade e limitações |
| Modelagem preditiva | `src/modelo/` | Baseline + LSTM opcional, MAE/MAPE | `models/metricas.json` e `REABMAP_PREDICAO` no Oracle após `python -m src.pipeline` |
| Dados e aplicação | `src/ingestao/`, `src/db/`, `src/api/`, `web/`, `infra/` | Ingestão oficial → Oracle → FisioMAPA | API/SPA lê o Oracle FIAP (37 no `RECORTE=sudoeste`, 399 no `RECORTE=parana`) |

Envelope: dados **reais** agregados; `simulado=0` no Oracle. Sem CSV de negócio. Sem dado de paciente. Duas fases: sudoeste (IBGE 4107) → Paraná inteiro.

`simulado=0` não comprova origem oficial. VAL-01 exige procedência e qualidade
empírica demonstradas antes da EDA, treinamento e avaliação. Testes sintéticos
validam exclusivamente o software. `pct_idosos` é proporção de 0 a 1 na ingestão,
persistência, preparação, API e índice; somente a interface exibe porcentagem.
API/React são a interface oficial; Streamlit permanece arquivado para regressões.
