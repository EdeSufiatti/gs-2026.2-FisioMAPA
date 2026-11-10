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

> Em quais municípios do **Paraná** a demanda por fisioterapia no SUS deve pressionar mais a oferta nos próximos 3 meses?

Meta da entrega: **399 municípios (UF 41)**. A PoC sobe primeiro o **Sudoeste Paranaense (37 municípios, mesorregião IBGE 4107)** e depois amplia para o estado.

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

Variáveis principais no `.env` (o arquivo `.env` **não** entra no Git):

| Variável | Função |
|---|---|
| `ORACLE_*` | Conexão `oracle.fiap.com.br:1521/ORCL` |
| `RECORTE` | `sudoeste` (padrão, 37 mun.) ou `parana` (399 mun.) |
| `SIA_MESES` | Competências SIA oficiais (mínimo **9**: com lookback 3 + horizonte 3, rende 4 janelas por município) |

**Estratégia em duas fases** (`src/ingestao/recorte.py`)

1. `RECORTE=sudoeste` — Sudoeste Paranaense (IBGE **4107**, **37** municípios): valida ingestão → Oracle → treino → dashboard.
2. `RECORTE=parana` — estado inteiro (**399**): deixar rodando (FTP lento).

O FTP do DATASUS só entrega `PAPR`/`PFPR` **estaduais**; filtramos os códigos IBGE do recorte após a agregação e gravamos **só o recorte** no Oracle.

**Não há CSV em nenhuma etapa**: ingestão, tratamento, treino, índice e dashboard leem e gravam só no Oracle FIAP. Não há fluxo de amostra sintética. Microdados `.dbc`/`.dbf` vão para `tempfile.TemporaryDirectory`, são agregados e **apagados na hora** (cada `.dbf` descompactado pode passar de 1 GB — não use cache permanente em disco).

Se a ingestão já populou o Oracle e você **não** quer baixar de novo os meses SIA:

```bash
python -m src.tratamento.limpar
python -m src.modelo.treino
python -m src.indice
```

(`python -m src.pipeline` **sempre** chama `baixar.executar()` de novo.)

## 3. Fontes oficiais (dados reais)

Tudo que entra no banco é **público, documentado e real**. Não há amostra sintética no fluxo oficial.

| Fonte | Como acessamos | O que grava | Recorte |
|---|---|---|---|
| **IBGE Localidades** | API `…/estados/41/municipios` | Código e nome | Cadastro PR (399); filtro do `RECORTE` na ingestão |
| **IBGE SIDRA 6579** | API agregados IBGE | População estimada | Idem |
| **IBGE SIDRA 9514** | API agregados IBGE (Censo 2022) | `%` com 60 anos ou mais | Idem |
| **IBGE Malhas** | API malhas UF 41 | Centroide lat/lon | Idem |
| **DATASUS SIA/SUS** | FTP `ftp.datasus.gov.br` → `PAPR*.dbc` | Atendimentos de fisioterapia (SIGTAP **03.02**), por município e competência | Filtrado ao `RECORTE`; `SIA_MESES` competências |
| **DATASUS CNES** | FTP → `PFPR*.dbc` | Contagem de fisioterapeutas (CBO família **2236**), sem nome/CPF | Filtrado ao `RECORTE`; competência mais recente |

Regras de interpretação (importantes na banca):

- Estado = **PR** (Paraná). Código IBGE da UF = **41**.
- Prefixo **PA** em `PAPR` = tipo *Produção Ambulatorial* do SIA; **não** é o estado do Pará.
- Coluna `simulado` no Oracle fica **0** na ingestão oficial (`src/tratamento` recusa linhas simuladas).
- Código: `src/ingestao/http_ibge.py`, `src/ingestao/datasus_pr.py`, `src/ingestao/baixar.py`, `src/ingestao/recorte.py`.

## 4. Oracle FIAP

Persistência **única** da PoC (sem RDS na AWS e sem CSV):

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
SELECT COUNT(DISTINCT ano_mes) FROM reabmap_sia_mensal;
```

A ingestão SIA grava **competência a competência**: as tabelas deixam de ficar vazias enquanto o FTP ainda baixa os meses seguintes. Em `RECORTE=sudoeste`, a ingestão mantém só os 37 municípios no cadastro.

## 5. Pipeline

```bash
python -m src.pipeline
```

Ordem em `src/pipeline.py`:

1. **Ingestão** (`src.ingestao.baixar`) — IBGE + DATASUS SIA (`PAPR`) + CNES (`PFPR`) → `REABMAP_MUNICIPIO` / `REABMAP_SIA_MENSAL` (recomeça a série SIA do recorte ativo).
2. **Tratamento** (`src.tratamento.limpar`) — `ler_painel` no Oracle; espera `n_municipios_esperado()` do `RECORTE` (37 ou 399); **recusa** `simulado=true`.
3. **Treino** (`src.modelo.treino`) — lê o painel **direto do Oracle** (`REABMAP_SIA_MENSAL` + `REABMAP_MUNICIPIO`, sem CSV); lookback 3 / horizonte 3; compara com média móvel; grava `REABMAP_PREDICAO` + `models/metricas.json`.
4. **Índice** (`src.indice`) — grava `REABMAP_INDICE`.

## 6. Modelo e índice de vazio

- Entrada: `ler_painel()` consulta o Oracle FIAP diretamente; nenhum arquivo intermediário
- Lookback **3** meses → horizonte **3** meses (com 9 competências, 3 janelas de treino + 1 de teste por município)
- Referência de comparação: **média móvel** dos últimos 3 meses, por MAE e MAPE
- Ridge como baseline de apoio
- LSTM só se TensorFlow estiver instalado (`requirements.txt` deixa opcional); senão segue a Ridge
- MAPE ignora meses com zero atendimentos (evita divisão por zero)
- Métricas em `models/metricas.json`, incluindo `lstm_vence_media_movel_mae`

Índice (0–100; prioridade baixa/média/alta):

`∝ demanda prevista / 10 mil hab. − fisios / 10 mil hab. + 0,5 × % idosos`

## 7. Dashboard

```bash
streamlit run src/dashboard/app.py
```

Lê **somente** o Oracle FIAP (mapa, ranking, série e previsão). Mostra quantos municípios/competências estiverem gravados — **37** na fase sudoeste ou **399** na fase Paraná. Não lê CSV local.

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
├── .env.example          ← sem senhas; copie para .env (gitignored)
├── scripts/oracle/
├── src/db/               ← conexão + schema + persistência Oracle
├── src/ingestao/         ← IBGE + DATASUS + CNES + recorte
├── src/tratamento/
├── src/modelo/
├── src/dashboard/app.py
├── src/indice.py
├── src/pipeline.py
├── models/               ← metricas.json (+ joblib leve)
├── notebooks/
├── tests/
└── assets/
```

Não existem mais `data/raw` nem `data/processed`: a PoC não gera CSV. Microdados DATASUS ficam só em pasta temporária e são apagados após a agregação.

## 10. AWS, testes, limitações e entrega

Publicação: [`AWS_COLOCAR.md`](AWS_COLOCAR.md). Banco da aplicação = Oracle FIAP (não RDS).

```bash
python -m pytest -q
```

**Limitações honestas**

- FTP do DATASUS é lento; cada `PAPR*.dbc` estadual é grande e, descompactado, o `.dbf` pode estourar disco se alguém gravar cache permanente (o código oficial usa só temp e apaga).
- `python -m src.pipeline` reinsere a ingestão inteira — após Oracle preenchido, prefira limpar + treino + índice.
- LSTM opcional (sem TensorFlow a baseline Ridge segue).
- Com só 9 competências, a avaliação usa uma janela de teste por município; mais meses (`SIA_MESES`) dão métrica mais estável.
- Dupla de integrantes (regra GS pede 3–5 — confirmar com a tutoria).

**LGPD:** sem nome, CPF, prontuário ou geolocalização de pessoa. Segredos só no `.env`.

**Tutoria:** clonar → venv → `pip install -r requirements.txt` → `.env` Oracle → `RECORTE=sudoeste` / `SIA_MESES=9` → `python -m src.pipeline` → `streamlit run src/dashboard/app.py`.

| Versão | Data | Descrição |
|---|---|---|
| 0.2.2 | 10/11/2026 | Treino lê direto do Oracle, sem CSV; comparação com média móvel; lookback 3+3 |
| 0.2.1 | 10/11/2026 | README alinhado ao recorte sudoeste→paraná, lookback 6+3 e Oracle-only |
| 0.2.0 | 10/11/2026 | Fontes oficiais IBGE/DATASUS/CNES, persistência só Oracle |
| 0.1.0 | 09/11/2026 | Repositório inicial |

| Artefato | Link |
|---|---|
| GitHub (privado) | https://github.com/EdeSufiatti/gs-2026.2-gofisio-reabMap |
| Vídeo (YouTube não listado) | a preencher em 18/11 |
| Demo | `gs.gofisio.com.br` |

Créditos: template FIAP (André Godoi Chiovato, CC-BY). Dados oficiais: IBGE, DATASUS e CNES.
