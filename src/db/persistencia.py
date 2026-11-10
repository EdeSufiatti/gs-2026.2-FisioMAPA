"""Grava e lê no Oracle FIAP (tabelas REABMAP_*). Só agregados públicos."""
from __future__ import annotations

from datetime import datetime

import pandas as pd

from src.db.conexao import conectar
from src.db.criar_schema import garantir_schema


def _bool_int(valor) -> int:
    if pd.isna(valor):
        return 0
    return 1 if bool(valor) else 0


def _ler_sql(sql: str, cols: list[str]) -> pd.DataFrame:
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=cols)
    if "simulado" in df.columns and not df.empty:
        df["simulado"] = df["simulado"].astype(int).astype(bool)
    return df


def registrar_log(etapa: str, status: str, n_linhas: int | None = None, observacao: str = "") -> None:
    obs = (observacao or "")[:400]
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT reabmap_log_seq.NEXTVAL FROM dual")
            novo_id = int(cur.fetchone()[0])
            cur.execute(
                """
                INSERT INTO reabmap_ingestao_log (id, etapa, status, n_linhas, observacao)
                VALUES (:1, :2, :3, :4, :5)
                """,
                [novo_id, etapa, status, n_linhas, obs],
            )
        conn.commit()


def gravar_municipios(df: pd.DataFrame) -> int:
    """Upsert do cadastro municipal sem apagar SIA/previsão/índice."""
    garantir_schema()
    agora = datetime.now()
    sql = """
        MERGE INTO reabmap_municipio t
        USING dual
        ON (t.codigo_ibge = :codigo_ibge)
        WHEN MATCHED THEN UPDATE SET
            municipio = :municipio,
            lat = :lat,
            lon = :lon,
            populacao = :populacao,
            pct_idosos = :pct_idosos,
            fisioterapeutas = :fisioterapeutas,
            fisios_por_10k = :fisios_por_10k,
            fonte = :fonte,
            simulado = :simulado,
            atualizado_em = :atualizado_em
        WHEN NOT MATCHED THEN INSERT (
            codigo_ibge, municipio, lat, lon, populacao, pct_idosos,
            fisioterapeutas, fisios_por_10k, fonte, simulado, atualizado_em
        ) VALUES (
            :codigo_ibge, :municipio, :lat, :lon, :populacao, :pct_idosos,
            :fisioterapeutas, :fisios_por_10k, :fonte, :simulado, :atualizado_em
        )
    """
    binds = []
    for rec in df.to_dict("records"):
        binds.append({
            "codigo_ibge": int(rec["codigo_ibge"]),
            "municipio": str(rec["municipio"])[:80],
            "lat": None if pd.isna(rec.get("lat")) else float(rec["lat"]),
            "lon": None if pd.isna(rec.get("lon")) else float(rec["lon"]),
            "populacao": None if pd.isna(rec.get("populacao")) else int(rec["populacao"]),
            "pct_idosos": None if pd.isna(rec.get("pct_idosos")) else float(rec["pct_idosos"]),
            "fisioterapeutas": 0 if pd.isna(rec.get("fisioterapeutas")) else int(rec["fisioterapeutas"]),
            "fisios_por_10k": None if pd.isna(rec.get("fisios_por_10k")) else float(rec["fisios_por_10k"]),
            "fonte": str(rec.get("fonte") or "")[:240],
            "simulado": _bool_int(rec.get("simulado", False)),
            "atualizado_em": agora,
        })
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, binds)
        conn.commit()
    return len(binds)


def gravar_sia(df: pd.DataFrame) -> int:
    """Substitui a série SIA completa (recarregamento)."""
    garantir_schema()
    agora = datetime.now()
    fonte_padrao = "DATASUS SIA/SUS PAPR, SIGTAP 03.02"
    binds = []
    for rec in df.to_dict("records"):
        binds.append([
            int(rec["codigo_ibge"]),
            str(rec["ano_mes"]),
            int(rec["atendimentos"]),
            str(rec.get("fonte") or fonte_padrao)[:240],
            _bool_int(rec.get("simulado", False)),
            agora,
        ])
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM reabmap_sia_mensal")
            cur.executemany(
                """
                INSERT INTO reabmap_sia_mensal
                (codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em)
                VALUES (:1, :2, :3, :4, :5, :6)
                """,
                binds,
            )
        conn.commit()
    return len(binds)


def gravar_sia_competencia(df: pd.DataFrame, ano_mes: str) -> int:
    """Grava uma competência SIA (apaga só aquele mês). Permite ver dados no Oracle durante a ingestão."""
    garantir_schema()
    agora = datetime.now()
    fonte_padrao = "DATASUS SIA/SUS PAPR, SIGTAP 03.02"
    subset = df[df["ano_mes"].astype(str) == str(ano_mes)].copy()
    subset["codigo_ibge"] = subset["codigo_ibge"].astype(int)
    subset = subset.groupby("codigo_ibge", as_index=False)["atendimentos"].sum()
    binds = []
    for rec in subset.to_dict("records"):
        binds.append([
            int(rec["codigo_ibge"]),
            str(ano_mes),
            int(rec["atendimentos"]),
            fonte_padrao[:240],
            0,
            agora,
        ])
    with conectar() as conn:
        with conn.cursor() as cur:
            # Apaga a competência inteira (recortes parciais não deixam PK duplicada).
            cur.execute("DELETE FROM reabmap_sia_mensal WHERE ano_mes = :1", [str(ano_mes)])
            if binds:
                cur.executemany(
                    """
                    INSERT INTO reabmap_sia_mensal
                    (codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em)
                    VALUES (:1, :2, :3, :4, :5, :6)
                    """,
                    binds,
                )
        conn.commit()
    return len(binds)


def ler_municipios() -> pd.DataFrame:
    return _ler_sql(
        """
        SELECT codigo_ibge, municipio, lat, lon, populacao, pct_idosos,
               fisioterapeutas, fisios_por_10k, fonte, simulado
        FROM reabmap_municipio
        ORDER BY municipio
        """,
        [
            "codigo_ibge", "municipio", "lat", "lon", "populacao", "pct_idosos",
            "fisioterapeutas", "fisios_por_10k", "fonte", "simulado",
        ],
    )


def ler_sia() -> pd.DataFrame:
    return _ler_sql(
        """
        SELECT codigo_ibge, ano_mes, atendimentos, fonte, simulado
        FROM reabmap_sia_mensal
        ORDER BY codigo_ibge, ano_mes
        """,
        ["codigo_ibge", "ano_mes", "atendimentos", "fonte", "simulado"],
    )


def ler_painel() -> pd.DataFrame:
    return _ler_sql(
        """
        SELECT s.codigo_ibge, m.municipio, s.ano_mes, s.atendimentos,
               m.lat, m.lon, m.populacao, m.pct_idosos, m.fisioterapeutas,
               m.fisios_por_10k, s.simulado
        FROM reabmap_sia_mensal s
        JOIN reabmap_municipio m ON m.codigo_ibge = s.codigo_ibge
        ORDER BY s.codigo_ibge, s.ano_mes
        """,
        [
            "codigo_ibge", "municipio", "ano_mes", "atendimentos",
            "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas",
            "fisios_por_10k", "simulado",
        ],
    )


def contar_municipios() -> int:
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM reabmap_municipio")
            return int(cur.fetchone()[0])


def contar_sia() -> int:
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM reabmap_sia_mensal")
            return int(cur.fetchone()[0])


def ler_predicoes() -> pd.DataFrame:
    return _ler_sql(
        """
        SELECT codigo_ibge, municipio, ano_mes, previsto, previsto_baseline, simulado
        FROM reabmap_predicao
        ORDER BY codigo_ibge, ano_mes
        """,
        ["codigo_ibge", "municipio", "ano_mes", "previsto", "previsto_baseline", "simulado"],
    )


def ler_indice() -> pd.DataFrame:
    return _ler_sql(
        """
        SELECT i.codigo_ibge, i.municipio, i.demanda_3m, i.demanda_por_10k,
               i.fisios_por_10k, i.pct_idosos, i.indice_vazio, i.prioridade, i.simulado,
               m.lat, m.lon
        FROM reabmap_indice i
        LEFT JOIN reabmap_municipio m ON m.codigo_ibge = i.codigo_ibge
        ORDER BY i.indice_vazio DESC
        """,
        [
            "codigo_ibge", "municipio", "demanda_3m", "demanda_por_10k",
            "fisios_por_10k", "pct_idosos", "indice_vazio", "prioridade", "simulado",
            "lat", "lon",
        ],
    )


def gravar_predicoes(df: pd.DataFrame) -> int:
    agora = datetime.now()
    binds = []
    for rec in df.to_dict("records"):
        binds.append([
            int(rec["codigo_ibge"]),
            str(rec["municipio"])[:80],
            str(rec["ano_mes"]),
            float(rec["previsto"]),
            float(rec.get("previsto_baseline") or rec["previsto"]),
            _bool_int(rec.get("simulado", False)),
            agora,
        ])
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM reabmap_predicao")
            cur.executemany(
                """
                INSERT INTO reabmap_predicao
                (codigo_ibge, municipio, ano_mes, previsto, previsto_baseline, simulado, atualizado_em)
                VALUES (:1, :2, :3, :4, :5, :6, :7)
                """,
                binds,
            )
        conn.commit()
    return len(binds)


def gravar_indice(df: pd.DataFrame) -> int:
    agora = datetime.now()
    binds = []
    for rec in df.to_dict("records"):
        binds.append([
            int(rec["codigo_ibge"]),
            str(rec["municipio"])[:80],
            float(rec["demanda_3m"]),
            float(rec["demanda_por_10k"]),
            None if pd.isna(rec.get("fisios_por_10k")) else float(rec["fisios_por_10k"]),
            None if pd.isna(rec.get("pct_idosos")) else float(rec["pct_idosos"]),
            float(rec["indice_vazio"]),
            str(rec["prioridade"]),
            _bool_int(rec.get("simulado", False)),
            agora,
        ])
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM reabmap_indice")
            cur.executemany(
                """
                INSERT INTO reabmap_indice
                (codigo_ibge, municipio, demanda_3m, demanda_por_10k, fisios_por_10k,
                 pct_idosos, indice_vazio, prioridade, simulado, atualizado_em)
                VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10)
                """,
                binds,
            )
        conn.commit()
    return len(binds)
