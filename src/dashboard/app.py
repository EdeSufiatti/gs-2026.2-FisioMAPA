"""Dashboard ReabMap PR — lê exclusivamente do Oracle FIAP."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.caminhos import MODELS_DIR

st.set_page_config(page_title="ReabMap PR", layout="wide")
st.title("ReabMap PR")
st.caption(
    "Vazio de reabilitação no SUS — Paraná (fase ágil: Sudoeste 37 mun.; meta: 399). "
    "Origem exclusiva: Oracle FIAP (IBGE + DATASUS SIA/SUS + CNES)."
)


@st.cache_data(ttl=300, show_spinner="Lendo Oracle FIAP…")
def _carregar():
    from src.db.persistencia import ler_indice, ler_painel, ler_predicoes

    indice = ler_indice()
    pred = ler_predicoes()
    painel = ler_painel()
    return indice, pred, painel


try:
    indice, pred, painel = _carregar()
except Exception as exc:
    st.error(f"Falha ao ler o Oracle FIAP: {exc}")
    st.info("Configure o `.env` e rode `python -m src.pipeline`.")
    st.stop()

if indice.empty or painel.empty:
    st.warning("Oracle sem índice/painel. Rode `python -m src.pipeline`.")
    st.stop()

metricas_p = MODELS_DIR / "metricas.json"
metricas = json.loads(metricas_p.read_text(encoding="utf-8")) if metricas_p.exists() else {}

st.success(
    f"Oracle FIAP · {indice['codigo_ibge'].nunique()} municípios · "
    f"{painel['ano_mes'].nunique()} competências SIA"
)

if bool(indice.get("simulado", pd.Series([False])).all()) and len(indice):
    st.error("Dados marcados como simulados — esta PoC exige ingestão oficial.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Municípios (PR)", f"{indice['codigo_ibge'].nunique()}")
c2.metric("Prioridade alta", int((indice["prioridade"] == "alta").sum()))
c3.metric("MAPE", f"{metricas.get('lstm_ou_equivalente', {}).get('mape', '—')}%")
c4.metric("Modelo", metricas.get("modelo_principal", "—"))

st.subheader("Onde a fisioterapia deve faltar mais")
mapa = folium.Map(location=[-24.7, -51.5], zoom_start=7, tiles="CartoDB positron")
cores = {"alta": "#c0392b", "media": "#e67e22", "baixa": "#1e8449"}
for _, row in indice.iterrows():
    if pd.isna(row.get("lat")) or pd.isna(row.get("lon")):
        continue
    folium.CircleMarker(
        location=[row["lat"], row["lon"]],
        radius=4 + float(row["indice_vazio"]) / 25,
        color=cores.get(str(row["prioridade"]), "#555"),
        fill=True,
        fill_opacity=0.75,
        popup=folium.Popup(
            f"<b>{row['municipio']}</b><br>Índice: {row['indice_vazio']}<br>"
            f"Fisios/10 mil: {row.get('fisios_por_10k', '—')}<br>"
            f"Demanda 3m: {row['demanda_3m']:.0f}",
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
    municipio = st.selectbox("Município", sorted(painel["municipio"].dropna().unique()))
    hist = painel[painel["municipio"] == municipio].sort_values("ano_mes")
    fut = pred[pred["municipio"] == municipio].sort_values("ano_mes") if not pred.empty else pred
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist["ano_mes"], y=hist["atendimentos"], name="Observado", mode="lines"))
    if not fut.empty:
        fig.add_trace(go.Scatter(
            x=fut["ano_mes"], y=fut["previsto"], name="Previsto (3 meses)",
            mode="lines+markers", line=dict(dash="dash"),
        ))
        if "previsto_baseline" in fut.columns:
            fig.add_trace(go.Scatter(
                x=fut["ano_mes"], y=fut["previsto_baseline"], name="Baseline",
                mode="lines", line=dict(dash="dot"),
            ))
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=360, legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)

st.markdown(
    "Fontes públicas documentadas: **IBGE**, **DATASUS SIA/SUS (PAPR)** e **CNES (PFPR)**. "
    "Persistência: **Oracle FIAP**. Sem microdado de paciente. "
    "ODS 3 (meta 3.8) e ODS 10 · FIAP GS 2026.2 · domínio GoFisio."
)
