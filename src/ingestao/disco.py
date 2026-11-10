"""Monitoramento e limpeza de disco para ingestão overnight."""
from __future__ import annotations

import os
import shutil
import tempfile
import time
from pathlib import Path

from src.caminhos import RAIZ

# Pausa se o livre cair abaixo deste limiar (GB). Preferência do overnight.
MIN_LIVRE_GB = float(os.getenv("INGEST_MIN_LIVRE_GB", "5"))
LOG_PADRAO = RAIZ / "logs" / "ingestao_parana_overnight.log"


def livre_gb(caminho: Path | str | None = None) -> float:
    alvo = Path(caminho) if caminho else Path(tempfile.gettempdir())
    uso = shutil.disk_usage(alvo)
    return uso.free / (1024**3)


def melhor_temp_dir() -> Path:
    """Escolhe a unidade com mais espaço livre entre C:/D: e %TEMP%."""
    candidatos: list[Path] = []
    for letra in ("D:\\", "C:\\", "E:\\"):
        p = Path(letra)
        if p.exists():
            candidatos.append(p / "ReabMapTemp")
    env_tmp = os.getenv("REABMAP_TEMP")
    if env_tmp:
        candidatos.insert(0, Path(env_tmp))
    candidatos.append(Path(tempfile.gettempdir()) / "ReabMapTemp")

    melhor: Path | None = None
    melhor_livre = -1.0
    for pasta in candidatos:
        try:
            pasta.mkdir(parents=True, exist_ok=True)
            livre = livre_gb(pasta)
            if livre > melhor_livre:
                melhor_livre = livre
                melhor = pasta
        except OSError:
            continue
    if melhor is None:
        raise RuntimeError("Não há pasta temporária utilizável para a ingestão.")
    return melhor


def limpar_lixo_reabmap(raiz_temp: Path | None = None) -> int:
    """Remove pastas/arquivos temporários órfãos (reabmap_sia_/reabmap_cnes_)."""
    apagados = 0
    bases = []
    if raiz_temp:
        bases.append(raiz_temp)
    bases.append(Path(tempfile.gettempdir()))
    for base in bases:
        if not base.exists():
            continue
        for item in base.glob("reabmap_*"):
            try:
                if item.is_dir():
                    shutil.rmtree(item, ignore_errors=True)
                else:
                    item.unlink(missing_ok=True)
                apagados += 1
            except OSError:
                pass
        for padrao in ("*.dbc", "*.dbf", "*.dbc.part"):
            for item in base.rglob(padrao):
                try:
                    item.unlink(missing_ok=True)
                    apagados += 1
                except OSError:
                    pass
    return apagados


def aguardar_espaco(
    minimo_gb: float = MIN_LIVRE_GB,
    caminho: Path | None = None,
    log_fn=None,
    max_espera_s: int = 3600,
) -> float:
    """Pausa até haver espaço livre suficiente; limpa temp a cada checagem."""
    alvo = caminho or melhor_temp_dir()
    inicio = time.time()
    while True:
        limpar_lixo_reabmap(alvo)
        livre = livre_gb(alvo)
        if livre >= minimo_gb:
            return livre
        msg = (
            f"DISCO BAIXO: {livre:.2f} GB livres em {alvo} "
            f"(mínimo {minimo_gb:.1f} GB) — pausando e limpando temp…"
        )
        if log_fn:
            log_fn(msg)
        else:
            print(msg, flush=True)
        if time.time() - inicio > max_espera_s:
            raise RuntimeError(
                f"Disco criticamente baixo ({livre:.2f} GB) após {max_espera_s}s de espera."
            )
        time.sleep(30)


def garantir_log() -> Path:
    LOG_PADRAO.parent.mkdir(parents=True, exist_ok=True)
    return LOG_PADRAO
