# FisioMAPA Web (command-center)

SPA leve em **Vite + React + Leaflet** — viewport único, sem rolagem de página, pensado para laptop (1366×768) e desktop. Consome a API FastAPI que lê o Oracle FIAP (tabelas `REABMAP_*`).

## Subir local

Documentação completa na raiz: [README — Iniciar o painel FisioMAPA](../README.md#iniciar-o-painel-fisiomapa).

**Pré-requisitos:** ambiente API preparado conforme o [README, seção 9.1](../README.md#91-preparação-dos-ambientes-python-e-nodejs), configuração Oracle própria, banco carregado pela [sequência AT-07](../README.md#92-reprodução-independente-no-oracle-fiap-at-07) e Node.js/npm no PATH. A interface é este SPA + FastAPI. Não é necessário um ambiente `.venv` fornecido pelo grupo.

```powershell
# Terminal 1 — raiz do repo
python -m src.api.app

# Terminal 2 — web/ (instalação conforme o lock)
cd web
npm ci
npm run dev
```

| URL | Uso |
|---|---|
| http://127.0.0.1:5173 | Painel |
| http://127.0.0.1:8000/api/board | Board JSON |
| http://127.0.0.1:8000/api/health | Health |

Proxy do dev server: `/api` → porta **8000**.

## Exportação de snapshot (utilitário separado)

```bash
python scripts/export_snapshot.py
```

Executado da raiz, o utilitário lê Oracle e grava `web/public/data/snapshot.json`. O frontend atual chama `/api/board` e não implementa fallback automático para esse arquivo. A reprodução AT-07 usa API + Oracle; publicar somente `web/dist` e o JSON não substitui esse serviço. O utilitário não integra a sequência validada da AT-07.

## Atalhos

| Tecla | Ação |
|---|---|
| `/` ou `f` | Foco na busca |
| `1` / `2` / `3` / `4` | Alterna os filtros alta / média / baixa / sem índice |
| `r` | Abre/recolhe ranking |
| `Esc` | Limpa município selecionado quando o foco está fora de um campo de edição |

Atalhos conferidos em [App.tsx](src/App.tsx): as letras são minúsculas. Com foco em `input`, `textarea` ou `select`, os atalhos globais não atuam; `Esc` apenas retira o foco. Pelo menos um filtro de prioridade permanece ativo.
