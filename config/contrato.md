# Contrato de entregas — ReabMap SP

Cada pessoa entrega o que está abaixo. Os módulos em `src/` não se importam entre si, exceto o `src/pipeline.py` e o dashboard, que só orquestram.

| Pessoa | Pasta / artefato | Entrega | Aceite |
|---|---|---|---|
| Georgia Mendes Rocha | `notebooks/01_crisp_dm_eda.ipynb`, EDA em `data/processed/` | CRISP-DM (negócio e dados) + EDA com tabela, gráfico e mapa | Um notebook executado, com fontes, qualidade, limitações e a coluna `simulado` visível |
| Edemir Sufiatti e Georgia | `src/modelo/` | Baseline + LSTM (se o TensorFlow estiver instalado), MAE e MAPE | `models/metricas.json` e `data/processed/predicoes.csv` gerados por `python -m src.pipeline` |
| Edemir Sufiatti | `src/ingestao/`, `src/tratamento/`, `src/dashboard/`, `infra/` | Pipeline local, dashboard e guia AWS | `streamlit run src/dashboard/app.py` abre o mapa com o índice de vazio; `AWS_COLOCAR.md` descreve o equivalente na nuvem |

Envelope mínimo de qualquer saída persistida: `simulado` (bool) e `fonte` ou equivalente. Nada de dado de paciente.
