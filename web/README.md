# FisioMAPA Web (command-center)

SPA leve em **Vite + React + Leaflet** — viewport único, sem rolagem de página, pensado para laptop (1366×768) e desktop. Consome a API FastAPI que lê o Oracle FIAP (tabelas `REABMAP_*`).

## Subir local

Documentação completa na raiz: [README — Iniciar o painel FisioMAPA](../README.md#iniciar-o-painel-fisiomapa).

**Pré-requisitos:** `.venv` ativo na raiz, configuração Oracle autorizada, Node.js/npm no PATH. A interface oficial é este SPA + FastAPI. O Streamlit arquivado em `src/dashboard` existe apenas para rastreabilidade e regressões do Bloco 3A.

```powershell
# Terminal 1 — raiz do repo
python -m src.api.app

# Terminal 2 — web/ (npm install só na 1ª vez)
cd web
npm install
npm run dev
```

| URL | Uso |
|---|---|
| http://127.0.0.1:5173 | Painel |
| http://127.0.0.1:8000/api/board | Board JSON |
| http://127.0.0.1:8000/api/health | Health |

Proxy do dev server: `/api` → porta **8000**.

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
