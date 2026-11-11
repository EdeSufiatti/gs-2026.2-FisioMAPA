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


_MESO_OK = False


def _meso_semente(codigo: int, informado=None) -> str | None:
    """Rótulo só para gravar a coluna. O board não consulta este mapa."""
    if informado is not None and not (isinstance(informado, float) and pd.isna(informado)):
        texto = str(informado).strip()
        if texto and texto.lower() not in {"none", "nan", "—"}:
            return texto[:80]
    from src.ingestao.mesorregioes_pr_map import MESORREGIAO_POR_CODIGO

    nome = MESORREGIAO_POR_CODIGO.get(int(codigo))
    return None if not nome else str(nome)[:80]


def garantir_mesorregiao() -> int:
    """ADD MESORREGIAO se faltar e preenche só onde está NULL. Sem DELETE."""
    global _MESO_OK
    if _MESO_OK:
        return 0
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) FROM user_tab_columns
                WHERE table_name = 'REABMAP_MUNICIPIO'
                  AND column_name = 'MESORREGIAO'
                """
            )
            if int(cur.fetchone()[0]) == 0:
                cur.execute("ALTER TABLE reabmap_municipio ADD (mesorregiao VARCHAR2(80))")
                cur.execute(
                    "COMMENT ON COLUMN reabmap_municipio.mesorregiao IS "
                    "'Nome da mesorregião IBGE. Rótulo por codigo_ibge; indicadores ficam nas demais colunas.'"
                )
            cur.execute(
                """
                SELECT codigo_ibge FROM reabmap_municipio
                WHERE mesorregiao IS NULL
                  AND codigo_ibge BETWEEN 4100000 AND 4199999
                """
            )
            nulos = {int(r[0]) for r in cur.fetchall()}
            binds = []
            for codigo in sorted(nulos):
                nome = _meso_semente(codigo)
                if nome:
                    binds.append([nome, codigo])
            if binds:
                cur.executemany(
                    """
                    UPDATE reabmap_municipio
                    SET mesorregiao = :1
                    WHERE codigo_ibge = :2 AND mesorregiao IS NULL
                    """,
                    binds,
                )
        conn.commit()
    _MESO_OK = True
    return len(binds)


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
    """Upsert do cadastro municipal sem apagar SIA/previsão/índice.

    MESORREGIAO só entra se a coluna ainda estiver vazia (NVL). Não sobrescreve
    rótulo já gravado e não apaga outras linhas.
    """
    garantir_schema()
    garantir_mesorregiao()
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
            mesorregiao = NVL(t.mesorregiao, :mesorregiao),
            fonte = :fonte,
            simulado = :simulado,
            atualizado_em = :atualizado_em
        WHEN NOT MATCHED THEN INSERT (
            codigo_ibge, municipio, lat, lon, populacao, pct_idosos,
            fisioterapeutas, fisios_por_10k, mesorregiao, fonte, simulado, atualizado_em
        ) VALUES (
            :codigo_ibge, :municipio, :lat, :lon, :populacao, :pct_idosos,
            :fisioterapeutas, :fisios_por_10k, :mesorregiao, :fonte, :simulado, :atualizado_em
        )
    """
    binds = []
    for rec in df.to_dict("records"):
        codigo = int(rec["codigo_ibge"])
        binds.append({
            "codigo_ibge": codigo,
            "municipio": str(rec["municipio"])[:80],
            "lat": None if pd.isna(rec.get("lat")) else float(rec["lat"]),
            "lon": None if pd.isna(rec.get("lon")) else float(rec["lon"]),
            "populacao": None if pd.isna(rec.get("populacao")) else int(rec["populacao"]),
            "pct_idosos": None if pd.isna(rec.get("pct_idosos")) else float(rec["pct_idosos"]),
            "fisioterapeutas": 0 if pd.isna(rec.get("fisioterapeutas")) else int(rec["fisioterapeutas"]),
            "fisios_por_10k": None if pd.isna(rec.get("fisios_por_10k")) else float(rec["fisios_por_10k"]),
            "mesorregiao": _meso_semente(codigo, rec.get("mesorregiao")),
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
    """Insere competências SIA sem apagar o que já existe (encaminha para insert-only)."""
    total = 0
    if df is None or df.empty:
        return 0
    for ano_mes in sorted(df["ano_mes"].astype(str).unique()):
        total += gravar_sia_competencia(df, str(ano_mes))
    return total


def gravar_sia_competencia(df: pd.DataFrame, ano_mes: str) -> int:
    """Insere só pares (município, mês) que ainda não existem. Não apaga nem sobrescreve."""
    garantir_schema()
    agora = datetime.now()
    fonte_padrao = "DATASUS SIA/SUS PA, SIGTAP 03.02"
    subset = df[df["ano_mes"].astype(str) == str(ano_mes)].copy()
    subset["codigo_ibge"] = subset["codigo_ibge"].astype(int)
    subset = subset.groupby("codigo_ibge", as_index=False)["atendimentos"].sum()
    candidatos = []
    for rec in subset.to_dict("records"):
        candidatos.append([
            int(rec["codigo_ibge"]),
            str(ano_mes),
            int(rec["atendimentos"]),
            fonte_padrao[:240],
            0,
            agora,
        ])
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT codigo_ibge FROM reabmap_sia_mensal WHERE ano_mes = :1",
                [str(ano_mes)],
            )
            existentes = {int(r[0]) for r in cur.fetchall()}
            binds = [b for b in candidatos if b[0] not in existentes]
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
    garantir_mesorregiao()
    return _ler_sql(
        """
        SELECT codigo_ibge, municipio, lat, lon, populacao, pct_idosos,
               fisioterapeutas, fisios_por_10k, mesorregiao, fonte, simulado
        FROM reabmap_municipio
        ORDER BY municipio
        """,
        [
            "codigo_ibge", "municipio", "lat", "lon", "populacao", "pct_idosos",
            "fisioterapeutas", "fisios_por_10k", "mesorregiao", "fonte", "simulado",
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
    garantir_mesorregiao()
    return _ler_sql(
        """
        SELECT s.codigo_ibge, m.municipio, s.ano_mes, s.atendimentos,
               m.lat, m.lon, m.populacao, m.pct_idosos, m.fisioterapeutas,
               m.fisios_por_10k, m.mesorregiao, s.simulado
        FROM reabmap_sia_mensal s
        JOIN reabmap_municipio m ON m.codigo_ibge = s.codigo_ibge
        ORDER BY s.codigo_ibge, s.ano_mes
        """,
        [
            "codigo_ibge", "municipio", "ano_mes", "atendimentos",
            "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas",
            "fisios_por_10k", "mesorregiao", "simulado",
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
    garantir_mesorregiao()
    return _ler_sql(
        """
        SELECT i.codigo_ibge, i.municipio, i.demanda_3m, i.demanda_por_10k,
               i.fisios_por_10k, i.pct_idosos, i.indice_vazio, i.prioridade, i.simulado,
               m.lat, m.lon, m.populacao, m.fisioterapeutas, m.mesorregiao
        FROM reabmap_indice i
        LEFT JOIN reabmap_municipio m ON m.codigo_ibge = i.codigo_ibge
        ORDER BY i.indice_vazio DESC
        """,
        [
            "codigo_ibge", "municipio", "demanda_3m", "demanda_por_10k",
            "fisios_por_10k", "pct_idosos", "indice_vazio", "prioridade", "simulado",
            "lat", "lon", "populacao", "fisioterapeutas", "mesorregiao",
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
