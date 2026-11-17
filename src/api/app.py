"""API FisioMAPA — porta 8000. Lê só Oracle FIAP (tabelas REABMAP_*)."""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

from src.api.dados import montar_board
from src.api.dados import DadosBoardInvalidosError
from src.tratamento.painel import PainelInvalidoError
from src.db.conexao import categoria_falha, diagnostico_seguro

app = FastAPI(title="FisioMAPA API", version="1.0.0")
logger = logging.getLogger(__name__)

@app.get("/api/health")
def health():
    return {"ok": True, "produto": "FisioMAPA"}


@app.get("/api/board")
def board():
    """Publica apenas leituras aprovadas na validação local do painel."""
    try:
        return montar_board()
    except StarletteHTTPException:
        raise
    except (PainelInvalidoError, DadosBoardInvalidosError) as exc:
        logger.warning("evento=api_dados_bloqueados %s", diagnostico_seguro(exc))
        raise HTTPException(
            status_code=503,
            detail={
                "codigo": "dados_bloqueados",
                "mensagem": "Dados indisponíveis por inconsistências de validação.",
            },
        ) from None
    except Exception as exc:
        if categoria_falha(exc) != "inesperada":
            # conectar() já registra a falha definitiva; falhas durante SELECT
            # também precisam de registro quando não passaram por esse ponto.
            if not getattr(exc, "_fisiomapa_log_registrado", False):
                logger.error("evento=api_fonte_indisponivel %s", diagnostico_seguro(exc))
            raise HTTPException(status_code=503, detail={
                "codigo": "fonte_indisponivel",
                "mensagem": "Dados indisponíveis para leitura. Consulte a auditoria técnica.",
            }) from None
        logger.error("evento=api_erro_interno %s", diagnostico_seguro(exc))
        raise HTTPException(status_code=500, detail={
            "codigo": "erro_interno",
            "mensagem": "Não foi possível concluir a consulta. Tente novamente.",
        }) from None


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
