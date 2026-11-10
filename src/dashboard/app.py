"""Dashboard local do ReabMap SP. Publicação futura: o mesmo app no domínio, ou o HTML exportado no S3."""
from __future__ import annotations

import json
from pathlib import Path

import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from src.caminhos import DATA_PROCESSED, MODELS_DIR, RAIZ

st.set_page_config(page_title="ReabMap SP", layout="wide")
st.title("ReabMap PR")
st.caption("Vazio de reabilitação no SUS no Paraná — prova de conceito. Dados desta tela são simulados no formato das fontes oficiais.")

indice_p = DATA_PROCESSED / "indice_vazio.csv"
pred_p = DATA_PROCESSED / "predicoes.csv"
painel_p = DATA_PROCESSED / "painel_mensal.csv"
metricas_p = MODELS_DIR / "metricas.json"

if not indice_p.exists():
    st.warning("Rode primeiro `python -m src.pipeline` na raiz do repositório.")
    st.stop()

indice = pd.read_csv(indice_p)
pred = pd.read_csv(pred_p)
painel = pd.read_csv(painel_p)
metricas = json.loads(metricas_p.read_text(encoding="utf-8")) if metricas_p.exists() else {}

if bool(indice["simulado"].all()):
    st.info("Todos os números desta demonstração estão marcados como **simulados**. Isso deve aparecer no PDF e no vídeo (regra da GS).")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Municípios no recorte", f"{indice['codigo_ibge'].nunique()}")
c2.metric("Prioridade alta", int((indice["prioridade"] == "alta").sum()))
c3.metric("MAPE do modelo", f"{metricas.get('lstm_ou_equivalente', {}).get('mape', '—')}%")
c4.metric("Modelo", metricas.get("modelo_principal", "—"))

st.subheader("Onde a fisioterapia deve faltar mais")
mapa = folium.Map(location=[-24.6, -51.4], zoom_start=7, tiles="CartoDB positron")
cores = {"alta": "#c0392b", "media": "#e67e22", "baixa": "#1e8449"}
for _, row in indice.iterrows():
    folium.CircleMarker(
        location=[row["lat"], row["lon"]],
        radius=6 + row["indice_vazio"] / 20,
        color=cores.get(str(row["prioridade"]), "#555"),
        fill=True,
        fill_opacity=0.75,
        popup=folium.Popup(
            f"<b>{row['municipio']}</b><br>Índice de vazio: {row['indice_vazio']}<br>"
            f"Fisios/10 mil: {row['fisios_por_10k']}<br>Demanda 3 meses: {row['demanda_3m']:.0f}",
            max_width=280,
        ),
    ).add_to(mapa)
st_folium(mapa, width=None, height=480)

esq, dir_ = st.columns((1, 1))
with esq:
    st.subheader("Ranking")
    mostra = indice[
        ["municipio", "indice_vazio", "prioridade", "demanda_3m", "fisios_por_10k", "pct_idosos"]
    ].rename(columns={
        "municipio": "Município",
        "indice_vazio": "Índice",
        "prioridade": "Prioridade",
        "demanda_3m": "Demanda prevista (3 meses)",
        "fisios_por_10k": "Fisios / 10 mil hab.",
        "pct_idosos": "% idosos",
    })
    st.dataframe(mostra, hide_index=True, use_container_width=True)
with dir_:
    st.subheader("Série e previsão")
    municipio = st.selectbox("Município", sorted(painel["municipio"].unique()))
    hist = painel[painel["municipio"] == municipio].sort_values("ano_mes")
    fut = pred[pred["municipio"] == municipio].sort_values("ano_mes")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist["ano_mes"], y=hist["atendimentos"], name="Observado", mode="lines"))
    if not fut.empty:
        fig.add_trace(go.Scatter(
            x=fut["ano_mes"], y=fut["previsto"], name="Previsto (3 meses)", mode="lines+markers",
            line=dict(dash="dash"),
        ))
        fig.add_trace(go.Scatter(
            x=fut["ano_mes"], y=fut["previsto_baseline"], name="Baseline", mode="lines",
            line=dict(dash="dot"),
        ))
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=360, legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)

st.markdown(
    "ODS 3 (meta 3.8, acesso a serviços de saúde) e ODS 10. "
    "Público-alvo: gestores municipais de saúde e quem desenha serviços de reabilitação no Paraná. Projeto acadêmico FIAP GS 2026.2, demonstração no domínio do GoFisio."
)
