# FisioMAPA Web (command-center)

SPA leve em **Vite + React + Leaflet** — viewport único, sem rolagem de página, pensado para laptop (1366×768) e desktop. Consome a API FastAPI que lê o Oracle FIAP (mesmas tabelas `REABMAP_*` do dashboard Streamlit).

## Por que não Streamlit

Streamlit empurra layout vertical e reruns; encaixar um board sem scroll em várias resoluções fica frágil. Este frontend é estático e barato de publicar em **S3 + CloudFront**.

## Subir local

No projeto (raiz), com `.venv` ativo e `.env` Oracle preenchido:

```bash
# Terminal 1 — API (porta 8000)
python -m src.api.app

# Terminal 2 — frontend
cd web
npm install
npm run dev
```

Abra **http://localhost:5173** (proxy `/api` → `8000`).

Health check: http://127.0.0.1:8000/api/health  
Board JSON: http://127.0.0.1:8000/api/board

## Snapshot estático (AWS / offline)

```bash
python scripts/export_snapshot.py
```

Grava `web/public/data/snapshot.json`. O frontend usa a API se estiver no ar; se a API falhar, tenta o snapshot. Em S3 você publica só o `npm run build` (`web/dist`) + o JSON.

## Atalhos

| Tecla | Ação |
|---|---|
| `/` ou `f` | Foco na busca |
| `1` / `2` / `3` | Alterna prioridade alta / média / baixa |
| `r` | Abre/recolhe ranking |
| `Esc` | Limpa município selecionado |

## Streamlit

Continua em `src/dashboard/app.py` (porta 8501) como fallback de exploração. O board principal para demo/viewport é este SPA.
