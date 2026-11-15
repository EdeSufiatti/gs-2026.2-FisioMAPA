"""Evidências da dashboard (README §8.2): testes E2E com Playwright + capturas.

Pré-requisitos: API em :8000 (python -m src.api.app) e Vite em :5173 (cd web && npm run dev).
Uso:  .venv\\Scripts\\python.exe scripts/evidencias/capturar_dashboard.py [--saida PASTA]
Saída: assets/evidencias_dashboard/*.png + resultados.json (ambiente, commit, resultados).
       Com --saida, grava capturas e resultados.json em outra pasta (checagem sem
       sobrescrever as evidências versionadas do README §8.2).
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "assets" / "evidencias_dashboard"
URL = "http://127.0.0.1:5173/"
API = "http://127.0.0.1:8000/api/board"


def _cmd(*args) -> str:
    try:
        return subprocess.run(args, cwd=RAIZ, capture_output=True, text=True, timeout=20,
                              shell=(platform.system() == "Windows")).stdout.strip()
    except Exception:
        return ""


# UI-07: as barras de previsão precisam estar VISÍVEIS (não basta existirem no DOM).
# Altura mínima da barra, dentro da área rolável da série e não encoberta/cortada.
JS_PREVISAO_VISIVEL = """() => {
  const s = document.querySelector('.spark-scroll');
  const charts = document.querySelector('.series-charts');
  if (!s || !charts) return {ok: false, motivo: 'sem .spark-scroll/.series-charts'};
  const r = s.getBoundingClientRect();
  const barras = [...document.querySelectorAll('.spark-col.prev')].map(c => {
    const col = c.getBoundingClientRect();
    const bar = c.querySelector('.spark-bar').getBoundingClientRect();
    const hit = document.elementFromPoint(bar.left + bar.width / 2, bar.top + Math.min(bar.height / 2, 4));
    return {mes: c.querySelector('.spark-lbl')?.textContent, altura_px: Math.round(bar.height),
            no_viewport_da_serie: col.left >= r.left - 1 && col.right <= r.right + 1
                                  && bar.top >= r.top - 1 && bar.bottom <= r.bottom + 1,
            nao_encoberta: !!hit && hit.closest('.spark-col.prev') === c};
  });
  return {altura_faixa_graficos_px: Math.round(charts.getBoundingClientRect().height), barras};
}"""
ALTURA_MIN_BARRA_PX = 8
ALTURA_MIN_FAIXA_PX = 100


def main(argv: list[str] | None = None) -> int:
    global SAIDA
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--saida", type=Path, default=SAIDA,
                    help="pasta das capturas e do resultados.json (padrão: assets/evidencias_dashboard)")
    SAIDA = ap.parse_args(argv).saida.resolve()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resultados: list[dict] = []

    def registrar(id_, descricao, ok, observado, captura=None):
        resultados.append({"id": id_, "teste": descricao, "resultado": "ok" if ok else "falhou",
                           "observado": observado, "captura": captura})
        print(("OK  " if ok else "FALHOU ") + id_ + " — " + descricao + " :: " + str(observado))

    board = json.loads(urllib.request.urlopen(API, timeout=120).read().decode("utf-8"))
    meta, sia, muns, pred = board["meta"], board["sia"], board["municipios"], board["predicoes"]
    nulos = [s for s in sia if s["atendimentos"] is None]
    registrar("API-01", "GET /api/board responde com a série do contrato EDA",
              len(sia) == 14292 and meta["escopo"]["municipios_serie"] == 397,
              {"linhas_sia": len(sia), "municipios_serie": meta["escopo"]["municipios_serie"],
               "cadastro_pr": meta["escopo"]["municipios_cadastro_pr"],
               "fora_da_serie": [f["municipio"] for f in meta["escopo"]["fora_da_serie"]]})
    registrar("API-02", "Ausências chegam como null com status declarado (nunca zero)",
              len(nulos) == 3634 and all(s["status_dado"] == "sem_valor_exibido_tabnet" for s in nulos),
              {"nulos": len(nulos), "zeros": sum(1 for s in sia if s["atendimentos"] == 0)})
    soma = sum(s["atendimentos"] for s in sia if s["atendimentos"] is not None)
    registrar("API-03", "Soma observada idêntica à EDA (7.335.994)", soma == 7335994, {"soma": soma})
    registrar("API-04", "Ago/2026 sinalizado como competência incompleta e fora dos 3 meses",
              meta["competencia_incompleta"] == "2026-08" and meta["meses_obs_3"] == ["2026-05", "2026-06", "2026-07"],
              {"competencia_incompleta": meta["competencia_incompleta"], "meses_obs_3": meta["meses_obs_3"],
               "disponibilidade_ago": meta["disponibilidade_mes"].get("2026-08")})
    registrar("API-05", "Indicadores publicam unidade, período e fonte",
              all(i.get("unidade") and i.get("periodo") and i.get("fonte") for i in meta["indicadores"].values()),
              {k: f"{v['unidade']} | {v['periodo']}" for k, v in meta["indicadores"].items()})
    m_ac = board["metricas"]["academico"]["metricas"]
    registrar("API-06", "Métricas acadêmicas reproduzem o notebook 02",
              (m_ac["media_movel"]["mae"], m_ac["lstm"]["mae"], m_ac["ridge"]["mae"]) == (212.6, 249.14, 328.64),
              {k: (v["mae"], v["rmse"]) for k, v in m_ac.items()})
    registrar("API-07", "Previsões operacionais só para municípios elegíveis (sem imputação)",
              len(pred) == 3 * meta["escopo"]["municipios_com_previsao"],
              {"predicoes": len(pred), "municipios_com_previsao": meta["escopo"]["municipios_com_previsao"],
               "meses": meta["meses_previstos"]})

    com_lacuna_sem_indice = next(m for m in muns if m["indice_vazio"] is None and m["competencias_sem_valor"] > 3)
    com_indice = next(m for m in muns if m["indice_vazio"] is not None and m["competencias_sem_valor"] == 0
                      and (m["populacao"] or 0) > 50000)

    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pag = nav.new_page(viewport={"width": 1600, "height": 1280})
        erros_console: list[str] = []
        pag.on("console", lambda msg: erros_console.append(msg.text) if msg.type == "error" else None)
        pag.goto(URL, wait_until="networkidle", timeout=180000)
        pag.wait_for_selector(".kpis .kpi-value", timeout=180000)
        pag.wait_for_timeout(2500)
        pag.screenshot(path=str(SAIDA / "01_visao_geral.png"))
        kpis = pag.locator(".kpis .kpi").all_inner_texts()
        banners = pag.locator(".banner").all_inner_texts()
        registrar("UI-01", "Carregamento, KPIs com unidade/período e faixa de leitura (EDA, ago/2026, índice experimental)",
                  any("procedimentos aprovados" in k.lower() for k in kpis) and any("experimental" in b.lower() for b in banners)
                  and any("ago/2026" in b for b in banners),
                  {"kpis": kpis, "banners": banners}, "01_visao_geral.png")
        n_ranking = pag.locator(".rank-row").count()
        registrar("UI-02", "Ranking lista municípios do filtro (página inicial de 60)", n_ranking > 0,
                  {"linhas_ranking_visiveis": n_ranking, "total": pag.locator(".ranking-total").inner_text()})
        marcadores = pag.locator(".leaflet-interactive").count()
        registrar("UI-03", "Mapa renderiza marcadores (com e sem índice)", marcadores >= 390,
                  {"marcadores": marcadores})

        meso = sorted({m["mesorregiao"] for m in muns})[0]
        pag.select_option(".field.meso select", value=meso)
        pag.wait_for_timeout(1500)
        pag.screenshot(path=str(SAIDA / "02_filtro_mesorregiao.png"))
        esperado = sum(1 for m in muns if m["mesorregiao"] == meso)
        n_kpi = pag.locator(".kpis .kpi").first.locator(".kpi-value").inner_text()
        registrar("UI-04", f"Filtro de mesorregião ({meso}) atualiza KPIs, mapa e ranking",
                  n_kpi.strip() == str(esperado), {"kpi_municipios": n_kpi, "esperado": esperado},
                  "02_filtro_mesorregiao.png")
        pag.select_option(".field.meso select", value="")

        for p in ("alta", "media", "baixa"):
            pag.locator(f".pill.{p}").click()
            pag.wait_for_timeout(200)
        pag.wait_for_timeout(800)
        so_sem = pag.locator(".kpis .kpi").first.locator(".kpi-value").inner_text()
        pag.screenshot(path=str(SAIDA / "03_filtro_sem_indice.png"))
        n_sem = sum(1 for m in muns if m["indice_vazio"] is None)
        registrar("UI-05", "Filtro de faixa: só 'sem índice' mostra municípios sem previsão válida",
                  so_sem.strip() == str(n_sem), {"kpi_municipios": so_sem, "esperado_sem_indice": n_sem},
                  "03_filtro_sem_indice.png")
        for p in ("alta", "media", "baixa"):
            pag.locator(f".pill.{p}").click()
        pag.wait_for_timeout(500)

        pag.fill(".field.search input", com_lacuna_sem_indice["municipio"])
        pag.wait_for_timeout(800)
        pag.locator(".rank-row", has=pag.locator("strong", has_text=com_lacuna_sem_indice["municipio"])).filter(
            has_text=com_lacuna_sem_indice["mesorregiao"]).first.click()
        pag.wait_for_timeout(1500)
        pag.screenshot(path=str(SAIDA / "04_municipio_com_lacunas.png"))
        lacunas = pag.locator(".spark-col.gap").count()
        detalhe = pag.locator(".detail").inner_text() if pag.locator(".detail").count() else ""
        registrar("UI-06", f"Lacunas visíveis (s/v) e sem índice para {com_lacuna_sem_indice['municipio']}",
                  lacunas == com_lacuna_sem_indice["competencias_sem_valor"] and "Sem índice" in detalhe,
                  {"barras_lacuna": lacunas, "esperado": com_lacuna_sem_indice["competencias_sem_valor"]},
                  "04_municipio_com_lacunas.png")

        pag.fill(".field.search input", com_indice["municipio"])
        pag.wait_for_timeout(800)
        pag.locator(".rank-row", has=pag.locator("strong", has_text=com_indice["municipio"])).filter(
            has_text=com_indice["mesorregiao"]).first.click()
        pag.wait_for_timeout(1500)
        pag.screenshot(path=str(SAIDA / "05_municipio_serie_previsao.png"))
        prev = pag.locator(".spark-col.prev").count()
        incompleta = pag.locator(".spark-col.prelim").count()
        pag.locator(".series-dock").scroll_into_view_if_needed()
        vis = pag.evaluate(JS_PREVISAO_VISIVEL)
        barras_ok = [b for b in vis.get("barras", [])
                     if b["altura_px"] >= ALTURA_MIN_BARRA_PX and b["no_viewport_da_serie"] and b["nao_encoberta"]]
        registrar("UI-07", f"Série + previsão ago–out/2026 visível (não só no DOM) e ago/2026 destacado para "
                           f"{com_indice['municipio']}",
                  prev == 3 and incompleta == 1 and len(barras_ok) == 3
                  and vis.get("altura_faixa_graficos_px", 0) >= ALTURA_MIN_FAIXA_PX,
                  {"barras_previsao": prev, "barras_incompletas": incompleta,
                   "barras_previsao_visiveis": len(barras_ok), **vis},
                  "05_municipio_serie_previsao.png")
        modelos = pag.locator(".model-strip").inner_text()
        registrar("UI-08", "Faixa de modelos separa teste acadêmico e previsão operacional",
                  "teste acadêmico" in modelos.lower() and "previsão operacional" in modelos.lower()
                  and "publicado" in modelos.lower(),
                  {"texto": " ".join(modelos.split())[:600]})

        pag.locator(".leaflet-overlay-pane path.leaflet-interactive").click()
        pag.wait_for_selector(".mun-popup", timeout=10000)
        pag.wait_for_timeout(600)
        popup = pag.locator(".mun-popup").inner_text()
        cartao = popup.casefold()
        pag.locator(".map-shell").screenshot(path=str(SAIDA / "07_mapa_clique.png"))
        registrar("UI-12", f"Clique no marcador de {com_indice['municipio']} abre o cartão com os dados",
                  com_indice["municipio"].casefold() in cartao and "índice territorial" in cartao
                  and "procedimentos aprovados" in cartao,
                  {"cartao": " ".join(popup.split())[:700]}, "07_mapa_clique.png")

        pag.fill(".field.search input", "zzzz-inexistente")
        pag.wait_for_timeout(1600)
        aviso = pag.locator(".filter-empty").inner_text() if pag.locator(".filter-empty").count() else ""
        pag.screenshot(path=str(SAIDA / "06_busca_sem_resultado.png"))
        registrar("UI-09", "Busca sem resultado mostra aviso e opção de limpar filtros",
                  "Nenhum município" in aviso and "Limpar filtros" in aviso,
                  {"aviso": aviso.strip()}, "06_busca_sem_resultado.png")

        pag2 = nav.new_page(viewport={"width": 1280, "height": 800})
        pag2.route("**/api/board", lambda r: r.fulfill(status=503, content_type="application/json",
                                                         body='{"detail":{"codigo":"dados_bloqueados"}}'))
        pag2.goto(URL, wait_until="networkidle")
        pag2.wait_for_selector(".erro", timeout=60000)
        registrar("UI-10", "Erro da API (503 simulado) mostra mensagem e botão 'Tentar de novo'",
                  pag2.locator("text=Tentar de novo").count() == 1,
                  {"mensagem": pag2.locator(".erro").inner_text()})
        registrar("UI-11", "Console do navegador sem erros durante a navegação", not erros_console,
                  {"erros": erros_console[:5]})
        versao_chromium = nav.version
        nav.close()

    node = _cmd("node", "--version")
    ambiente = {
        "data_execucao": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (America/Sao_Paulo, UTC-3)",
        "sistema": f"{platform.system()} {platform.release()} ({platform.version()})",
        "python": sys.version.split()[0], "node": node,
        "navegador": f"Chromium {versao_chromium} (Playwright, headless)",
        "branch": _cmd("git", "rev-parse", "--abbrev-ref", "HEAD"),
        "commit": _cmd("git", "rev-parse", "--short", "HEAD"),
        "api": "http://127.0.0.1:8000 (FastAPI/uvicorn, Oracle FIAP)",
        "frontend": "http://127.0.0.1:5173 (Vite dev server, React)",
    }
    total_ok = sum(r["resultado"] == "ok" for r in resultados)
    saida = {"ambiente": ambiente, "resumo": {"testes": len(resultados), "ok": total_ok,
                                               "falhas": len(resultados) - total_ok},
             "resultados": resultados}
    (SAIDA / "resultados.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(saida["resumo"]))
    return 0 if total_ok == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
