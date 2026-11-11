"""Dashboard ReabMap — lê exclusivamente do Oracle FIAP."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from branca.element import MacroElement, Template
from streamlit_folium import st_folium

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.api.dados import enriquecer
from src.caminhos import MODELS_DIR
from src.ingestao.recorte import TOTAL_MUNICIPIOS_PR

st.set_page_config(
    page_title="FisioMAPA · Vazio de fisioterapia",
    page_icon=":material/map:",
    layout="wide",
)

MESES_PT = {
    1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
    7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez",
}
META_PR = TOTAL_MUNICIPIOS_PR

LEGENDA_MAPA = Template("""
{% macro html(this, kwargs) %}
<div style="
  position: fixed; bottom: 28px; left: 28px; z-index: 9999;
  background: rgba(255,255,255,0.94); padding: 10px 12px; border-radius: 6px;
  border: 1px solid #c5d4cd; font-family: sans-serif; font-size: 12px;
  color: #1c2b27; box-shadow: 0 1px 4px rgba(0,0,0,0.12); max-width: 230px;">
  <div style="font-weight: 600; margin-bottom: 6px;">Índice de vazio (0–100)</div>
  <div style="display:flex; align-items:center; gap:8px; margin:3px 0;">
    <span style="width:12px;height:12px;border-radius:50%;background:#b42318;display:inline-block;"></span>
    Alta (≥ 66) — maior pressão
  </div>
  <div style="display:flex; align-items:center; gap:8px; margin:3px 0;">
    <span style="width:12px;height:12px;border-radius:50%;background:#b54708;display:inline-block;"></span>
    Média (33–66)
  </div>
  <div style="display:flex; align-items:center; gap:8px; margin:3px 0;">
    <span style="width:12px;height:12px;border-radius:50%;background:#1a5f4a;display:inline-block;"></span>
    Baixa (&lt; 33)
  </div>
  <div style="margin-top:6px;color:#475467;line-height:1.35;">
    Maior índice = maior vazio relativo de fisioterapia no recorte.
  </div>
</div>
{% endmacro %}
""")


def rotulo_mes(ano_mes: str) -> str:
    partes = str(ano_mes).split("-")
    if len(partes) != 2:
        return str(ano_mes)
    try:
        return f"{MESES_PT[int(partes[1])]}/{partes[0]}"
    except (KeyError, ValueError):
        return str(ano_mes)


def fmt_int(valor) -> str:
    try:
        return f"{int(round(float(valor))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "—"


def fmt_num(valor, casas: int = 1) -> str:
    try:
        return f"{float(valor):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "—"


def fmt_mae(valor) -> str:
    try:
        return f"{float(valor):.0f}"
    except (TypeError, ValueError):
        return "—"


def fmt_mape(valor) -> str:
    try:
        return f"{float(valor):.1f}%"
    except (TypeError, ValueError):
        return "—"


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


def cor_prioridade(prioridade: str) -> str:
    return {"alta": "#b42318", "media": "#b54708", "baixa": "#1a5f4a"}.get(str(prioridade), "#475467")


def carregar_metricas() -> dict:
    metricas_p = MODELS_DIR / "metricas.json"
    if not metricas_p.exists():
        return {}
    try:
        return json.loads(metricas_p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


@st.cache_data(ttl=120, show_spinner="Lendo Oracle FIAP…")
def _carregar():
    from src.db.persistencia import ler_indice, ler_painel, ler_predicoes

    indice = enriquecer(ler_indice())
    pred = enriquecer(ler_predicoes())
    painel = enriquecer(ler_painel())
    return indice, pred, painel


# ── Cabeçalho ──────────────────────────────────────────────────────────────
st.title("FisioMAPA")
st.caption(
    "Mapa do vazio de fisioterapia no SUS no Paraná — demanda (SIA/SUS) versus oferta (CNES), "
    "com previsão dos próximos 3 meses. Dados agregados no Oracle FIAP."
)
st.info(
    "Board principal (viewport único, responsivo): SPA em `web/` — "
    "`python -m src.api.app` + `cd web && npm run dev` → http://localhost:5173. "
    "Este Streamlit fica como exploração secundária."
)


try:
    indice, pred, painel = _carregar()
except Exception as exc:
    st.error(f"Falha ao ler o Oracle FIAP: {exc}")
    st.info("Configure o `.env` e rode a ingestão/treino. Nada é inventado no dashboard.")
    st.stop()

if indice.empty and painel.empty:
    st.warning(
        "Oracle ainda sem índice e sem painel SIA. "
        f"Meta do projeto: {META_PR} municípios do Paraná. Rode a ingestão e o pipeline."
    )
    st.stop()

n_mun_indice = int(indice["codigo_ibge"].nunique()) if not indice.empty else 0
n_mun_sia = int(painel["codigo_ibge"].nunique()) if not painel.empty else 0
cobertura = max(n_mun_indice, n_mun_sia)

if cobertura < META_PR:
    st.warning(
        f"Cobertura parcial: **{cobertura}** de **{META_PR}** municípios do Paraná no Oracle. "
        "A ingestão noturna pode ainda estar em andamento — KPIs e ranking refletem só o que já foi gravado."
    )
elif n_mun_indice < META_PR and not painel.empty:
    st.info(
        f"SIA com {n_mun_sia} municípios, mas o índice de vazio tem {n_mun_indice}. "
        "Rode o treino/índice para atualizar o mapa de prioridade."
    )

if indice.empty:
    st.warning("Sem `REABMAP_INDICE` ainda. O mapa de vazio e o ranking ficam indisponíveis.")
    st.stop()

meses, preliminares, completas, totais_mes = competencias_status(painel) if not painel.empty else ([], set(), [], pd.Series(dtype=float))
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
if "fisioterapeutas" not in indice.columns:
    indice["fisioterapeutas"] = pd.NA
if "populacao" not in indice.columns:
    indice["populacao"] = pd.NA

metricas = carregar_metricas()
modelo_raw = str(metricas.get("modelo_principal", "—"))
if modelo_raw.strip().lower() == "lstm":
    modelo_label = "LSTM (TensorFlow)"
elif "baseline" in modelo_raw.lower() or "ridge" in modelo_raw.lower():
    modelo_label = "Baseline Ridge"
else:
    modelo_label = modelo_raw or "—"
met_lstm = metricas.get("lstm_ou_equivalente") or {}
met_mm = metricas.get("media_movel") or {}
met_ridge = metricas.get("baseline_ridge") or {}
lstm_vence = bool(metricas.get("lstm_vence_media_movel_mae", False))

# ── Filtros ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filtros")
    st.caption("Recorte aplicado a KPIs, mapa, ranking e gráficos.")

    mesos = sorted(m for m in indice["mesorregiao"].dropna().unique() if m and m != "—")
    meso_sel = st.multiselect("Mesorregião", mesos, default=[], placeholder="Todas")
    busca = st.text_input("Buscar município", placeholder="Ex.: Francisco Beltrão")
    faixa = st.slider("Faixa do índice de vazio", 0.0, 100.0, (0.0, 100.0), 1.0)
    prio_opcoes = ["alta", "media", "baixa"]
    prio_sel = st.pills(
        "Prioridade",
        prio_opcoes,
        selection_mode="multi",
        default=prio_opcoes,
    )
    st.divider()
    st.caption(f"Meta PR: {META_PR} municípios · Oracle agora: {cobertura}")

base = indice.copy()
if meso_sel:
    base = base[base["mesorregiao"].isin(meso_sel)]
if busca.strip():
    q = busca.strip().casefold()
    base = base[base["municipio"].astype(str).str.casefold().str.contains(q, na=False)]
base = base[
    (base["indice_vazio"] >= faixa[0]) & (base["indice_vazio"] <= faixa[1])
]
if prio_sel:
    base = base[base["prioridade"].astype(str).isin(prio_sel)]
else:
    base = base.iloc[0:0]

visivel = base.sort_values("indice_vazio", ascending=False)

if visivel.empty:
    st.warning("Nenhum município neste filtro. Afrouxe mesorregião, busca, faixa ou prioridade.")
    st.stop()

codigos_vis = set(visivel["codigo_ibge"].astype(int))
painel_vis = painel[painel["codigo_ibge"].isin(codigos_vis)] if not painel.empty else painel
pred_vis = pred[pred["codigo_ibge"].isin(codigos_vis)] if not pred.empty else pred

if bool(indice.get("simulado", pd.Series([False])).all()) and len(indice):
    st.error("Dados marcados como simulados — esta PoC exige ingestão oficial.")

rotulos_comp = [rotulo_mes(m) + (" · preliminar" if m in preliminares else "") for m in meses]
st.success(
    f"{visivel['codigo_ibge'].nunique()} municípios no filtro · "
    f"{len(meses)} competências SIA"
    + (f": {', '.join(rotulos_comp)}" if meses else "")
    + f" · modelo principal: {modelo_label}"
)

if preliminares:
    nomes_p = ", ".join(rotulo_mes(m) for m in sorted(preliminares))
    st.warning(
        f"Competência(s) com volume muito abaixo da mediana ({nomes_p}) — "
        "provável publicação incompleta no DATASUS. "
        f"Demanda observada dos últimos 3 meses usa {', '.join(rotulo_mes(m) for m in meses_obs_3)}."
    )

# ── KPIs ────────────────────────────────────────────────────────────────────
total_sia = float(painel_vis["atendimentos"].sum()) if not painel_vis.empty else 0.0
total_fisios = float(pd.to_numeric(visivel["fisioterapeutas"], errors="coerce").fillna(0).sum())
mediana_idx = float(visivel["indice_vazio"].median())
media_idx = float(visivel["indice_vazio"].mean())
n_alta = int((visivel["prioridade"].astype(str) == "alta").sum())
top_gaps = visivel.head(3)["municipio"].tolist()

spark_sia = [int(totais_mes.get(m, 0)) for m in meses] if len(meses) else None

with st.container(horizontal=True):
    st.metric(
        "Municípios no filtro",
        f"{visivel['codigo_ibge'].nunique()}",
        delta=f"{cobertura}/{META_PR} no Oracle",
        border=True,
    )
    st.metric(
        "Procedimentos SIA",
        fmt_int(total_sia),
        delta=f"{len(meses)} competências" if meses else None,
        border=True,
        chart_data=spark_sia,
        chart_type="bar",
    )
    st.metric(
        "Fisioterapeutas (CNES)",
        fmt_int(total_fisios),
        border=True,
    )
    st.metric(
        "Índice (mediana / média)",
        f"{fmt_num(mediana_idx)} / {fmt_num(media_idx)}",
        delta=f"{n_alta} prioridade alta",
        border=True,
    )

if top_gaps:
    st.caption("Maiores vazios no filtro: " + " · ".join(top_gaps))

# ── Abas principais ─────────────────────────────────────────────────────────
tab_mapa, tab_ranking, tab_serie, tab_modelo, tab_metodo = st.tabs([
    ":material/map: Mapa",
    ":material/table: Ranking",
    ":material/show_chart: Série temporal",
    ":material/psychology: Modelo",
    ":material/menu_book: Metodologia",
])

with tab_mapa:
    st.subheader("Onde a fisioterapia deve faltar mais")
    st.caption(
        "Círculos no OpenStreetMap. Cor = prioridade do índice de vazio; "
        "tamanho cresce com o índice. Clique no ponto para detalhes."
    )
    pontos = visivel.dropna(subset=["lat", "lon"])
    if pontos.empty:
        centro, zoom = [-24.7, -51.5], 6
    elif meso_sel and len(meso_sel) == 1 and "Sudoeste" in meso_sel[0]:
        centro, zoom = [-26.0, -53.1], 8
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
    for _, row in pontos.iterrows():
        idx = float(row["indice_vazio"])
        popup_html = (
            f"<b>{row['municipio']}</b> ({row.get('uf', '')})<br>"
            f"Mesorregião: {row.get('mesorregiao', '—')}<br>"
            f"Índice de vazio: <b>{fmt_num(idx)}</b> ({row.get('prioridade', '—')})<br>"
            f"Fisios/10 mil: {fmt_num(row.get('fisios_por_10k'), 2)} "
            f"({fmt_int(row.get('fisioterapeutas'))} profissionais)<br>"
            f"Demanda prevista (3m): {fmt_int(row.get('demanda_3m'))}<br>"
            f"Demanda observada ({', '.join(rotulo_mes(m) for m in meses_obs_3) or '—'}): "
            f"{fmt_int(row.get('demanda_obs_3m'))}<br>"
            f"% idosos: {fmt_num(100 * float(row['pct_idosos']) if pd.notna(row.get('pct_idosos')) else None, 1)}%"
        )
        folium.CircleMarker(
            location=[float(row["lat"]), float(row["lon"])],
            radius=4 + idx / 20,
            color=cor_prioridade(str(row.get("prioridade"))),
            fill=True,
            fill_opacity=0.78,
            popup=folium.Popup(popup_html, max_width=340),
            tooltip=f"{row['municipio']} · índice {fmt_num(idx)}",
        ).add_to(mapa)
    legenda = MacroElement()
    legenda._template = LEGENDA_MAPA
    mapa.get_root().add_child(legenda)

    if pontos.empty:
        st.warning("Sem coordenadas (lat/lon) para plotar no mapa neste filtro.")
    mapa_key = (
        f"mapa-{'-'.join(meso_sel) or 'todas'}-{busca}-{faixa[0]}-{faixa[1]}-"
        f"{'-'.join(prio_sel or [])}"
    )
    st_folium(mapa, width=None, height=520, key=mapa_key)

with tab_ranking:
    st.subheader("Ranking de vazio (pior primeiro)")
    mostra = visivel[[
        "municipio", "uf", "mesorregiao", "indice_vazio", "prioridade",
        "fisios_por_10k", "fisioterapeutas", "demanda_obs_3m", "demanda_3m",
        "demanda_por_10k", "pct_idosos", "populacao",
    ]].copy()
    mostra["pct_idosos"] = pd.to_numeric(mostra["pct_idosos"], errors="coerce") * 100
    mostra = mostra.rename(columns={
        "municipio": "Município",
        "uf": "UF",
        "mesorregiao": "Mesorregião",
        "indice_vazio": "Índice",
        "prioridade": "Prioridade",
        "fisios_por_10k": "Fisios / 10 mil",
        "fisioterapeutas": "Fisios (CNES)",
        "demanda_obs_3m": "Demanda obs. 3m",
        "demanda_3m": "Demanda prev. 3m",
        "demanda_por_10k": "Demanda prev. / 10 mil",
        "pct_idosos": "% idosos",
        "populacao": "População",
    })
    st.dataframe(
        mostra,
        hide_index=True,
        width="stretch",
        column_config={
            "Índice": st.column_config.ProgressColumn(
                "Índice",
                min_value=0,
                max_value=100,
                format="%.1f",
            ),
            "Fisios / 10 mil": st.column_config.NumberColumn(format="%.2f"),
            "Fisios (CNES)": st.column_config.NumberColumn(format="%d"),
            "Demanda obs. 3m": st.column_config.NumberColumn(format="%d"),
            "Demanda prev. 3m": st.column_config.NumberColumn(format="%.0f"),
            "Demanda prev. / 10 mil": st.column_config.NumberColumn(format="%.1f"),
            "% idosos": st.column_config.NumberColumn(format="%.1f"),
            "População": st.column_config.NumberColumn(format="%d"),
        },
    )
    st.caption(
        "Índice 0–100 = maior vazio relativo no recorte (demanda prevista/10 mil ↑, "
        "oferta de fisios/10 mil ↓, peso de idosos). Ordenado do pior para o melhor."
    )

with tab_serie:
    st.subheader("Produção SIA por competência")
    if painel_vis.empty or not meses:
        st.info("Sem série mensal em `REABMAP_SIA_MENSAL` para este filtro.")
    else:
        st.caption(
            "Barras = produção oficial SIA/SUS (SIGTAP 03.02) no filtro. "
            "Laranja = competência preliminar. Linha tracejada = previsão do modelo principal."
        )
        fig_comp = go.Figure()
        y_obs = [
            int(painel_vis[painel_vis["ano_mes"].astype(str) == m]["atendimentos"].sum())
            for m in meses
        ]
        cores = ["#b54708" if m in preliminares else "#175cd3" for m in meses]
        fig_comp.add_trace(go.Bar(
            x=[rotulo_mes(m) for m in meses],
            y=y_obs,
            marker_color=cores,
            name="Observado (SIA)",
        ))
        if not pred_vis.empty:
            fut = pred_vis.groupby("ano_mes")["previsto"].sum().sort_index()
            fig_comp.add_trace(go.Scatter(
                x=[rotulo_mes(m) for m in fut.index.astype(str)],
                y=fut.values,
                name=f"Previsto ({modelo_label})",
                mode="lines+markers",
                line=dict(dash="dash", color="#1a5f4a"),
            ))
        fig_comp.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=320,
            legend=dict(orientation="h"),
            yaxis_title="Atendimentos",
            plot_bgcolor="#f5f7f6",
            paper_bgcolor="#f5f7f6",
        )
        st.plotly_chart(fig_comp, width="stretch")

    st.subheader("Série de um município")
    opcoes = sorted(visivel["municipio"].dropna().unique())
    municipio = st.selectbox("Município", opcoes, index=0)
    hist = (
        painel[painel["municipio"] == municipio].sort_values("ano_mes")
        if not painel.empty else pd.DataFrame()
    )
    fut = (
        pred[pred["municipio"] == municipio].sort_values("ano_mes")
        if not pred.empty else pd.DataFrame()
    )
    if hist.empty and fut.empty:
        st.info("Sem série para este município.")
    else:
        fig = go.Figure()
        if not hist.empty:
            fig.add_trace(go.Scatter(
                x=[rotulo_mes(m) for m in hist["ano_mes"].astype(str)],
                y=hist["atendimentos"],
                name="Observado (SIA)",
                mode="lines+markers",
                line=dict(color="#175cd3"),
            ))
        if not fut.empty:
            fig.add_trace(go.Scatter(
                x=[rotulo_mes(m) for m in fut["ano_mes"].astype(str)],
                y=fut["previsto"],
                name=f"Previsto ({modelo_label})",
                mode="lines+markers",
                line=dict(dash="dash", color="#1a5f4a"),
            ))
            if "previsto_baseline" in fut.columns:
                fig.add_trace(go.Scatter(
                    x=[rotulo_mes(m) for m in fut["ano_mes"].astype(str)],
                    y=fut["previsto_baseline"],
                    name="Baseline Ridge",
                    mode="lines",
                    line=dict(dash="dot", color="#475467"),
                ))
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=360,
            legend=dict(orientation="h"),
            yaxis_title="Atendimentos",
            plot_bgcolor="#f5f7f6",
            paper_bgcolor="#f5f7f6",
        )
        st.plotly_chart(fig, width="stretch")
        st.caption(
            f"Competências observadas: {', '.join(rotulo_mes(m) for m in meses) or '—'}. "
            "A previsão começa após o último mês com dado SIA."
        )

with tab_modelo:
    st.subheader("Comparação honesta dos modelos")
    st.caption(
        "Métricas em holdout municipal (`models/metricas.json`). "
        "O modelo principal alimenta o índice, mas MAE menor vence na comparação."
    )
    c1, c2, c3 = st.columns(3, border=True)
    with c1:
        st.markdown("**LSTM (TensorFlow)**")
        st.metric("MAE", fmt_mae(met_lstm.get("mae")))
        st.metric("MAPE", fmt_mape(met_lstm.get("mape")))
        if modelo_raw.strip().lower() == "lstm":
            st.badge("Modelo principal", icon=":material/star:", color="green")
    with c2:
        st.markdown("**Média móvel**")
        st.metric("MAE", fmt_mae(met_mm.get("mae")))
        st.metric("MAPE", fmt_mape(met_mm.get("mape")))
        if lstm_vence:
            st.badge("LSTM melhor em MAE", icon=":material/check:", color="green")
        else:
            st.badge("Melhor MAE neste run", icon=":material/trending_down:", color="orange")
    with c3:
        st.markdown("**Baseline Ridge**")
        st.metric("MAE", fmt_mae(met_ridge.get("mae")))
        st.metric("MAPE", fmt_mape(met_ridge.get("mape")))

    if met_lstm or met_mm or met_ridge:
        if not lstm_vence and modelo_raw.strip().lower() == "lstm":
            st.warning(
                "Neste treino a **média móvel tem MAE menor** que a LSTM "
                f"({fmt_mae(met_mm.get('mae'))} vs {fmt_mae(met_lstm.get('mae'))}). "
                "A LSTM permanece como modelo principal do pipeline (flag "
                "`lstm_vence_media_movel_mae=false`), mas o dashboard não esconde isso."
            )
        elif lstm_vence:
            st.success("Neste treino a LSTM venceu a média móvel em MAE.")
        st.caption(
            f"Municípios no teste: {metricas.get('n_municipios_teste', '—')} · "
            f"lookback {metricas.get('lookback', '—')} · horizonte {metricas.get('horizonte', '—')}. "
            "MAPE infla em municípios pequenos; use MAE para comparar."
        )
    else:
        st.info("Arquivo `models/metricas.json` ausente — rode o treino para ver MAE/MAPE.")

    if pred.empty:
        st.warning("Sem linhas em `REABMAP_PREDICAO`. O mapa de demanda prevista fica limitado.")

with tab_metodo:
    st.markdown(
        f"""
**Pergunta.** Em quais municípios do Paraná a demanda por fisioterapia no SUS deve
pressionar mais a oferta nos próximos 3 meses?

**Índice de vazio (0–100).** Combina, no recorte atual: demanda prevista por 10 mil hab.,
oferta de fisioterapeutas por 10 mil hab. e percentual de idosos. Valor mais alto =
maior vazio relativo de atendimento.

**Fontes (só agregados públicos)**
- **DATASUS SIA/SUS** — produção ambulatorial aprovada, subgrupo SIGTAP 03.02 (fisioterapia)
- **CNES** — estoque de profissionais CBO família 2236 (sem identificação)
- **IBGE** — população, envelhecimento, coordenadas e mesorregiões

**Persistência.** Oracle FIAP (`REABMAP_*`). Sem microdado de paciente. Meta: **{META_PR}**
municípios (UF 41). Cobertura atual no Oracle: **{cobertura}**.

**Leitura de fisios/10 mil.** Não há parâmetro único obrigatório do MS. Referências
citadas no Brasil: COFFITO/OMS (~10/10 mil) e literatura (~6,7/10 mil). O painel mostra
o estoque CNES dividido pela população IBGE.
"""
    )
    with st.expander("Referências normativas e de literatura"):
        st.markdown(
            """
- [Portaria GM/MS 1.631/2015](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2015/prt1631_01_10_2015.html) —
  critérios indicativos de programação do SUS (sem razão única de estoque de fisios).
- [COFFITO (2015)](https://www.coffito.gov.br/nsite/?p=2602) — menção à OMS de 1 fisio / 1.000 hab.
- [Fisioterapia em Movimento (2022)](https://www.scielo.br/j/fm/a/nxfcXvVx4bHTsh8vkB3fJkB/?lang=pt) —
  cerca de 1 / 1.500 hab.
"""
        )

st.divider()
st.caption(
    "Fontes: IBGE · DATASUS SIA/SUS · CNES · Oracle FIAP · ODS 3 (meta 3.8) e ODS 10 · "
    "FIAP GS 2026.2 · domínio GoFisio · ReabMap PR"
)
