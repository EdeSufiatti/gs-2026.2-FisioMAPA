"""Auditoria rápida das competências SIA no Oracle (somente leitura)."""
from __future__ import annotations

import os

from src.api.dados import competencias_status, rotulo_mes
from src.caminhos import SIA_MESES
from src.db.persistencia import conectar, ler_painel, ler_predicoes


def main() -> None:
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM reabmap_sia_mensal")
            n_linhas = int(cur.fetchone()[0])
            cur.execute("SELECT COUNT(DISTINCT ano_mes) FROM reabmap_sia_mensal")
            n_meses = int(cur.fetchone()[0])
            cur.execute("SELECT COUNT(DISTINCT codigo_ibge) FROM reabmap_sia_mensal")
            n_mun = int(cur.fetchone()[0])
            cur.execute(
                """
                SELECT MIN(ano_mes), MAX(ano_mes)
                FROM reabmap_sia_mensal
                """
            )
            mn, mx = cur.fetchone()

    painel = ler_painel()
    pred = ler_predicoes()
    meses, prelim, completas, totais = competencias_status(painel)

    print(f"SIA_MESES (.env): {SIA_MESES}  (raw: {os.getenv('SIA_MESES', '') or 'default 9'})")

    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM reabmap_ingestao_log WHERE etapa='sia' AND status='ok'")
            sia_ok = int(cur.fetchone()[0])
            cur.execute("SELECT COUNT(*) FROM reabmap_ingestao_log WHERE etapa='sia' AND status='fail'")
            sia_fail = int(cur.fetchone()[0])
    print(f"Log ingestão SIA: {sia_ok} ok, {sia_fail} fail")

    print("\n=== REABMAP_SIA_MENSAL (tabela bruta) ===")
    print(f"Linhas: {n_linhas}")
    print(f"Municípios: {n_mun}")
    print(f"Competências: {n_meses}")
    print(f"Faixa SQL: {mn} … {mx}")

    print("\n=== Painel (JOIN SIA + município) ===")
    print(f"Linhas: {len(painel)}")
    if not painel.empty:
        print(f"Municípios: {painel['codigo_ibge'].nunique()}")
        print(f"Competências: {painel['ano_mes'].nunique()}")

    print("\n--- Competências no board (ordenadas) ---")
    for m in meses:
        rot = rotulo_mes(m)
        flag = " PRELIM" if m in prelim else ""
        print(f"  {m} ({rot})  total_PR={totais[m]:,}{flag}".replace(",", "."))

    print(f"\nObservado 3m (últimas 3 completas): {[rotulo_mes(x) for x in (completas[-3:] if completas else meses[-3:])]}")

    print("\n=== REABMAP_PREDICAO ===")
    if pred.empty:
        print("Vazio")
    else:
        meses_p = sorted(pred["ano_mes"].astype(str).unique())
        print(f"Linhas: {len(pred)}  municípios: {pred['codigo_ibge'].nunique()}")
        print(f"Meses previstos: {meses_p[0]} … {meses_p[-1]} ({len(meses_p)} competências)")


def auditar_log_ingestao() -> None:
  import re

  with conectar() as conn:
    with conn.cursor() as cur:
      cur.execute(
        """
        SELECT id, etapa, n_linhas, observacao, executado_em
        FROM reabmap_ingestao_log
        WHERE etapa IN ('sia', 'sia_total', 'tratamento', 'cnes', 'ibge')
        ORDER BY id
        """
      )
      rows = cur.fetchall()
      cur.execute("SELECT DISTINCT ano_mes FROM reabmap_sia_mensal ORDER BY 1")
      db_meses = [r[0] for r in cur.fetchall()]

  pat = re.compile(r"→\s*(\d{4}-\d{2})")
  por_mes: dict[str, list] = {}
  sia_total: list = []
  for id_, etapa, n, obs, em in rows:
    if etapa == "sia_total":
      sia_total.append((id_, n, obs, em))
      continue
    if etapa != "sia" or not obs:
      continue
    m = pat.search(obs)
    if m:
      mes = m.group(1)
      por_mes.setdefault(mes, []).append((id_, n, obs, em))

  print("\n=== Cruzamento LOG FTP (sia) × tabela ===")
  print("Tabela:", ", ".join(db_meses), f"({len(db_meses)} meses)")
  for mes in sorted(por_mes):
    ev = por_mes[mes]
    first, last = min(ev, key=lambda x: x[0]), max(ev, key=lambda x: x[0])
    print(
      f"  {mes}: {len(ev)} logs | 1º id={first[0]} n={first[1]} | "
      f"último id={last[0]} n={last[1]} | {last[3].strftime('%d/%m %H:%M')}"
    )
    print(f"       última obs: {last[2][:100]}")

  log_set = set(por_mes)
  db_set = set(db_meses)
  print("\nNo log, ausente na tabela:", sorted(log_set - db_set) or "—")
  print("Na tabela, sem evento sia parseável:", sorted(db_set - log_set) or "—")

  print("\n=== Resumo ingestão overnight PR (10/11 madrugada) ===")
  overnight = [r for r in rows if r[0] >= 55 and r[0] <= 78]
  for id_, etapa, n, obs, em in overnight:
    print(f"  {id_:>3} {etapa:<12} n={str(n):<4} {em.strftime('%d/%m %H:%M')}  {(obs or '')[:90]}")

  print("\n=== sia_total (Sudoeste / agregado) ===")
  for id_, n, obs, em in sia_total:
    print(f"  id={id_} n={n} {em.strftime('%d/%m %H:%M')}  {obs}")


if __name__ == "__main__":
  main()
  auditar_log_ingestao()
