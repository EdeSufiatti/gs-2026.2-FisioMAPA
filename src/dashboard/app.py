"""Dashboard ReabMap — lê exclusivamente do Oracle FIAP."""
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
from src.ingestao.recorte import CODIGOS_SUDOESTE

st.set_page_config(page_title="ReabMap", layout="wide")

UFS = {
    11: ("RO", "Rondônia", "Norte"),
    12: ("AC", "Acre", "Norte"),
    13: ("AM", "Amazonas", "Norte"),
    14: ("RR", "Roraima", "Norte"),
    15: ("PA", "Pará", "Norte"),
    16: ("AP", "Amapá", "Norte"),
    17: ("TO", "Tocantins", "Norte"),
    21: ("MA", "Maranhão", "Nordeste"),
    22: ("PI", "Piauí", "Nordeste"),
    23: ("CE", "Ceará", "Nordeste"),
    24: ("RN", "Rio Grande do Norte", "Nordeste"),
    25: ("PB", "Paraíba", "Nordeste"),
    26: ("PE", "Pernambuco", "Nordeste"),
    27: ("AL", "Alagoas", "Nordeste"),
    28: ("SE", "Sergipe", "Nordeste"),
    29: ("BA", "Bahia", "Nordeste"),
    31: ("MG", "Minas Gerais", "Sudeste"),
    32: ("ES", "Espírito Santo", "Sudeste"),
    33: ("RJ", "Rio de Janeiro", "Sudeste"),
    35: ("SP", "São Paulo", "Sudeste"),
    41: ("PR", "Paraná", "Sul"),
    42: ("SC", "Santa Catarina", "Sul"),
    43: ("RS", "Rio Grande do Sul", "Sul"),
    50: ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    51: ("MT", "Mato Grosso", "Centro-Oeste"),
    52: ("GO", "Goiás", "Centro-Oeste"),
    53: ("DF", "Distrito Federal", "Centro-Oeste"),
}
MESES_PT = {
    1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
    7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez",
}
SUDOESTE = {int(c) for c in CODIGOS_SUDOESTE}


def rotulo_mes(ano_mes: str) -> str:
    partes = str(ano_mes).split("-")
    if len(partes) != 2:
        return str(ano_mes)
    try:
        return f"{MESES_PT[int(partes[1])]}/{partes[0]}"
    except (KeyError, ValueError):
        return str(ano_mes)


def geo_de_codigo(codigo) -> tuple[str, str, str, str]:
    try:
        codigo_i = int(codigo)
        uf_id = int(str(codigo_i)[:2])
    except (TypeError, ValueError):
        return ("—", "—", "—", "—")
    sigla, estado, regiao = UFS.get(uf_id, ("—", "—", "—"))
    meso = "Sudoeste Paranaense" if codigo_i in SUDOESTE else "—"
    return sigla, estado, regiao, meso


def enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty or "codigo_ibge" not in df.columns:
        return df
    extra = df["codigo_ibge"].map(geo_de_codigo)
    out = df.copy()
    out["uf"] = extra.map(lambda x: x[0])
    out["estado"] = extra.map(lambda x: x[1])
    out["regiao"] = extra.map(lambda x: x[2])
    out["mesorregiao"] = extra.map(lambda x: x[3])
    return out


def competencias_status(painel: pd.DataFrame) -> tuple[list[str], set[str], list[str], pd.Series]:
    totais = painel.groupby("ano_mes")["atendimentos"].sum().sort_index()
    totais.index = totais.index.astype(str)
    meses = list(totais.index)
    if not meses:
        return [], set(), [], totais
    mediana = float(totais.median())
    preliminares = {m for m, v in totais.items() if mediana > 0 and float(v) < 0.3 * mediana}
    completas = [m for m in meses if m not in preliminares]
    return meses, preliminares, completas, totais


@st.cache_data(ttl=120, show_spinner="Lendo Oracle FIAP…")
def _carregar():
    from src.db.persistencia import ler_indice, ler_painel, ler_predicoes

    indice = enriquecer(ler_indice())
    pred = enriquecer(ler_predicoes())
    painel = enriquecer(ler_painel())
    return indice, pred, painel


st.title("ReabMap")
st.caption(
    "Vazio de reabilitação no SUS — demanda de fisioterapia (SIA/SUS) e oferta (CNES), "
    "com previsão LSTM dos próximos 3 meses. Origem: Oracle FIAP (IBGE + DATASUS)."
)

try:
    indice, pred, painel = _carregar()
except Exception as exc:
    st.error(f"Falha ao ler o Oracle FIAP: {exc}")
    st.info("Configure o `.env` e rode a ingestão/treino.")
    st.stop()

if indice.empty or painel.empty:
    st.warning("Oracle sem índice ou painel SIA ainda. A ingestão/treino precisa ter rodado.")
    st.stop()

meses, preliminares, completas, totais_mes = competencias_status(painel)
meses_obs_3 = completas[-3:] if completas else meses[-3:]
obs_3 = (
    painel[painel["ano_mes"].astype(str).isin(meses_obs_3)]
    .groupby("codigo_ibge")["atendimentos"]
    .sum()
    if meses_obs_3
    else pd.Series(dtype=float)
)
indice = indice.copy()
indice["demanda_obs_3m"] = indice["codigo_ibge"].map(obs_3).fillna(0)

metricas_p = MODELS_DIR / "metricas.json"
metricas = json.loads(metricas_p.read_text(encoding="utf-8")) if metricas_p.exists() else {}
modelo_raw = str(metricas.get("modelo_principal", "—"))
if modelo_raw.strip().lower() == "lstm":
    modelo_label = "LSTM"
elif "baseline" in modelo_raw.lower() or "ridge" in modelo_raw.lower():
    modelo_label = "Baseline Ridge"
else:
    modelo_label = modelo_raw
met_lstm = metricas.get("lstm_ou_equivalente") or {}
met_mm = metricas.get("media_movel") or {}

st.sidebar.header("Filtros")
regioes = sorted(indice["regiao"].dropna().unique())
regiao_sel = st.sidebar.selectbox("Região", ["Todas"] + regioes)
base = indice if regiao_sel == "Todas" else indice[indice["regiao"] == regiao_sel]
estados = sorted(base["estado"].dropna().unique())
estado_sel = st.sidebar.selectbox("Estado", ["Todos"] + estados)
base = base if estado_sel == "Todos" else base[base["estado"] == estado_sel]
cidades = sorted(base["municipio"].dropna().unique())
cidade_sel = st.sidebar.selectbox("Cidade", ["Todas"] + cidades)
visivel = base if cidade_sel == "Todas" else base[base["municipio"] == cidade_sel]

if visivel.empty:
    st.warning("Nenhum município neste filtro.")
    st.stop()

rotulos_comp = [rotulo_mes(m) + (" · preliminar" if m in preliminares else "") for m in meses]
st.success(
    f"{visivel['codigo_ibge'].nunique()} municípios no filtro · "
    f"{len(meses)} competências SIA: {', '.join(rotulos_comp)} · modelo {modelo_label}"
)

if preliminares:
    nomes_p = ", ".join(rotulo_mes(m) for m in sorted(preliminares))
    st.warning(
        f"A competência {nomes_p} chegou com volume muito abaixo das demais "
        f"(provável publicação incompleta no DATASUS). "
        f"A demanda observada dos últimos 3 meses usa {', '.join(rotulo_mes(m) for m in meses_obs_3)}."
    )

if bool(indice.get("simulado", pd.Series([False])).all()) and len(indice):
    st.error("Dados marcados como simulados — esta PoC exige ingestão oficial.")

mae = met_lstm.get("mae")
mae_mm = met_mm.get("mae")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Municípios", f"{visivel['codigo_ibge'].nunique()}")
c2.metric("Prioridade alta", int((visivel["prioridade"] == "alta").sum()))
c3.metric("MAE da LSTM", f"{mae:.0f}" if isinstance(mae, (int, float)) else "—")
c4.metric("Modelo", modelo_label)
if isinstance(mae, (int, float)) and isinstance(mae_mm, (int, float)):
    st.caption(
        f"MAE da média móvel: {mae_mm:.0f}. O MAPE ({met_lstm.get('mape', '—')}%) "
        "fica alto em municípios pequenos; o MAE compara melhor os modelos."
    )

st.subheader("Produção SIA por competência")
st.caption(
    "Cada barra é um mês oficial do SIA/SUS (subgrupo SIGTAP 03.02). "
    "A barra laranja está preliminar. A linha pontilhada é a previsão LSTM do recorte visível."
)
fig_comp = go.Figure()
painel_vis = painel[painel["codigo_ibge"].isin(visivel["codigo_ibge"])]
cores = ["#e67e22" if m in preliminares else "#1f6feb" for m in meses]
fig_comp.add_trace(go.Bar(
    x=[rotulo_mes(m) for m in meses],
    y=[int(painel_vis[painel_vis["ano_mes"].astype(str) == m]["atendimentos"].sum()) for m in meses],
    marker_color=cores,
    name="Observado (SIA)",
))
if not pred.empty:
    pred_vis = pred[pred["codigo_ibge"].isin(visivel["codigo_ibge"])]
    if not pred_vis.empty:
        fut = pred_vis.groupby("ano_mes")["previsto"].sum().sort_index()
        fig_comp.add_trace(go.Scatter(
            x=[rotulo_mes(m) for m in fut.index.astype(str)],
            y=fut.values,
            name="Previsto (LSTM, 3 meses)",
            mode="lines+markers",
            line=dict(dash="dash", color="#7d3c98"),
        ))
fig_comp.update_layout(
    margin=dict(l=10, r=10, t=10, b=10), height=280,
    legend=dict(orientation="h"), yaxis_title="Atendimentos",
)
st.plotly_chart(fig_comp, width="stretch")

st.subheader("Onde a fisioterapia deve faltar mais")
pontos = visivel.dropna(subset=["lat", "lon"])
if pontos.empty:
    centro, zoom = [-24.7, -51.5], 6
elif (
    pontos["lat"].between(-27.2, -25.3).all()
    and pontos["lon"].between(-54.2, -51.8).all()
):
    centro, zoom = [-26.0, -53.1], 8
elif pontos["uf"].nunique() == 1:
    centro, zoom = [float(pontos["lat"].mean()), float(pontos["lon"].mean())], 7
else:
    centro, zoom = [float(pontos["lat"].mean()), float(pontos["lon"].mean())], 5

mapa = folium.Map(location=centro, zoom_start=zoom, tiles="OpenStreetMap")
cores_prio = {"alta": "#c0392b", "media": "#e67e22", "baixa": "#1e8449"}
for _, row in pontos.iterrows():
    folium.CircleMarker(
        location=[float(row["lat"]), float(row["lon"])],
        radius=4 + float(row["indice_vazio"]) / 25,
        color=cores_prio.get(str(row["prioridade"]), "#555"),
        fill=True,
        fill_opacity=0.75,
        popup=folium.Popup(
            f"<b>{row['municipio']}</b> ({row.get('uf', '')})<br>"
            f"Índice de vazio: {row['indice_vazio']}<br>"
            f"Fisios/10 mil: {row.get('fisios_por_10k', '—')}<br>"
            f"Demanda prevista (3m): {row['demanda_3m']:.0f}<br>"
            f"Demanda observada ({', '.join(rotulo_mes(m) for m in meses_obs_3)}): "
            f"{row['demanda_obs_3m']:.0f}",
            max_width=320,
        ),
    ).add_to(mapa)
if pontos.empty:
    st.warning("Sem coordenadas (lat/lon) para plotar no mapa.")
st_folium(mapa, width=None, height=480, key=f"mapa-{regiao_sel}-{estado_sel}-{cidade_sel}")

esq, dir_ = st.columns((1, 1))
with esq:
    st.subheader("Ranking")
    mostra = visivel[[
        "municipio", "uf", "mesorregiao", "indice_vazio", "prioridade",
        "demanda_obs_3m", "demanda_3m", "fisios_por_10k", "pct_idosos",
    ]].rename(columns={
        "municipio": "Município",
        "uf": "UF",
        "mesorregiao": "Mesorregião",
        "indice_vazio": "Índice de vazio",
        "prioridade": "Prioridade",
        "demanda_obs_3m": "Demanda observada (3 meses completos)",
        "demanda_3m": "Demanda prevista (3 meses)",
        "fisios_por_10k": "Fisios / 10 mil hab.",
        "pct_idosos": "% idosos",
    })
    st.dataframe(mostra, hide_index=True, width="stretch")
    st.caption(
        "O índice combina demanda prevista por 10 mil hab., oferta de fisios por 10 mil hab. "
        "e percentual de idosos (valores mais altos = maior prioridade relativa no recorte)."
    )
with dir_:
    st.subheader("Série e previsão")
    opcoes = sorted(visivel["municipio"].dropna().unique())
    padrao = cidade_sel if cidade_sel in opcoes else opcoes[0]
    municipio = st.selectbox("Município no gráfico", opcoes, index=opcoes.index(padrao))
    hist = painel[painel["municipio"] == municipio].sort_values("ano_mes")
    fut = pred[pred["municipio"] == municipio].sort_values("ano_mes") if not pred.empty else pred
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[rotulo_mes(m) for m in hist["ano_mes"].astype(str)],
        y=hist["atendimentos"],
        name="Observado (SIA)",
        mode="lines+markers",
    ))
    if not fut.empty:
        fig.add_trace(go.Scatter(
            x=[rotulo_mes(m) for m in fut["ano_mes"].astype(str)],
            y=fut["previsto"],
            name="Previsto LSTM (próximos 3 meses)",
            mode="lines+markers",
            line=dict(dash="dash"),
        ))
        if "previsto_baseline" in fut.columns:
            fig.add_trace(go.Scatter(
                x=[rotulo_mes(m) for m in fut["ano_mes"].astype(str)],
                y=fut["previsto_baseline"],
                name="Baseline (Ridge)",
                mode="lines",
                line=dict(dash="dot"),
            ))
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10), height=360,
        legend=dict(orientation="h"), yaxis_title="Atendimentos",
    )
    st.plotly_chart(fig, width="stretch")
    st.caption(
        f"Competências observadas: {', '.join(rotulo_mes(m) for m in meses)}. "
        "A previsão começa após o último mês com dado SIA."
    )

with st.expander("Como ler fisios por 10 mil habitantes e o índice"):
    st.markdown(
        """
Não existe um parâmetro único e obrigatório do Ministério da Saúde para fisioterapeutas
por 10 mil habitantes. A [Portaria GM/MS 1.631/2015](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2015/prt1631_01_10_2015.html)
traz critérios indicativos de programação do SUS, sem essa razão de estoque.

Referências usadas no Brasil:
- O [COFFITO (2015)](https://www.coffito.gov.br/nsite/?p=2602) citou a OMS com **1 fisioterapeuta para cada 1.000 habitantes** (10 por 10 mil).
- Estudos como o da [Fisioterapia em Movimento (2022)](https://www.scielo.br/j/fm/a/nxfcXvVx4bHTsh8vkB3fJkB/?lang=pt) citam **1 para cada 1.500 habitantes** (cerca de 6,7 por 10 mil).
- A OMS, em documento de 2018 sobre reabilitação, afirma que **não há um mínimo universalmente acordado**.

O número do painel vem do CNES (CBO 2236) dividido pela população IBGE, vezes 10 mil.
"""
    )

st.markdown(
    "Fontes: **IBGE**, **DATASUS SIA/SUS** e **CNES**. "
    "Persistência: **Oracle FIAP**. Sem microdado de paciente. "
    "ODS 3 (meta 3.8) e ODS 10 · FIAP GS 2026.2 · domínio GoFisio."
)
