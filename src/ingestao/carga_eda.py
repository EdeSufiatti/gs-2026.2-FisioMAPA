"""Ingestão da série SIA no Oracle a partir da base canônica da EDA.

A EDA (notebook 01) e o treinamento (notebook 02) usam o CSV versionado
`data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv` (SHA-256 fixado),
extraído do TabNet SIA/SUS (DATASUS): Paraná, município de RESIDÊNCIA,
MÊS DE PROCESSAMENTO, QUANTIDADE APROVADA, subgrupo SIGTAP 0302.

Esta carga grava exatamente esses pares no REABMAP_SIA_MENSAL para que a
aplicação (API/React), o treino operacional e a EDA usem os mesmos números:

- 397 municípios × 36 competências (2023-09..2026-08) = 14.292 pares;
- 10.658 observados (soma 7.335.994) e 3.634 `sem_valor_exibido_tabnet`
  gravados como ATENDIMENTOS NULL (nunca zero);
- Flórida (4108106) e Rio Bom (4122107) não constam da extração TabNet e
  permanecem apenas no cadastro (REABMAP_MUNICIPIO), sem linhas artificiais.

`preparar_carga` é puro. `executar(persistir=True)` substitui a série SIA numa
única transação (DELETE + INSERT), apaga previsões/índice derivados da série
antiga e só confirma depois de conferir contagens e soma dentro da transação.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CSV_EDA = RAIZ / "data" / "eda" / "FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv"
SHA256_EDA = "376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1"
STATUS_OBSERVADO = "observado"
STATUS_AUSENTE = "sem_valor_exibido_tabnet"
COMPETENCIAS = tuple(str(p) for p in pd.period_range("2023-09", "2026-08", freq="M"))
ESPERADO = {
    "linhas": 14292, "municipios": 397, "competencias": 36,
    "observados": 10658, "ausentes": 3634, "soma_observada": 7335994,
}
CODIGOS_FORA_TABNET = {4108106: "Flórida", 4122107: "Rio Bom"}
FONTE = (
    "TabNet SIA/SUS DATASUS PR; residencia; mes processamento; qtd aprovada; "
    "SIGTAP 0302; CSV EDA sha256 " + SHA256_EDA[:16]
)


class CargaEDAInvalidaError(ValueError):
    """Base canônica fora do contrato; nada é gravado."""


def ler_csv_eda(caminho: Path = CSV_EDA) -> pd.DataFrame:
    dados = caminho.read_bytes()
    sha = hashlib.sha256(dados).hexdigest()
    if sha != SHA256_EDA:
        raise CargaEDAInvalidaError(f"SHA-256 do CSV da EDA divergente: {sha}")
    return pd.read_csv(
        caminho, sep=";", dtype={"codigo_ibge6": "string", "subgrupo_sigtap": "string",
                                 "municipio": "string", "mes_processamento": "string",
                                 "status_dado": "string"},
        encoding="utf-8-sig",
    )


def mapa_ibge6_para_7() -> dict[str, int]:
    """Catálogo dos 399 municípios PR (IBGE 7 dígitos) indexado pelos 6 primeiros."""
    from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO

    mapa = {str(c)[:6]: int(c) for c in MESORREGIAO_POR_CODIGO}
    if len(mapa) != len(MESORREGIAO_POR_CODIGO) or len(mapa) != 399:
        raise CargaEDAInvalidaError("Catálogo IBGE PR ambíguo ou incompleto.")
    return mapa


def preparar_carga(csv: pd.DataFrame, mapa: dict[str, int] | None = None) -> pd.DataFrame:
    """Valida o contrato da EDA e devolve as linhas no formato do Oracle."""
    mapa = mapa or mapa_ibge6_para_7()
    cols = ["codigo_ibge6", "municipio", "mes_processamento", "qtd_aprovada",
            "subgrupo_sigtap", "status_dado"]
    if list(csv.columns) != cols:
        raise CargaEDAInvalidaError("Colunas do CSV da EDA diferentes do contrato.")
    if csv.duplicated(["codigo_ibge6", "mes_processamento"]).any():
        raise CargaEDAInvalidaError("Pares município/mês duplicados.")
    if set(csv["subgrupo_sigtap"]) != {"0302"}:
        raise CargaEDAInvalidaError("Subgrupo SIGTAP diferente de 0302.")
    if set(csv["mes_processamento"]) != set(COMPETENCIAS):
        raise CargaEDAInvalidaError("Competências diferentes de 2023-09..2026-08.")
    if not set(csv["status_dado"]) <= {STATUS_OBSERVADO, STATUS_AUSENTE}:
        raise CargaEDAInvalidaError("status_dado fora do vocabulário da EDA.")
    nulo = csv["qtd_aprovada"].isna()
    if (nulo != csv["status_dado"].eq(STATUS_AUSENTE)).any():
        raise CargaEDAInvalidaError("Ausência e status_dado incoerentes.")
    qtd = pd.to_numeric(csv["qtd_aprovada"], errors="raise")
    obs = qtd[~nulo]
    if (obs < 0).any() or (obs != obs.round()).any():
        raise CargaEDAInvalidaError("Quantidade aprovada negativa ou fracionária.")
    faltam = sorted(set(csv["codigo_ibge6"]) - set(mapa))
    if faltam:
        raise CargaEDAInvalidaError(f"Códigos IBGE6 fora do catálogo PR: {faltam[:5]}")
    saida = pd.DataFrame({
        "codigo_ibge": csv["codigo_ibge6"].map(mapa).astype(int),
        "ano_mes": csv["mes_processamento"].astype(str),
        "atendimentos": [None if n else int(v) for n, v in zip(nulo, qtd)],
        "status_dado": csv["status_dado"].astype(str),
        "fonte": FONTE,
        "simulado": 0,
    })
    resumo = resumir(saida)
    divergentes = {k: (resumo[k], v) for k, v in ESPERADO.items() if resumo[k] != v}
    if divergentes:
        raise CargaEDAInvalidaError(f"Contagens fora do esperado pela EDA: {divergentes}")
    if set(saida["codigo_ibge"]) & set(CODIGOS_FORA_TABNET):
        raise CargaEDAInvalidaError("Flórida/Rio Bom não deveriam constar do CSV da EDA.")
    return saida.sort_values(["codigo_ibge", "ano_mes"]).reset_index(drop=True)


def resumir(df: pd.DataFrame) -> dict:
    obs = df["atendimentos"].dropna()
    return {
        "linhas": int(len(df)),
        "municipios": int(df["codigo_ibge"].nunique()),
        "competencias": int(df["ano_mes"].nunique()),
        "observados": int(len(obs)),
        "ausentes": int(df["atendimentos"].isna().sum()),
        "soma_observada": int(sum(int(v) for v in obs)),
    }


def comparar_com_csv(oracle: pd.DataFrame, carga: pd.DataFrame) -> dict:
    """Igualdade par a par (valor e status) entre Oracle relido e a carga do CSV."""
    a = carga.set_index(["codigo_ibge", "ano_mes"])
    b = oracle.copy()
    b["codigo_ibge"] = b["codigo_ibge"].astype(int)
    b = b.set_index(["codigo_ibge", "ano_mes"])
    chaves_iguais = set(a.index) == set(b.index)
    comum = a.index.intersection(b.index)
    va = a.loc[comum, "atendimentos"].map(lambda v: None if pd.isna(v) else int(v))
    vb = b.loc[comum, "atendimentos"].map(lambda v: None if pd.isna(v) else int(v))
    iguais_valor = int((va == vb).sum() + (va.isna() & vb.isna()).sum())
    iguais_status = int((a.loc[comum, "status_dado"] == b.loc[comum, "status_dado"]).sum())
    return {
        "chaves_iguais": bool(chaves_iguais),
        "pares_comparados": int(len(comum)),
        "pares_valor_igual": iguais_valor,
        "pares_status_igual": iguais_status,
        "igualdade_100pct": bool(chaves_iguais and iguais_valor == len(a) and iguais_status == len(a)),
        "resumo_oracle": resumir(b.reset_index()),
    }


def executar(*, persistir: bool = False) -> dict:
    carga = preparar_carga(ler_csv_eda())
    resumo = {"csv": resumir(carga), "fonte": FONTE, "persistido": False}
    if not persistir:
        return resumo
    from src.db.conexao import conectar
    from src.db.persistencia import ler_sia, registrar_log

    agora = datetime.now()
    binds = [
        [int(r.codigo_ibge), r.ano_mes, None if pd.isna(r.atendimentos) else int(r.atendimentos),
         r.status_dado, r.fonte, 0, agora]
        for r in carga.itertuples(index=False)
    ]
    with conectar() as conn:
        try:
            conn.autocommit = False
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM reabmap_municipio WHERE codigo_ibge BETWEEN 4100000 AND 4199999")
                if int(cur.fetchone()[0]) != 399:
                    raise CargaEDAInvalidaError("Cadastro PR no Oracle não tem 399 municípios.")
                apagados = {}
                for tabela in ("reabmap_predicao", "reabmap_indice", "reabmap_sia_mensal"):
                    cur.execute(f"DELETE FROM {tabela}")
                    apagados[tabela] = cur.rowcount
                cur.executemany(
                    "INSERT INTO reabmap_sia_mensal (codigo_ibge, ano_mes, atendimentos, status_dado, "
                    "fonte, simulado, atualizado_em) VALUES (:1, :2, :3, :4, :5, :6, :7)",
                    binds, batcherrors=False,
                )
                cur.execute(
                    "SELECT COUNT(*), COUNT(atendimentos), NVL(SUM(atendimentos), 0), "
                    "COUNT(DISTINCT codigo_ibge), COUNT(DISTINCT ano_mes), "
                    "SUM(CASE WHEN status_dado = 'sem_valor_exibido_tabnet' THEN 1 ELSE 0 END) "
                    "FROM reabmap_sia_mensal"
                )
                n, n_obs, soma, n_mun, n_mes, n_aus = (int(x) for x in cur.fetchone())
                conferido = {"linhas": n, "observados": n_obs, "soma_observada": soma,
                             "municipios": n_mun, "competencias": n_mes, "ausentes": n_aus}
                if conferido != {k: ESPERADO[k] for k in conferido}:
                    raise CargaEDAInvalidaError(f"Conferência pré-commit falhou: {conferido}")
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    validacao = comparar_com_csv(ler_sia(), carga)
    if not validacao["igualdade_100pct"]:
        raise CargaEDAInvalidaError(f"Releitura do Oracle diverge do CSV: {validacao}")
    registrar_log(
        "sia_eda", "ok", len(binds),
        f"recarga CSV EDA sha256={SHA256_EDA[:16]}; obs={ESPERADO['observados']} "
        f"ausentes(NULL)={ESPERADO['ausentes']} soma={ESPERADO['soma_observada']}; "
        f"apagados={apagados}; igualdade_par_a_par=100%",
    )
    resumo.update({"persistido": True, "apagados": apagados, "conferencia_pre_commit": conferido,
                   "validacao_pos_carga": validacao})
    return resumo


if __name__ == "__main__":
    import sys

    print(json.dumps(executar(persistir="--gravar" in sys.argv), ensure_ascii=False, indent=2,
                     default=str))
