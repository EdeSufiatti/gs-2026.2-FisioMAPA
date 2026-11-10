# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="Logotipo da FIAP" width="300"></a>
</p>

# ReabMap PR
## Onde a fisioterapia do SUS deve faltar no Paraná

**Global Solution 2026.2 — CitizenTech · Tecnólogo em Inteligência Artificial · Turma 1TIAOA · Fase 7**

| Integrantes | Registro acadêmico | Frente |
|---|---|---|
| Edemir Sufiatti | RM571375 | Pipeline, Oracle FIAP, dashboard e publicação |
| Georgia Mendes Rocha | RM573281 | CRISP-DM, EDA e rede neural (em conjunto com Edemir) |

Tutora: Nicolly Cândida Rodrigues de Souza · Coordenador: André Godoi Chiovato

> Repositório **privado**. Compartilhar apenas com [fiap-tutoria](https://github.com/fiap-tutoria). Código congela em 17/11/2026; documentação/vídeo em 18/11; entrega em 19/11.

---

## Sumário

- [1. Problema e pergunta](#1-problema-e-pergunta)
- [2. Como rodar](#2-como-rodar)
- [3. Fontes oficiais (dados reais)](#3-fontes-oficiais-dados-reais)
- [4. Oracle FIAP](#4-oracle-fiap)
- [5. Pipeline](#5-pipeline)
- [6. Modelo e índice de vazio](#6-modelo-e-índice-de-vazio)
- [7. Dashboard](#7-dashboard)
- [8. Arquitetura](#8-arquitetura)
- [9. ODS, contrato e estrutura](#9-ods-contrato-e-estrutura)
- [10. AWS, testes, limitações e entrega](#10-aws-testes-limitações-e-entrega)

---

## 1. Problema e pergunta

A fisioterapia no SUS não está igualmente disponível no território. Municípios envelhecem em ritmos diferentes, a produção ambulatorial oscila e a oferta de profissionais não acompanha. Gestores e serviços de reabilitação precisam ver **onde o vazio deve crescer**.

> Em quais municípios do **Paraná inteiro (399)** a demanda por fisioterapia no SUS deve pressionar mais a oferta nos próximos 3 meses?

Não é prontuário. Não usa dado de paciente. Só **agregados municipais públicos**.

## 2. Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
# preencha ORACLE_USER e ORACLE_PASSWORD (RM e senha do portal FIAP)

python -m src.db.conexao
python -m src.db.criar_schema
python -m src.pipeline
streamlit run src/dashboard/app.py
```

Variáveis principais no `.env`:

| Variável | Função |
|---|---|
| `ORACLE_*` | Conexão `oracle.fiap.com.br:1521/ORCL` |
| `RECORTE` | `sudoeste` (37 mun., fase ágil) ou `parana` (399 mun., fase completa) |
| `SIA_MESES` | Competências SIA (mínimo **9** com lookback 6 + horizonte 3) |

**Estratégia em duas fases**

1. `RECORTE=sudoeste` — sobe rápido o Sudoeste Paranaense (IBGE 4107) no Oracle e valida pipeline/dashboard.
2. `RECORTE=parana` — popula o estado inteiro (deixar rodando).

O FTP do DATASUS só entrega `PAPR` estadual; filtramos os códigos IBGE do recorte depois da agregação. **Não há CSV de negócio.** Microdados `.dbc/.dbf` vão para temp e são **apagados na hora** (cada `.dbf` pode passar de 1 GB).

## 3. Fontes oficiais (dados reais)

Tudo que entra no banco é **público, documentado e real**. Não há amostra sintética no fluxo oficial.

| Fonte | Como acessamos | O que grava | Recorte |
|---|---|---|---|
| **IBGE Localidades** | API `https://servicodados.ibge.gov.br/api/v1/localidades/estados/41/municipios` | Código e nome | 399 municípios do Paraná |
| **IBGE SIDRA 6579** | API agregados IBGE | População estimada | Mesmo recorte |
| **IBGE SIDRA 9514** | API agregados IBGE (Censo 2022) | `%` com 60 anos ou mais | Mesmo recorte |
| **IBGE Malhas** | API malhas UF 41 | Centroide lat/lon | Mesmo recorte |
| **DATASUS SIA/SUS** | FTP `ftp.datasus.gov.br` → `PAPR*.dbc` | Atendimentos de fisioterapia (SIGTAP **03.02**), por município e competência | Paraná, `SIA_MESES` competências |
| **DATASUS CNES** | FTP → `PFPR*.dbc` | Contagem de fisioterapeutas (CBO família **2236**), sem nome/CPF | Paraná, competência mais recente |

Regras de interpretação (importantes na banca):

- Estado = **PR** (Paraná). Código IBGE da UF = **41**.
- Prefixo **PA** em `PAPR` = tipo *Produção Ambulatorial* do SIA; **não** é o estado do Pará.
- Coluna `simulado` no Oracle fica **0** na ingestão oficial.
- Código: `src/ingestao/http_ibge.py`, `src/ingestao/datasus_pr.py`, `src/ingestao/baixar.py`.

## 4. Oracle FIAP

Persistência única da PoC (sem RDS na AWS):

- Host: `oracle.fiap.com.br:1521/ORCL`
- Schema do aluno (credenciais só no `.env`)
- Scripts:
  - [`scripts/oracle/01_criar_tabelas.sql`](scripts/oracle/01_criar_tabelas.sql) / [`src/db/schema.sql`](src/db/schema.sql)
  - [`scripts/oracle/02_consultar_objetos.sql`](scripts/oracle/02_consultar_objetos.sql)
  - [`scripts/oracle/03_apagar_tabelas.sql`](scripts/oracle/03_apagar_tabelas.sql)

| Objeto | Conteúdo |
|---|---|
| `REABMAP_MUNICIPIO` | Cadastro IBGE + oferta CNES |
| `REABMAP_SIA_MENSAL` | Série SIA mensal (fisioterapia) |
| `REABMAP_PREDICAO` | Previsão dos 3 meses seguintes |
| `REABMAP_INDICE` | Índice de vazio e prioridade |
| `REABMAP_INGESTAO_LOG` + `REABMAP_LOG_SEQ` | Auditoria das etapas |

Criação: `python -m src.db.criar_schema`.

Para conferir no SQL Developer:

```sql
SELECT table_name, num_rows FROM user_tables WHERE table_name LIKE 'REABMAP_%';
SELECT COUNT(*) FROM reabmap_municipio;
SELECT COUNT(*) FROM reabmap_sia_mensal;
```

A ingestão SIA grava **competência a competência**: assim as tabelas deixam de ficar vazias enquanto o FTP ainda está baixando meses seguintes.

## 5. Pipeline

```bash
python -m src.pipeline
```

1. **Ingestão** — IBGE + DATASUS + CNES → `REABMAP_MUNICIPIO` / `REABMAP_SIA_MENSAL`
2. **Tratamento** — junta no Oracle (`ler_painel`), exige 399 municípios e `simulado=false`
3. **Treino** — lê o Oracle, grava `REABMAP_PREDICAO` + `models/metricas.json`
4. **Índice** — grava `REABMAP_INDICE`

## 6. Modelo e índice de vazio

- Lookback **6** meses → horizonte **3** meses (exige ≥ 9 competências SIA)
- Baseline Ridge (sempre)
- LSTM se TensorFlow estiver instalado; senão segue a baseline
- Métricas: MAE e MAPE

Índice (0–100; prioridade baixa/média/alta):

`∝ demanda prevista / 10 mil hab. − fisios / 10 mil hab. + 0,5 × % idosos`

## 7. Dashboard

```bash
streamlit run src/dashboard/app.py
```

Lê **somente** o Oracle FIAP (mapa, ranking, série e previsão dos 399 municípios).

## 8. Arquitetura

```mermaid
flowchart LR
  A[IBGE API] --> I[src/ingestao]
  B[DATASUS FTP PAPR] --> I
  C[DATASUS FTP PFPR] --> I
  I --> O[Oracle FIAP REABMAP_*]
  O --> T[tratamento]
  T --> M[treino]
  M --> O
  O --> X[índice]
  X --> O
  O --> D[dashboard Streamlit]
  D -.-> W[gs.gofisio.com.br]
```

## 9. ODS, contrato e estrutura

- **ODS 3** meta 3.8 — acesso a serviços de saúde (reabilitação)
- **ODS 10** — reduzir desigualdades territoriais
- Contrato: [`config/contrato.md`](config/contrato.md)

```text
GS-2026.2-ReabMap/
├── README.md
├── AWS_COLOCAR.md
├── requirements.txt
├── .env.example
├── scripts/oracle/
├── src/db/                 ← conexão + schema + persistência Oracle
├── src/ingestao/           ← IBGE + DATASUS + CNES oficiais
├── src/tratamento/
├── src/modelo/
├── src/dashboard/app.py
├── src/indice.py
├── src/pipeline.py
├── models/
├── notebooks/
└── tests/
```

## 10. AWS, testes, limitações e entrega

Publicação: [`AWS_COLOCAR.md`](AWS_COLOCAR.md). Banco da aplicação = Oracle FIAP (não RDS).

```bash
python -m pytest -q
```

**Limitações honestas:** FTP do DATASUS é lento (arquivos `PAPR` grandes); LSTM opcional; dupla de integrantes (regra GS pede 3–5 — confirmar com a tutoria).

**LGPD:** sem nome, CPF, prontuário ou geolocalização de pessoa. Segredos só no `.env`.

**Tutoria:** clonar → venv → `pip install -r requirements.txt` → `.env` Oracle → `python -m src.pipeline` → `streamlit run src/dashboard/app.py`.

| Versão | Data | Descrição |
|---|---|---|
| 0.2.0 | 10/11/2026 | Fontes oficiais IBGE/DATASUS/CNES, persistência só Oracle, Paraná 399 |
| 0.1.0 | 09/11/2026 | Repositório inicial |

| Artefato | Link |
|---|---|
| GitHub (privado) | a preencher |
| Vídeo (YouTube não listado) | a preencher em 18/11 |
| Demo | `gs.gofisio.com.br` |

Créditos: template FIAP (André Godoi Chiovato, CC-BY). Dados oficiais: IBGE, DATASUS e CNES.
