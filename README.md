# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="Logotipo da FIAP" width="300"></a>
</p>

# ReabMap PR
## Onde a fisioterapia do SUS deve faltar no Paraná

**Global Solution 2026.2 — CitizenTech · Tecnólogo em Inteligência Artificial · Turma 1TIAOA · Fase 7**

| Integrantes | Registro acadêmico | Frente |
|---|---|---|
| Edemir Sufiatti | RM571375 | Pipeline, Oracle FIAP, API/SPA e publicação |
| Georgia Mendes Rocha | RM573281 | CRISP-DM, EDA e rede neural (em conjunto com Edemir) |

Tutora: Nicolly Cândida Rodrigues de Souza · Coordenador: André Godoi Chiovato

> Repositório **privado**. Compartilhar apenas com [fiap-tutoria](https://github.com/fiap-tutoria). Código congela em 17/11/2026; documentação/vídeo em 18/11; entrega em 19/11.

---

## Sumário

- [1. Problema e pergunta](#1-problema-e-pergunta)
- [2. Como rodar](#2-como-rodar)
  - [**Iniciar o painel FisioMAPA**](#iniciar-o-painel-fisiomapa)
- [3. Fontes oficiais (dados reais)](#3-fontes-oficiais-dados-reais)
- [4. Oracle FIAP](#4-oracle-fiap)
- [5. Pipeline](#5-pipeline)
- [6. Modelo e índice de vazio](#6-modelo-e-índice-de-vazio)
- [7. Interface (FisioMAPA)](#7-interface-fisiomapa)
- [8. Arquitetura](#8-arquitetura)
- [9. ODS, contrato e estrutura](#9-ods-contrato-e-estrutura)
- [10. AWS, testes, limitações e entrega](#10-aws-testes-limitações-e-entrega)

---

## 1. Problema e pergunta

A fisioterapia no SUS não está igualmente disponível no território. Municípios envelhecem em ritmos diferentes, a produção ambulatorial oscila e a oferta de profissionais não acompanha. Gestores e serviços de reabilitação precisam ver **onde o vazio deve crescer**.

> Em quais municípios do **Paraná** a demanda por fisioterapia no SUS deve pressionar mais a oferta nos próximos 3 meses?

Meta da entrega: **399 municípios (UF 41)**. A PoC validou primeiro o **Sudoeste Paranaense (37 municípios, mesorregião IBGE 4107)** e a ingestão noturna de 10/11/2026 já cobriu o estado inteiro, com **12 competências** (setembro de 2025 a agosto de 2026).

> **Sudoeste ≠ Sudeste; 37 ≠ 42.** O FisioMAPA usa **mesorregião IBGE**: Sudoeste Paranaense = **37** mun. (código 4107); Sudeste Paranaense = **21** mun. (4109). O número **42** refere-se à **AMSOP** (associação de municípios), definição distinta — não é o recorte do FisioMAPA.

Não é prontuário. Não usa dado de paciente. Só **agregados municipais públicos**.

## 2. Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
copy src\api\.env.example src\api\.env
# ORACLE_USER e ORACLE_PASSWORD em src\api\.env (RM e senha do portal FIAP)

python -m src.db.conexao
python -m src.db.criar_schema
python -m src.pipeline   # opcional se o Oracle já estiver populado
cd web && npm install      # só na primeira vez do frontend
```

### Iniciar o painel FisioMAPA

> **Interface oficial:** SPA **FisioMAPA** ([`web/`](web/README.md)) — Vite + React + Leaflet na porta **5173**, com API FastAPI na **8000**. O Streamlit em `src/dashboard` é legado arquivado para rastreabilidade e testes do Bloco 3A; não é a interface oficial. Consulte [o registro do legado](src/dashboard/README_LEGADO.md).

> **Integração controlada de 11/11/2026:** API condicionada à validação local do painel; cobertura e procedência oficiais continuam pendentes em VAL-01. Os números históricos deste README foram recebidos da `origin/main` e não foram conferidos no Oracle nesta integração. As [decisões de conciliação](docs/INTEGRACAO_MAIN_2026-11-11.md) e as [pendências AWS/segurança](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md) devem ser revisadas antes de executar serviços ou implantação.

**Pré-requisitos antes de subir o painel**

| Item | O que fazer |
|---|---|
| Python | `.venv` ativo e `pip install -r requirements.txt` |
| Oracle | `src/api/.env` com `ORACLE_*` (copie de `src/api/.env.example`) |
| Frontend | Uma vez: `cd web && npm install` |

**Dois terminais (Windows ou qualquer SO)**

```powershell
# Terminal 1 — raiz do repositório, .venv ativo
python -m src.api.app

# Terminal 2 — web/ (npm install só na 1ª vez; senão o `vite` não existe)
cd web
npm install
npm run dev
```

**Um comando no PowerShell (Windows)** — abre a API em outra janela e sobe o Vite no terminal atual (execute na **raiz** do repo, com `.venv` já ativo; na 1ª vez do front, rode `npm install` em `web/` antes):

```powershell
Start-Process powershell -ArgumentList '-NoExit','-Command',"Set-Location '$PWD'; .\.venv\Scripts\Activate.ps1; python -m src.api.app"
cd web; if (-not (Test-Path node_modules)) { npm install }; npm run dev
```

**URLs**

| O quê | Endereço |
|---|---|
| **Painel** | http://127.0.0.1:5173 |
| **Board JSON** | http://127.0.0.1:8000/api/board |
| Health da API | http://127.0.0.1:8000/api/health |

O Vite faz proxy de `/api` → `127.0.0.1:8000`.

**Opcional — build estático + snapshot (demo offline / S3)**

```bash
python scripts/export_snapshot.py    # grava web/public/data/snapshot.json
cd web && npm run build                # saída em web/dist
```

Detalhes: [`web/README.md`](web/README.md) e [`AWS_COLOCAR.md`](AWS_COLOCAR.md).

Variáveis de ambiente (arquivos **não** entram no Git):

| Arquivo | Variáveis |
|---|---|
| `src/api/.env` | `ORACLE_*` — conexão FIAP (API, ingestão e treino via `conectar()`) |
| `.env` (raiz) | `RECORTE`, `SIA_MESES`, `INGEST_*`, `MODELS_DIR` |

| Variável (raiz) | Função |
|---|---|
| `RECORTE` | `sudoeste` (padrão no código, 37 mun.), `parana` (399 mun. numa tacada), `regioes` (Paraná mesorregião a mesorregião; o overnight força este modo) ou `brasil` (cadastro nacional) |
| `SIA_MESES` | Competências SIA oficiais. Uso atual: **12** (set/2025 a ago/2026). Mínimo **9**: com lookback 3 + horizonte 3, rende 4 janelas por município |

**Recortes** (`src/ingestao/recorte.py`)

1. `RECORTE=sudoeste` — Sudoeste Paranaense (IBGE **4107**, **37** municípios): valida ingestão → Oracle → treino → interface.
2. `RECORTE=parana` — estado inteiro (**399**) numa tacada (FTP lento).
3. `RECORTE=regioes` — Paraná inteiro, **mesorregião a mesorregião**, com o Sudoeste por último (já costuma estar no Oracle e só completa o que faltar). É o modo da ingestão noturna.
4. `RECORTE=brasil` — cadastro de todos os municípios. No Oracle há **5.571** municípios no cadastro IBGE, mas **só o Paraná tem série SIA** (399 municípios, 12 competências).

O FTP do DATASUS só entrega `PAPR`/`PFPR` **estaduais**; filtramos os códigos IBGE do recorte após a agregação e gravamos **só o recorte** no Oracle.

**Não há CSV em nenhuma etapa**: ingestão, tratamento, treino, índice e a API leem e gravam só no Oracle FIAP. Não há fluxo de amostra sintética. Microdados `.dbc`/`.dbf` vão para pasta temporária (`src/ingestao/disco.py` escolhe a unidade com mais espaço, nesta máquina `D:\ReabMapTemp`), são agregados e **apagados na hora** (cada `.dbf` descompactado pode passar de 1 GB — não use cache permanente em disco).

### Ingestão noturna (Paraná, 12 meses)

Para cobrir o estado sem apagar o que já estava no Oracle:

```bash
python -m src.ingestao.overnight
```

O módulo força `RECORTE=regioes` em processo e usa `SIA_MESES=12`. A persistência auditada valida o lote SIA inteiro antes de qualquer publicação, preserva linhas idênticas e bloqueia revisões não autorizadas, inclusive de metadados. Não exclui históricos ausentes na coleta. O overnight ainda encadeia `limpar` → `treino` → `índice`; não é um comando de auditoria e não foi executado na integração.

Logs: [`logs/ingestao_parana_overnight.log`](logs/ingestao_parana_overnight.log) e `logs/overnight_stdout.log` (arquivos `*.log` ficam no `.gitignore`).

**Execução de 10/11/2026** (horário de Brasília): início às 01:51, fim às **03:10**. Cada competência levou cerca de 6–7 minutos. Resultado no Oracle:

- 399 municípios do Paraná com 12 competências (set/2025 a ago/2026)
- 4.788 linhas em `REABMAP_SIA_MENSAL` (4.455 novas, 333 preservadas — as do Sudoeste que já existiam)
- CNES (fisioterapeutas) atualizado para os 399 municípios
- Índice recalculado: 399 linhas

Se a ingestão já populou o Oracle e você **não** quer baixar de novo os meses SIA:

```bash
python -m src.tratamento.limpar
python -m src.modelo.treino
python -m src.indice
```

(`python -m src.pipeline` chama `baixar.executar()` novamente; a seleção de competências, os limites de arquivos e a política de revisões devem ser definidos explicitamente. Reprocessamento não implica autorização para sobrescrever dados.)

## 3. Fontes oficiais (dados reais)

Tudo que entra no banco é **público, documentado e real**. Não há amostra sintética no fluxo oficial.

| Fonte | Como acessamos | O que grava | Recorte |
|---|---|---|---|
| **IBGE Localidades** | API `…/estados/41/municipios` (e malha nacional no modo `brasil`) | Código e nome | Cadastro PR (399) ou Brasil (5.571); filtro do `RECORTE` na ingestão |
| **IBGE SIDRA 6579** | API agregados IBGE | População estimada | Idem |
| **IBGE SIDRA 9514** | API agregados IBGE (Censo 2022) | `%` com 60 anos ou mais | Idem |
| **IBGE Malhas** | API malhas UF 41 | Centroide lat/lon | Idem |
| **DATASUS SIA/SUS** | FTP `ftp.datasus.gov.br` → `PAPR*.dbc` | Atendimentos de fisioterapia (SIGTAP **03.02**), por município e competência | Filtrado ao `RECORTE`; `SIA_MESES` competências (12 na carga atual, só PR) |
| **DATASUS CNES** | FTP → `PFPR*.dbc` | Contagem de fisioterapeutas (CBO família **2236**), sem nome/CPF | Filtrado ao `RECORTE`; competência mais recente |

Regras de interpretação (importantes na banca):

- Estado da série SIA atual = **PR** (Paraná). Código IBGE da UF = **41**.
- Prefixo **PA** em `PAPR` = tipo *Produção Ambulatorial* do SIA; **não** é o estado do Pará.
- Coluna `simulado` no Oracle fica **0** na ingestão oficial (`src/tratamento` recusa linhas simuladas).
- Código: `src/ingestao/http_ibge.py`, `src/ingestao/datasus_pr.py`, `src/ingestao/baixar.py`, `src/ingestao/recorte.py`, `src/ingestao/overnight.py`, `src/ingestao/disco.py`.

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
| `REABMAP_MUNICIPIO` | Cadastro IBGE + oferta CNES (5.571 municípios no cadastro; SIA e índice cobrem os 399 do PR) |
| `REABMAP_SIA_MENSAL` | Série SIA mensal (fisioterapia): 4.788 linhas (399 mun. × 12 competências) |
| `REABMAP_PREDICAO` | Previsão dos 3 meses seguintes |
| `REABMAP_INDICE` | Índice de vazio e prioridade (399 linhas, recalculado após a ingestão noturna) |
| `REABMAP_INGESTAO_LOG` + `REABMAP_LOG_SEQ` | Auditoria das etapas |

Criação: `python -m src.db.criar_schema`.

Para conferir no SQL Developer:

```sql
SELECT table_name, num_rows FROM user_tables WHERE table_name LIKE 'REABMAP_%';
SELECT COUNT(*) FROM reabmap_municipio;
SELECT COUNT(DISTINCT ano_mes) FROM reabmap_sia_mensal;
SELECT COUNT(*) FROM reabmap_sia_mensal;
```

A ingestão auditada valida todas as competências selecionadas e envia um lote único para persistência. Falhas tardias, sobreposições e revisões pendentes bloqueiam a publicação integral; registros ausentes não são inventados nem viram zero. Revisões exigem aprovação explícita e comparação com o plano preparado. Produção aprovada (`PA_QTDAPR`) e município de residência (`PA_MUNPCN`) não usam campos alternativos silenciosamente. Leituras da API não criam tabelas, adicionam colunas ou preenchem históricos. A mesorregião ausente no schema não dispara migração automática.

## 5. Pipeline

```bash
python -m src.pipeline
```

Ordem em `src/pipeline.py`:

1. **Ingestão** (`src.ingestao.baixar`) — IBGE + DATASUS SIA (`PAPR`) + CNES (`PFPR`) → `REABMAP_MUNICIPIO` / `REABMAP_SIA_MENSAL`, sob validação, controle de revisões e preservação dos históricos.
2. **Tratamento** (`src.tratamento.limpar`) — `ler_painel` no Oracle; espera `n_municipios_esperado()` do `RECORTE` (37, 399 ou 5.571); **recusa** `simulado=true`.
3. **Treino** (`src.modelo.treino`) — lê o painel **direto do Oracle** (`REABMAP_SIA_MENSAL` + `REABMAP_MUNICIPIO`, sem CSV); lookback 3 / horizonte 3; compara com média móvel; grava `REABMAP_PREDICAO` + `models/metricas.json`.
4. **Índice** (`src.indice`) — grava `REABMAP_INDICE`.

A ingestão noturna (`python -m src.ingestao.overnight`) segue a mesma cadeia depois do `baixar` em modo `regioes`: limpar → treino → índice, com log em `logs/ingestao_parana_overnight.log`.

## 6. Modelo e índice de vazio

> **Bloco 3B — correção local de metodologia temporal (11/11/2026):** a
> implementação atual reserva as últimas 3 competências exclusivamente para
> validação, ajusta scalers apenas no período de treino e **reajusta os modelos
> com todo o histórico observado** para prever os três meses seguintes.
> `src.modelo.validacao_temporal.avaliar_e_prever()` permite testes sintéticos
> sem Oracle ou escrita. **Os resultados numéricos abaixo e o arquivo
> `models/metricas.json` são anteriores a essa correção e não demonstram
> desempenho do código atualizado.** Não houve reprocessamento oficial,
> validação VAL-01 nem treino LSTM real nesta auditoria.
> Detalhes: `docs/AUDITORIA_ML_BLOCO3B.md`.

- Entrada: `ler_painel()` consulta o Oracle FIAP diretamente; nenhum arquivo intermediário
- Lookback **3** meses → horizonte **3** meses; mínimo **9 competências contínuas**. Com 36 competências são 28 janelas de treino retrospectivo por município e uma janela de avaliação (últimos 3 meses).
- Referência de comparação: **média móvel** dos últimos 3 meses, por MAE e MAPE
- Ridge como baseline de apoio
- LSTM (quando TensorFlow estiver disponível) utiliza scaler por município ajustado só no histórico de treino na avaliação; no reajuste final usa toda a série observada. Sem TensorFlow, a Ridge é declarada explicitamente como modelo principal (não é reportada como LSTM).
- MAPE ignora meses com zero atendimentos (evita divisão por zero) e **infla em municípios pequenos**; o MAE é a métrica principal para comparar os modelos
- Métricas em `models/metricas.json`, incluindo períodos efetivos de treino, teste e previsão; `lstm_vence_media_movel_mae` fica `null` quando a LSTM não é executada. O arquivo versionado ainda contém resultados antigos até novo treino autorizado.

**Correção da escala da LSTM (Sudoeste, 37 municípios):** MAE da LSTM **397,57**, contra 412,01 da média móvel e 421,32 da Ridge.

**Treino de 10/11/2026** (399 municípios do Paraná, lookback 3 / horizonte 3, dados reais do Oracle):

| Modelo | MAE | MAPE |
|---|---|---|
| Média móvel | 180,87 | 429,02 |
| Ridge | 200,46 | 837,32 |
| LSTM | 209,35 | 488,5 |

Nesta carga estadual a LSTM **não venceu** a média móvel no MAE. Próximos passos: mais histórico, features de CNES e população, e normalização por habitante.

### Índice comparativo de pressão potencial (Bloco 3C)

Implementação: [`src/indice.py`](src/indice.py) e testes sintéticos em
[`tests/test_indice_auditoria.py`](tests/test_indice_auditoria.py). A coluna
`indice_vazio` é mantida no Oracle/API/React por **compatibilidade histórica**,
mas o número **não mede clinicamente vazio assistencial, demanda reprimida nem
necessidade não atendida**. O indicador apenas ordena municípios por uma combinação
**relativa ao conjunto analisado** de produção de fisioterapia prevista, densidade
de fisioterapeutas e proporção de idosos. Produção SIA aprovada não equivale a
necessidade epidemiológica total, e baixo registro pode refletir acesso restrito.

`calcular_indice(predicoes, municipios, painel, ...)` é uma função **sem acesso ao
Oracle e sem gravações**. Antes do cálculo, exige:

- Painel SIA íntegro por município e competência (Bloco 3A), sem fabricação de
  zeros, lacunas, duplicidades ou flags simuladas.
- Cadastro municipal único, completo e consistente com o painel validado; população
  positiva, sem `clip(lower=1)`; taxa CNES por 10 mil coerente.
- Exatamente **três previsões consecutivas, posteriores à última competência SIA**,
  por município. Valores negativos, nulos ou infinitos, períodos históricos,
  duplicações, ausências e municípios fora do escopo bloqueiam o índice.
- Cobertura da referência territorial/temporal informada. A contagem mínima de
  399 municípios, isoladamente, **não autentica** o catálogo oficial do Paraná.

Após validar as entradas, o cálculo preserva os campos existentes do contrato:

1. `demanda_3m = previsto_mês_1 + previsto_mês_2 + previsto_mês_3` (volume
   **previsto de produção**, não demanda clínica não atendida).
2. `demanda_por_10k = demanda_3m / populacao × 10.000`.
3. `bruto = z(demanda_por_10k) − z(fisios_por_10k) + 0,5 × z(pct_idosos)`.
   Cada `z` usa média e desvio populacional (`ddof=0`) dos municípios da rodada;
   o atributo `pct_idosos` permanece proporção de **0 a 1**, não porcentagem.
4. Min–max do escore `bruto` para a faixa de **0 a 100**, com arredondamento
   de 1 casa. Se todos os escores forem idênticos, retorna **50** para todos.
5. Faixas operacionais: **baixa** até 33,0; **média** acima de 33,0 até 66,0;
   **alta** acima de 66,0. Os limiares são convenções analíticas, não regras
   clínicas de regulação do SUS.

A ordenação é **relativa à rodada** e pode variar quando mudam os municípios,
o cadastro ou os modelos, mesmo sem mudança clínica real. A função registra
metadados de auditoria na saída em memória; o esquema Oracle atual ainda não
versiona os insumos nem o período do índice. Os registros de `REABMAP_INDICE`
são gravados por `executar()` **somente após** o cálculo/validação; essa chamada,
assim como `python -m src.indice` ou `python -m src.pipeline`, **faz escrita no
Oracle**. Não executar como teste local. Para teste seguro usar três DataFrames
sintéticos injetados e `persistir=False`.

**Risco residual importante:** a API `/api/board` ainda lê o índice e as previsões
como tabelas independentes. Sem metadados/versionamento persistidos, não é
possível comprovar que um índice armazenado foi gerado da mesma rodada das
previsões exibidas. Uma validação real de atualidade e uma publicação atômica
continuam pendentes; consultar [`docs/AUDITORIA_INDICE_BLOCO3C.md`](docs/AUDITORIA_INDICE_BLOCO3C.md).

## 7. Interface (FisioMAPA)

Para subir localmente: [**Iniciar o painel FisioMAPA**](#iniciar-o-painel-fisiomapa) (seção 2).

A API lê **somente** o Oracle FIAP (mapa, ranking, série e previsão). Mostra os municípios do filtro ativo — hoje a série SIA cobre os **399** do Paraná. Não lê CSV local. Detalhes do board: [`web/README.md`](web/README.md).

O que o painel traz:

- Filtros de **Região**, **Estado** e **Cidade** (a visualização e o mapa acompanham a seleção)
- Competências com **nome do mês** (ex.: jan/2026), não só o código `YYYY-MM`
- Mês com total abaixo de 30% da mediana marcado como **preliminar** (em 10/11/2026, **ago/2026**, por defasagem de publicação no DATASUS)
- A demanda observada usa as últimas competências numericamente validadas; volume baixo ou presença dos 399 municípios não comprovam completude oficial. A API publica diagnóstico separado e não classifica competências por uma heurística de volume.
- **MAE** da LSTM como métrica principal (o MAPE aparece só como apoio, porque sobe em municípios pequenos)
- Nota sobre **fisioterapeutas por 10 mil habitantes**: a [Portaria GM/MS 1.631/2015](https://bvsms.saude.gov.br/bvs/saudelegis/gm/2015/prt1631_01_10_2015.html) traz parâmetros indicativos do SUS, **sem** uma razão obrigatória de estoque; o [COFFITO (2015)](https://www.coffito.gov.br/nsite/?p=2602) citou a OMS com 1 fisioterapeuta para cada 1.000 habitantes (10 por 10 mil); a [Fisioterapia em Movimento (2022)](https://www.scielo.br/j/fm/a/nxfcXvVx4bHTsh8vkB3fJkB/?lang=pt) cita 1 para cada 1.500 habitantes (cerca de 6,7 por 10 mil); a OMS, em documento de 2018 sobre reabilitação, afirma que **não há um mínimo universalmente acordado**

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
  O --> A2[src/api FastAPI :8000]
  A2 --> W[web SPA :5173 / S3]
  W -.-> G[gs.gofisio.com.br]
```

A ingestão noturna (`src.ingestao.overnight`) entra no mesmo fluxo, em modo `regioes`, e dispara tratamento, treino e índice ao final.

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
├── src/ingestao/         ← IBGE + DATASUS + CNES + recorte + overnight + disco
├── src/tratamento/
├── src/modelo/
├── src/api/               ← FastAPI (board JSON)
├── src/indice.py
├── web/                   ← Vite + React + Leaflet
├── src/pipeline.py
├── models/               ← metricas.json (+ joblib leve)
├── notebooks/
├── tests/
├── logs/                 ← ingestão noturna (*.log no .gitignore)
└── assets/
```

Não existem mais `data/raw` nem `data/processed`: a PoC não gera CSV. Microdados DATASUS ficam só em pasta temporária (`D:\ReabMapTemp` nesta execução) e são apagados após a agregação.

## 10. AWS, testes, limitações e entrega

Publicação: [`AWS_COLOCAR.md`](AWS_COLOCAR.md). Banco da aplicação = Oracle FIAP (não RDS).

```bash
python -m unittest discover -s tests -p 'test_painel*.py' -v
python -m unittest discover -s tests -p 'test_sia*.py' -v
python -m unittest discover -s tests -p 'test_cnes*.py' -v
```

**Limitações honestas**

- FTP do DATASUS é lento; cada `PAPR*.dbc` estadual é grande e, descompactado, o `.dbf` pode estourar disco se alguém gravar cache permanente (o código oficial usa só temp e apaga).
- `python -m src.pipeline` reinsere a ingestão, mas sem apagar o que já está no Oracle — após o banco preenchido, prefira limpar + treino + índice, ou o overnight quando for completar meses/regiões.
- LSTM opcional (sem TensorFlow a baseline Ridge segue). Na carga estadual de 10/11/2026 a LSTM não superou a média móvel no MAE.
- Competências recentes podem ser revisadas ou incompletas; essa condição exige evidência da fonte. O painel não a deduz apenas do volume. A capacidade local de 36 meses não comprova a disponibilidade de 36 meses oficiais.
- Dupla de integrantes (regra GS pede 3–5 — confirmar com a tutoria).

**LGPD:** sem nome, CPF, prontuário ou geolocalização de pessoa. Segredos só no `.env`.

**Tutoria:** clonar → venv → `pip install -r requirements.txt` → `.env` Oracle → `cd web && npm install` → `RECORTE=parana` / `SIA_MESES=12` → `python -m src.pipeline` (ou `python -m src.ingestao.overnight` para o estado região a região, sem apagar o que já existe) → `python -m src.api.app` + `cd web && npm run dev` (API **8000**, SPA **5173**).

| Versão | Data | Descrição |
|---|---|---|
| 0.2.3 | 10/11/2026 | Ingestão noturna de 12 meses nos 399 mun. do PR; métricas LSTM/média móvel; dashboard com filtros, competências nomeadas e mês preliminar |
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
