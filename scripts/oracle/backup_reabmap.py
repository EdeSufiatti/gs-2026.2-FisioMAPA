"""Backup integral das tabelas REABMAP_* (dados + DDL) antes de alterações destrutivas.

Uso: python scripts/oracle/backup_reabmap.py  -> backups/oracle_<AAAAMMDD_HHMMSS>/
Nunca imprime credenciais. Pasta backups/ é ignorada pelo Git.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from src.db.conexao import conectar  # noqa: E402


def _txt(v):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()
    return str(v)


def main() -> Path:
    destino = RAIZ / "backups" / ("oracle_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
    destino.mkdir(parents=True, exist_ok=False)
    manifesto = {"criado_em": dt.datetime.now().isoformat(), "tabelas": {}, "sequences": {}, "ddl_ok": True}
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT table_name FROM user_tables WHERE table_name LIKE 'REABMAP%' ORDER BY 1")
            tabelas = [r[0] for r in cur.fetchall()]
            cur.execute("SELECT sequence_name, last_number FROM user_sequences WHERE sequence_name LIKE 'REABMAP%'")
            manifesto["sequences"] = {r[0]: int(r[1]) for r in cur.fetchall()}
            ddls = []
            try:
                cur.execute("BEGIN DBMS_METADATA.SET_TRANSFORM_PARAM(DBMS_METADATA.SESSION_TRANSFORM,'SQLTERMINATOR',TRUE); END;")
            except Exception:
                pass
            for t in tabelas:
                cur.execute(f"SELECT COUNT(*) FROM {t}")
                n_count = int(cur.fetchone()[0])
                cur.execute(f"SELECT * FROM {t}")
                cols = [d[0] for d in cur.description]
                arq = destino / f"{t}.csv"
                n = 0
                with arq.open("w", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh, delimiter=";")
                    w.writerow(cols)
                    while True:
                        rows = cur.fetchmany(5000)
                        if not rows:
                            break
                        for r in rows:
                            w.writerow([_txt(v) for v in r])
                            n += 1
                sha = hashlib.sha256(arq.read_bytes()).hexdigest()
                manifesto["tabelas"][t] = {"count_select": n_count, "linhas_exportadas": n,
                                            "colunas": cols, "sha256": sha, "ok": n == n_count}
                try:
                    cur.execute("SELECT DBMS_METADATA.GET_DDL('TABLE', :1) FROM dual", [t])
                    ddls.append(str(cur.fetchone()[0].read()))
                    cur.execute("SELECT DBMS_METADATA.GET_DEPENDENT_DDL('COMMENT', :1) FROM dual", [t])
                    ddls.append(str(cur.fetchone()[0].read()))
                except Exception as exc:  # comentários podem não existir
                    msg = str(exc)
                    if "ORA-31608" not in msg:
                        manifesto["ddl_ok"] = False
                        manifesto.setdefault("ddl_erros", []).append(f"{t}: {msg[:120]}")
            for s in manifesto["sequences"]:
                try:
                    cur.execute("SELECT DBMS_METADATA.GET_DDL('SEQUENCE', :1) FROM dual", [s])
                    ddls.append(str(cur.fetchone()[0].read()))
                except Exception as exc:
                    manifesto["ddl_ok"] = False
                    manifesto.setdefault("ddl_erros", []).append(f"{s}: {str(exc)[:120]}")
    (destino / "ddl.sql").write_text("\n\n".join(ddls), encoding="utf-8")
    manifesto["todas_ok"] = all(v["ok"] for v in manifesto["tabelas"].values())
    (destino / "manifesto.json").write_text(json.dumps(manifesto, indent=2, ensure_ascii=False), encoding="utf-8")
    resumo = {t: v["linhas_exportadas"] for t, v in manifesto["tabelas"].items()}
    print(json.dumps({"destino": str(destino.relative_to(RAIZ)), "linhas": resumo,
                      "todas_ok": manifesto["todas_ok"], "ddl_ok": manifesto["ddl_ok"],
                      "sequences": manifesto["sequences"]}, ensure_ascii=False))
    return destino


if __name__ == "__main__":
    main()
