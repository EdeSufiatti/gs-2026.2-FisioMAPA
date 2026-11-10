"""Ingestão overnight Paraná (região a região) → limpar → treino → índice.

Uso (sem prompts interativos):
    set RECORTE=regioes
    python -m src.ingestao.overnight

Log: logs/ingestao_parana_overnight.log

Não apaga REABMAP_MUNICIPIO / REABMAP_SIA_MENSAL — só completa o que falta.
Predição/índice são regenerados ao final a partir do Oracle (tabelas derivadas).
"""
from __future__ import annotations

import json
import os
import traceback
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()
# Overnight sempre cobre o PR inteiro (região a região), mesmo se .env=sudoeste.
os.environ["RECORTE"] = "regioes"

from src.ingestao import baixar
from src.ingestao.disco import garantir_log, limpar_lixo_reabmap, livre_gb, melhor_temp_dir
from src.tratamento import limpar
from src.modelo import treino
from src import indice


def _log(msg: str) -> None:
    linha = f"{datetime.now().isoformat(timespec='seconds')} | {msg}"
    print(linha, flush=True)
    path = garantir_log()
    with path.open("a", encoding="utf-8") as arq:
        arq.write(linha + "\n")


def executar() -> dict:
    temp = melhor_temp_dir()
    limpar_lixo_reabmap(temp)
    _log(
        f"=== OVERNIGHT START | RECORTE={os.getenv('RECORTE')} | "
        f"temp={temp} | disco={livre_gb(temp):.1f}GB ==="
    )
    resumo: dict = {"inicio": datetime.now().isoformat(timespec="seconds")}
    try:
        ingestao = baixar.executar()
        resumo["ingestao"] = {
            k: ingestao[k]
            for k in (
                "status",
                "recorte",
                "descricao",
                "municipios",
                "linhas_sia",
                "sia_municipios",
                "meses",
                "competencias",
                "sia_inseridas",
                "sia_comp_puladas",
            )
            if k in ingestao
        }
        _log(f"Ingestão concluída: {json.dumps(resumo['ingestao'], ensure_ascii=False)}")

        limpar_lixo_reabmap(temp)
        painel = limpar.executar()
        resumo["municipios_painel"] = int(painel["codigo_ibge"].nunique())
        resumo["meses_painel"] = int(painel["ano_mes"].nunique())
        _log(
            f"Tratamento: {resumo['municipios_painel']} mun. × "
            f"{resumo['meses_painel']} competências"
        )

        metricas = treino.executar(painel)
        resumo["metricas"] = metricas
        _log(f"Treino: {json.dumps(metricas, ensure_ascii=False, default=str)}")

        vazio = indice.executar()
        resumo["indice_linhas"] = int(len(vazio))
        _log(f"Índice: {resumo['indice_linhas']} linhas")

        resumo["status"] = "ok"
        resumo["disco_final_gb"] = round(livre_gb(temp), 2)
    except Exception as exc:
        resumo["status"] = "erro"
        resumo["erro"] = str(exc)
        _log(f"ERRO overnight: {exc}")
        _log(traceback.format_exc())
        raise
    finally:
        limpar_lixo_reabmap(temp)
        resumo["fim"] = datetime.now().isoformat(timespec="seconds")
        _log(f"=== OVERNIGHT FIM | {json.dumps(resumo, ensure_ascii=False, default=str)} ===")
    return resumo


if __name__ == "__main__":
    out = executar()
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
