# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="Logotipo da FIAP" width="300"></a>
</p>

# ReabMap PR
## Onde a fisioterapia do SUS deve faltar no Paraná — e o que isso tem a ver com o território

**Global Solution 2026.2 — CitizenTech · Tecnólogo em Inteligência Artificial · Turma 1TIAOA · Fase 7**

| Integrantes | Registro acadêmico | Frente |
|---|---|---|
| Edemir Sufiatti | RM571375 | Pipeline, dashboard, publicação e apresentação do modelo |
| Georgia Mendes Rocha | RM573281 | CRISP-DM, EDA e rede neural (em conjunto com Edemir) |

Tutora: Nicolly Cândida Rodrigues de Souza · Coordenador: André Godoi Chiovato

> Este repositório é **privado**. Compartilhar apenas com a conta [fiap-tutoria](https://github.com/fiap-tutoria). O código congela no fim de 17/11/2026; 18/11 é documentação e vídeo; a entrega é 19/11.

---

## Sumário

- [1. O problema](#1-o-problema)
- [2. A pergunta da PoC](#2-a-pergunta-da-poc)
- [3. Como rodar em 3 comandos](#3-como-rodar-em-3-comandos)
- [4. O que a PoC faz e o que não faz](#4-o-que-a-poc-faz-e-o-que-não-faz)
- [5. Dados](#5-dados)
- [6. Modelo](#6-modelo)
- [7. Índice de vazio](#7-índice-de-vazio)
- [8. Arquitetura (local primeiro, AWS depois)](#8-arquitetura-local-primeiro-aws-depois)
- [9. ODS](#9-ods)
- [10. Contrato de entregas](#10-contrato-de-entregas)
- [11. Estrutura do repositório](#11-estrutura-do-repositório)
- [12. CRISP-DM](#12-crisp-dm)
- [13. Publicação em gs.gofisio.com.br](#13-publicação-em-gsgofisiocombr)
- [14. Orçamento AWS](#14-orçamento-aws)
- [15. Testes e limitações](#15-testes-e-limitações)
- [16. Vídeo e entrega](#16-vídeo-e-entrega)
- [17. Cronograma](#17-cronograma)
- [18. Segurança e LGPD](#18-segurança-e-lgpd)
- [19. Como a tutoria reproduz](#19-como-a-tutoria-reproduz)
- [20. Créditos e licença](#20-créditos-e-licença)
- [21. Histórico de lançamentos](#21-histórico-de-lançamentos)
- [22. Links da entrega](#22-links-da-entrega)

---

## 1. O problema

A fisioterapia no SUS não está igualmente disponível no território. Municípios envelhecem em ritmos diferentes, a produção ambulatorial oscila e o número de profissionais não acompanha na mesma velocidade. Quem planeja a rede — e produtos como o GoFisio, que nasce para clínicas de fisioterapia — precisa ver **onde o vazio deve crescer**, não só o volume do mês passado.

Público-alvo desta PoC: gestores municipais de saúde e quem desenha serviços de reabilitação no estado do Paraná. Não é um prontuário e não usa dado de paciente.

## 2. A pergunta da PoC

> Em quais municípios de um recorte do Paraná a demanda por fisioterapia no SUS deve pressionar mais a oferta nos próximos 3 meses?

A resposta aparece num dashboard: mapa, ranking, série histórica e previsão, com a origem e o selo **simulado** à vista.

## 3. Como rodar em 3 comandos

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m src.pipeline
streamlit run src/dashboard/app.py
```

Na primeira execução o pipeline gera um recorte de 20 municípios do Paraná e 36 meses, **já no formato** das fontes oficiais (SIA/SUS grupo 03.02, CNES e IBGE), treina o modelo e abre o índice de vazio. Os números desta demonstração são simulados de propósito, para a PoC rodar no mesmo dia em que o repositório é criado, sem depender do FTP do DATASUS.

## 4. O que a PoC faz e o que não faz

**Faz:** ingestão automatizável, tratamento, EDA, baseline, LSTM (quando o TensorFlow estiver instalado), índice de vazio, dashboard, guia de colar na AWS e publicação no domínio.

**Não faz nesta entrega:** prontuário, login, app mobile, integração transacional com o GoFisio, ingestão oficial estável do FTP DATASUS, endpoint de SageMaker ligado e IoT.

A troca da amostra pelas bases reais é um passo de evolução: os CSVs em `data/raw/` já usam o contrato de colunas.

## 5. Dados

| Fonte | O que entra | Recorte | Volume |
|---|---|---|---|
| DATASUS SIA/SUS (grupo 03.02) | Atendimentos de fisioterapia por município e mês | 20 municípios, 36 meses nesta PoC (escala natural: 399 municípios do Paraná) | ~720 linhas na amostra; ~14 mil no estado inteiro (399 municípios × 36 meses) |
| CNES | Fisioterapeutas e estabelecimento, com coordenada do município | Mesmo recorte | 20 linhas |
| IBGE | População e percentual de idosos | Mesmo recorte | 20 linhas |

Nenhum microdado de paciente. Tudo agregado. A coluna `simulado` é obrigatória. Georgia documenta origem, qualidade e limitações no notebook de EDA.

## 6. Modelo

Uma janela de 12 meses prevê os 3 meses seguintes. A **baseline** é uma regressão Ridge sobre as defasagens (sempre treina). A **LSTM** (Fase 7) entra se o TensorFlow estiver instalado; senão o pipeline não quebra e o README e o dashboard declaram a baseline. Métricas: MAE e MAPE, na última janela de cada município. Artefatos: `models/metricas.json` e `data/processed/predicoes.csv`.

## 7. Índice de vazio

Para cada município, depois da previsão:

`índice ∝ demanda prevista por 10 mil hab. − fisioterapeutas por 10 mil hab. + 0,5 × percentual de idosos`

O valor é reescalado de 0 a 100 e cortado em prioridade baixa, média e alta. A fórmula cabe numa frase do vídeo e é reproduzível em `src/indice.py`.

## 8. Arquitetura (local primeiro, AWS depois)

```mermaid
flowchart LR
  A[Fontes públicas ou amostra] --> B[src/ingestao]
  B --> C[data/raw]
  C --> D[src/tratamento]
  D --> E[data/processed]
  E --> F[src/modelo]
  F --> G[índice de vazio]
  G --> H[dashboard Streamlit]
  H -.-> I[gs.gofisio.com.br]
  B -.-> J[Lambda + EventBridge]
  E -.-> K[S3 + Athena]
```

O código Python é a fonte da verdade. O arquivo [AWS_COLOCAR.md](AWS_COLOCAR.md) é só o roteiro de copiar e colar na console (CloudFormation, S3, Lambda, EventBridge, ACM, CloudFront). Nada nesta PoC precisa de uma máquina ligada o mês todo.

## 9. ODS

- **ODS 3**, meta 3.8 — acesso a serviços de saúde de qualidade, incluindo reabilitação.
- **ODS 10** — reduzir desigualdades territoriais na oferta.

O impacto, se a ideia saísse da PoC, seria medido pela variação do índice de vazio e pela fila ambulatorial nos municípios de prioridade alta. Será detalhado no PDF.

## 10. Contrato de entregas

O detalhe está em [config/contrato.md](config/contrato.md). Resumo: Georgia lidera CRISP-DM e EDA; os dois fecham a rede neural; Edemir fecha o pipeline, o dashboard e a publicação.

## 11. Estrutura do repositório

```
GS-2026.2-ReabMap/
├── README.md                 ← único README
├── AWS_COLOCAR.md            ← só abra isto depois do pipeline local
├── requirements.txt
├── assets/logo-fiap.png
├── config/contrato.md
├── document/                 ← PDF da entrega (18/11)
├── infra/cloudformation.yml
├── notebooks/01_crisp_dm_eda.ipynb
├── src/ingestao/             ← baixar ou gerar amostra
├── src/tratamento/
├── src/modelo/
├── src/dashboard/app.py
├── src/indice.py
├── src/pipeline.py
├── data/sample/              ← recorte ilustrativo versionado
├── data/raw/                 ← gerado localmente, não versionar volume
├── data/processed/
├── models/
└── tests/
```

Padrão visual e pastas alinhados ao [template FIAP](https://github.com/agodoi/templateFiapVfinal). Não há README aninhado.

## 12. CRISP-DM

O notebook `notebooks/01_crisp_dm_eda.ipynb` já nasce com as seis fases preenchidas no enunciado. Georgia completa entendimento, preparação, visualizações e limitações até 13/11.

## 13. Publicação em gs.gofisio.com.br

O GoFisio não é o produto entregue: é o domínio que hospeda a demonstração acadêmica. Passos exatos no [AWS_COLOCAR.md](AWS_COLOCAR.md). Até o certificado sair, o Streamlit local vale para o vídeo, com a URL futura citada no README e no PDF.

## 14. Orçamento AWS

Com Free Tier, ingestão mensal, S3 e CloudFront de demo, a previsão é de **poucos dólares**, protegida por um budget de US$ 5. O que estoura conta: NAT Gateway, SageMaker Endpoint e RDS ligados. Esta PoC não usa nenhum dos três.

## 15. Testes e limitações

```bash
python -m pytest -q
```

Limitações honestas desta versão 0.1.0: recorte de 20 municípios, série simulada, LSTM opcional, ingestão oficial ainda não automatizada, dupla de integrantes (a regra da GS pede de 3 a 5 — a tutora precisa confirmar).

## 16. Vídeo e entrega

Vídeo de até 5 minutos, YouTube **não listado**. PDF único na plataforma, com RM dos integrantes, ODS, evidências, limitações e os links do vídeo e deste GitHub privado. Não enviar zip nem print de código no lugar do repositório.

## 17. Cronograma

| Quando | Quem | O quê |
|---|---|---|
| 10–11/11 | Georgia / Edemir | CRISP-DM inicial e pipeline local no ar |
| 12–13/11 | Georgia / Edemir | EDA e tratamento |
| 14–16/11 | Os dois | LSTM, baseline e métricas |
| 16–17/11 | Edemir | Dashboard, CloudFormation e (se der) o domínio |
| 17/11 à noite | Os dois | Congela o código |
| 18/11 | Os dois | README final, PDF e vídeo |
| 19/11 | — | Entrega |

## 18. Segurança e LGPD

Sem nome, prontuário, laudo ou geolocalização de pessoa. Só agregado municipal. Segredos ficam no `.env`, que não entra no git. Repositório privado, convite apenas à `fiap-tutoria`.

## 19. Como a tutoria reproduz

Clonar este repositório, criar o venv, `pip install -r requirements.txt`, `python -m src.pipeline`, `streamlit run src/dashboard/app.py`. Não é necessário ter conta AWS para corrigir a PoC. O guia da nuvem é o [AWS_COLOCAR.md](AWS_COLOCAR.md).

## 20. Créditos e licença

Estrutura e identidade visual a partir do template FIAP de André Godoi Chiovato (CC-BY). Dados oficiais, quando substituírem a amostra, permanecem de seus órgãos de origem (DATASUS, CNES, IBGE).

## 21. Histórico de lançamentos

| Versão | Data | Descrição |
|---|---|---|
| 0.1.0 | 09/11/2026 | Repositório inicial: pipeline local, amostra, baseline, dashboard, contrato e guia AWS |

## 22. Links da entrega

| Artefato | Link | Quando preencher |
|---|---|---|
| Repositório GitHub (privado) | será preenchido na Etapa de publicação | depois de criar o remoto e convidar `fiap-tutoria` |
| Vídeo (YouTube não listado) | será preenchido na Etapa de documentação | 18/11 |
| Demonstração online | `gs.gofisio.com.br` | quando o DNS e o CloudFront estiverem no ar |
