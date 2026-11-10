# Contrato de entregas — ReabMap PR

| Pessoa | Pasta / artefato | Entrega | Aceite |
|---|---|---|---|
| Georgia Mendes Rocha | `notebooks/01_crisp_dm_eda.ipynb` | CRISP-DM + EDA com fontes oficiais | Notebook com IBGE/DATASUS/CNES, qualidade e limitações |
| Edemir Sufiatti e Georgia | `src/modelo/` | Baseline + LSTM opcional, MAE/MAPE | `models/metricas.json` e `REABMAP_PREDICAO` no Oracle após `python -m src.pipeline` |
| Edemir Sufiatti | `src/ingestao/`, `src/db/`, `src/dashboard/`, `infra/` | Ingestão oficial → Oracle → dashboard | `streamlit run src/dashboard/app.py` lê 399 municípios do Oracle FIAP |

Envelope: dados **reais** agregados; `simulado=0` no Oracle. Sem CSV de negócio. Sem dado de paciente.
