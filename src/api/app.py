"""API ReabMap — porta 8000. Lê só Oracle FIAP (tabelas REABMAP_*)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.api.dados import montar_board

app = FastAPI(title="FisioMAPA API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_cache: dict | None = None


@app.get("/api/health")
def health():
    return {"ok": True, "produto": "FisioMAPA"}


@app.get("/api/board")
def board(refresh: bool = Query(False)):
    """Payload do command-center. Fatos e mesorregião vêm do Oracle."""
    global _cache
    if refresh or _cache is None:
        try:
            _cache = montar_board()
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Falha ao ler Oracle: {exc}") from exc
    return _cache


def _montar_spa() -> None:
    """SPA em WEB_DIST (imagem Docker / App Runner). Rotas /api têm prioridade."""
    dist = os.getenv("WEB_DIST", "").strip()
    if not dist:
        return
    pasta = Path(dist)
    if not (pasta.is_dir() and (pasta / "index.html").is_file()):
        return
    app.mount("/", StaticFiles(directory=str(pasta), html=True), name="spa")


_montar_spa()


def main() -> None:
    import uvicorn

    uvicorn.run("src.api.app:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
