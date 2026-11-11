"""Grava e lê no Oracle FIAP (tabelas REABMAP_*). Só agregados públicos."""
from __future__ import annotations

from datetime import datetime

import pandas as pd

from src.db.conexao import conectar
from src.db.criar_schema import garantir_schema
from src.db.sia_revisao import (
    ACOES_PENDENTES,
    COLUNAS_PLANO,
    COLUNAS_SIA,
    RevisaoSIAPendenteError,
    planejar_revisao_sia,
    preparar_sia_competencia,
)
from src.ingestao.sia_qualidade import validar_competencia


def _bool_int(valor) -> int:
    if pd.isna(valor):
        return 0
    return 1 if bool(valor) else 0


def _ler_sql(
    sql: str, cols: list[str], *, converter_simulado: bool = True,
) -> pd.DataFrame:
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=cols)
    if "simulado" in df.columns and not df.empty:
        if converter_simulado:
            df["simulado"] = df["simulado"].astype(int).astype(bool)
        else:
            # A auditoria precisa distinguir 0/1 de flags inválidas e nulas.
            # dtype object evita que None seja convertido em NaN pela inferência.
            indice_simulado = cols.index("simulado")
            df["simulado"] = pd.Series(
                [row[indice_simulado] for row in rows], dtype=object,
            )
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
    """Planeja todas as competências antes de inserir o lote em transação única.

    Recebe o snapshot original, inclusive linhas de qualidade ``ausente``.
    A origem e a classificação também são comparadas, sem alterar o histórico.
    """
    if df is None:
        return 0
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Dados SIA devem ser um DataFrame.")
    if df.empty:
        return 0
    if "ano_mes" not in df.columns:
        raise ValueError("Coluna SIA obrigatória ausente: ano_mes.")
    competencias = sorted({validar_competencia(am) for am in df["ano_mes"]})
    return _gravar_sia_lote(df, competencias)


def gravar_sia_competencia(df: pd.DataFrame, ano_mes: str) -> int:
    """Delega uma competência ao mesmo planejamento atômico usado em ``gravar_sia``.

    Ausências não são persistidas, mas participam da comparação com o histórico.
    Não executa DDL, UPDATE, DELETE ou soma de pares duplicados.
    """
    validar_competencia(ano_mes)
    return _gravar_sia_lote(df, [ano_mes])


def _gravar_sia_lote(df: pd.DataFrame, competencias: list[str]) -> int:
    # Valida todas as linhas antes de abrir uma conexão. Os snapshots originais
    # continuam disponíveis para que ausência não desapareça do plano de revisão.
    preparados = {am: preparar_sia_competencia(df, am) for am in competencias}
    snapshots = {am: df.loc[df["ano_mes"] == am] for am in competencias if not df.empty}
    if not any(not snapshot.empty for snapshot in snapshots.values()):
        return 0
    agora = datetime.now()
    with conectar() as conn:
        try:
            conn.autocommit = False
            with conn.cursor() as cur:
                planos = []
                for ano_mes, snapshot in snapshots.items():
                    cur.execute(
                        "SELECT codigo_ibge, ano_mes, atendimentos, fonte, simulado "
                        "FROM reabmap_sia_mensal WHERE ano_mes = :1",
                        [ano_mes],
                    )
                    existentes = pd.DataFrame(cur.fetchall(), columns=COLUNAS_SIA)
                    planos.append(planejar_revisao_sia(snapshot, existentes, ano_mes))
                plano = pd.concat(planos, ignore_index=True) if planos else pd.DataFrame(columns=COLUNAS_PLANO)
                if plano["acao"].isin(ACOES_PENDENTES).any():
                    raise RevisaoSIAPendenteError(plano)
                novos = set(zip(
                    plano.loc[plano["acao"] == "novo", "codigo_ibge"],
                    plano.loc[plano["acao"] == "novo", "ano_mes"],
                ))
                binds = [
                    [
                        int(rec["codigo_ibge"]), ano_mes, int(rec["atendimentos"]),
                        rec["fonte"], int(rec["simulado"]), agora,
                    ]
                    for ano_mes, subset in preparados.items()
                    for rec in subset.to_dict("records")
                    if (rec["codigo_ibge"], ano_mes) in novos
                ]
                # Só há escrita depois de todos os SELECTs e de todo o plano.
                if binds:
                    cur.executemany(
                        """
                        INSERT INTO reabmap_sia_mensal
                        (codigo_ibge, ano_mes, atendimentos, fonte, simulado, atualizado_em)
                        VALUES (:1, :2, :3, :4, :5, :6)
                        """,
                        binds,
                    )
            if binds:
                conn.commit()
        except Exception:
            conn.rollback()
            raise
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
    """Lê cada linha SIA, inclusive sem cadastro, preservando a flag para validar."""
    return _ler_sql(
        """
        SELECT s.codigo_ibge, m.municipio, s.ano_mes, s.atendimentos,
               m.lat, m.lon, m.populacao, m.pct_idosos, m.fisioterapeutas,
               m.fisios_por_10k, s.simulado
        FROM reabmap_sia_mensal s
        LEFT JOIN reabmap_municipio m ON m.codigo_ibge = s.codigo_ibge
        ORDER BY s.codigo_ibge, s.ano_mes
        """,
        [
            "codigo_ibge", "municipio", "ano_mes", "atendimentos",
            "lat", "lon", "populacao", "pct_idosos", "fisioterapeutas",
            "fisios_por_10k", "simulado",
        ],
        converter_simulado=False,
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
