"""Agrega leituras Oracle para o board SPA.

Municípios, índice, SIA, fisios, demanda, população, % idosos, previsões e
mesorregião vêm das tabelas REABMAP_*. UF/estado/região são só o prefixo
oficial do código IBGE (2 dígitos). Snapshot não alimenta o /api/board.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.caminhos import MODELS_DIR, RAIZ
from src.ingestao.recorte import TOTAL_MUNICIPIOS_PR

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
META_PR = TOTAL_MUNICIPIOS_PR
SNAPSHOT_PATH = RAIZ / "web" / "public" / "data" / "snapshot.json"


def rotulo_mes(ano_mes: str) -> str:
    partes = str(ano_mes).split("-")
    if len(partes) != 2:
        return str(ano_mes)
    try:
        return f"{MESES_PT[int(partes[1])]}/{partes[0]}"
    except (KeyError, ValueError):
        return str(ano_mes)


def rotulos_uf(codigo) -> tuple[str, str, str]:
    """UF, estado e região a partir dos 2 primeiros dígitos do código IBGE."""
    try:
        uf_id = int(str(int(codigo))[:2])
    except (TypeError, ValueError):
        return ("—", "—", "—")
    return UFS.get(uf_id, ("—", "—", "—"))


def _rotulo_meso(valor) -> str:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "—"
    texto = str(valor).strip()
    if not texto or texto.lower() in {"none", "nan"}:
        return "—"
    return texto


def enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    """Junta só o rótulo de UF. Mesorregião permanece a coluna vinda do Oracle."""
    if df is None or df.empty or "codigo_ibge" not in df.columns:
        return df
    extra = df["codigo_ibge"].map(rotulos_uf)
    out = df.copy()
    out["uf"] = extra.map(lambda x: x[0])
    out["estado"] = extra.map(lambda x: x[1])
    out["regiao"] = extra.map(lambda x: x[2])
    if "mesorregiao" not in out.columns:
        out["mesorregiao"] = None
    out["mesorregiao"] = out["mesorregiao"].map(_rotulo_meso)
    return out


def competencias_status(painel: pd.DataFrame) -> tuple[list[str], list[str], list[str], dict[str, int]]:
    if painel is None or painel.empty:
        return [], [], [], {}
    totais = painel.groupby("ano_mes")["atendimentos"].sum().sort_index()
    totais.index = totais.index.astype(str)
    meses = list(totais.index)
    mediana = float(totais.median()) if len(totais) else 0.0
    preliminares = [m for m, v in totais.items() if mediana > 0 and float(v) < 0.3 * mediana]
    completas = [m for m in meses if m not in preliminares]
    return meses, preliminares, completas, {m: int(v) for m, v in totais.items()}


def _meta_fontes_dados(meses: list[str]) -> dict[str, Any]:
    sia_de = rotulo_mes(meses[0]) if meses else ""
    sia_ate = rotulo_mes(meses[-1]) if meses else ""
    cnes_obs = ""
    cnes_em = ""
    try:
        from src.db.persistencia import conectar

        with conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT observacao, executado_em
                    FROM reabmap_ingestao_log
                    WHERE etapa = 'cnes' AND status = 'ok'
                    ORDER BY id DESC
                    FETCH FIRST 1 ROW ONLY
                    """
                )
                row = cur.fetchone()
                if row:
                    cnes_obs = str(row[0] or "")[:220]
                    if row[1] is not None:
                        cnes_em = row[1].strftime("%d/%m/%Y %H:%M")
    except Exception:
        pass
    return {
        "sia_competencia_de": sia_de,
        "sia_competencia_ate": sia_ate,
        "cnes_ingestao_em": cnes_em,
        "cnes_ingestao_obs": cnes_obs,
    }


def carregar_metricas() -> dict[str, Any]:
    metricas_p = MODELS_DIR / "metricas.json"
    if not metricas_p.exists():
        return {}
    try:
        return json.loads(metricas_p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _sincronizar_fisios_por_10k(municipios: list[dict[str, Any]]) -> None:
    """Taxa exibida = CNES÷IBGE agora; avisa se o índice gravou outro valor."""
    for m in municipios:
        try:
            fis = int(m.get("fisioterapeutas") or 0)
            pop = int(m.get("populacao") or 0)
        except (TypeError, ValueError):
            continue
        if pop <= 0:
            continue
        calc = round(fis / pop * 10000.0, 2)
        gravado = m.get("fisios_por_10k")
        if gravado is not None:
            try:
                if abs(float(gravado) - calc) > 0.15:
                    m["fisios_por_10k_indice"] = float(gravado)
            except (TypeError, ValueError):
                pass
        m["fisios_por_10k"] = calc


def _df_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    if df is None or df.empty:
        return []
    limpo = df.where(pd.notnull(df), None)
    return limpo.to_dict(orient="records")


def _ler_oracle() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    from src.db.persistencia import ler_indice, ler_painel, ler_predicoes

    indice = enriquecer(ler_indice())
    pred = enriquecer(ler_predicoes())
    painel = enriquecer(ler_painel())
    return indice, pred, painel, "oracle"


def carregar_fontes(preferir_snapshot: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    """O board lê só o Oracle. O argumento antigo de snapshot é ignorado."""
    del preferir_snapshot
    return _ler_oracle()


def montar_board(preferir_snapshot: bool = False) -> dict[str, Any]:
    indice, pred, painel, origem = carregar_fontes(preferir_snapshot=preferir_snapshot)

    n_mun_indice = int(indice["codigo_ibge"].nunique()) if not indice.empty else 0
    n_mun_sia = int(painel["codigo_ibge"].nunique()) if not painel.empty else 0
    cobertura = max(n_mun_indice, n_mun_sia)

    meses, preliminares, completas, totais_mes = competencias_status(painel)
    meses_obs_3 = completas[-3:] if completas else meses[-3:]
    obs_3 = (
        painel[painel["ano_mes"].astype(str).isin(meses_obs_3)]
        .groupby("codigo_ibge")["atendimentos"]
        .sum()
        if meses_obs_3 and not painel.empty
        else pd.Series(dtype=float)
    )

    municipios: list[dict[str, Any]] = []
    if not indice.empty:
        base = indice.copy()
        base["demanda_obs_3m"] = base["codigo_ibge"].map(obs_3).fillna(0)
        for col in ("fisioterapeutas", "populacao", "lat", "lon", "fisios_por_10k", "pct_idosos"):
            if col not in base.columns:
                base[col] = None
        municipios = _df_records(base)
        _sincronizar_fisios_por_10k(municipios)

    predicoes = _df_records(pred) if not pred.empty else []
    sia = _df_records(
        painel[["codigo_ibge", "municipio", "ano_mes", "atendimentos", "simulado"]]
        if not painel.empty
        else painel
    )

    metricas = carregar_metricas()
    modelo_raw = str(metricas.get("modelo_principal", "—"))
    if modelo_raw.strip().lower() == "lstm":
        modelo_label = "LSTM (TensorFlow)"
    elif "baseline" in modelo_raw.lower() or "ridge" in modelo_raw.lower():
        modelo_label = "Baseline Ridge"
    else:
        modelo_label = modelo_raw or "—"

    mesorregioes = sorted(
        {
            str(m.get("mesorregiao"))
            for m in municipios
            if m.get("mesorregiao") and m.get("mesorregiao") != "—"
        }
    )

    fontes = _meta_fontes_dados(meses)

    return {
        "meta": {
            "produto": "FisioMAPA",
            "uf": "PR",
            "meta_municipios": META_PR,
            "cobertura": cobertura,
            "origem": origem,
            "parcial": cobertura < META_PR,
            "meses": meses,
            "meses_rotulo": [rotulo_mes(m) for m in meses],
            "preliminares": preliminares,
            "meses_obs_3": meses_obs_3,
            "meses_obs_3_rotulo": [rotulo_mes(m) for m in meses_obs_3],
            "totais_mes": totais_mes,
            "mesorregioes": mesorregioes,
            "modelo_label": modelo_label,
            "modelo_raw": modelo_raw,
            **fontes,
        },
        "metricas": metricas,
        "municipios": municipios,
        "predicoes": predicoes,
        "sia": sia,
    }


def exportar_snapshot(destino: Path | None = None) -> Path:
    destino = destino or SNAPSHOT_PATH
    destino.parent.mkdir(parents=True, exist_ok=True)
    board = montar_board(preferir_snapshot=False)
    destino.write_text(json.dumps(board, ensure_ascii=False, default=str), encoding="utf-8")
    return destino
