"""Cria as tabelas do FisioMAPA (REABMAP_*) no schema do aluno, se ainda não existirem.

A fonte do SQL documentado é src/db/schema.sql, copiada em
scripts/oracle/01_criar_tabelas.sql para uso no SQL Developer.
"""
from __future__ import annotations

from pathlib import Path

from src.db.conexao import conectar, dsn

RAIZ = Path(__file__).resolve().parents[2]
SCHEMA = RAIZ / "src" / "db" / "schema.sql"


def _blocos(sql: str) -> list[str]:
    partes = []
    atual = []
    for linha in sql.splitlines():
        if linha.strip().startswith("--"):
            continue
        atual.append(linha)
        if linha.strip().endswith(";"):
            bloco = "\n".join(atual).strip().rstrip(";")
            if bloco:
                partes.append(bloco)
            atual = []
    resto = "\n".join(atual).strip()
    if resto:
        partes.append(resto)
    return partes


def listar_objetos(cur) -> dict[str, list[str]]:
    cur.execute(
        "SELECT table_name FROM user_tables WHERE table_name LIKE 'REABMAP_%' ORDER BY 1"
    )
    tabelas = [r[0] for r in cur.fetchall()]
    cur.execute(
        "SELECT sequence_name FROM user_sequences WHERE sequence_name LIKE 'REABMAP_%' ORDER BY 1"
    )
    sequences = [r[0] for r in cur.fetchall()]
    return {"tabelas": tabelas, "sequences": sequences}


def garantir_schema() -> dict:
    criados: list[str] = []
    with conectar() as conn:
        with conn.cursor() as cur:
            for bloco in _blocos(SCHEMA.read_text(encoding="utf-8")):
                try:
                    cur.execute(bloco)
                    criados.append(" ".join(bloco.split()[:3]))
                except Exception as exc:
                    msg = str(exc).upper()
                    if "ORA-00955" in msg or "NAME IS ALREADY USED" in msg:
                        continue
                    raise
            objetos = listar_objetos(cur)
        conn.commit()
    objetos["criados_agora"] = criados
    objetos["dsn"] = dsn()
    return objetos


if __name__ == "__main__":
    resumo = garantir_schema()
    print(f"Schema pronto em {resumo['dsn']}")
    print("Tabelas:", ", ".join(resumo["tabelas"]) or "(nenhuma)")
    print("Sequences:", ", ".join(resumo["sequences"]) or "(nenhuma)")
    print("Objetos criados nesta execução:", ", ".join(resumo["criados_agora"]) or "nenhum (já existiam)")
