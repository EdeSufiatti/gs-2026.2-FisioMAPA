# AWS: API + front · Oracle FIAP como único banco

> Integração de 11/11/2026: implantação não executada nem validada. Antes de usar
> os comandos deste documento, revisar as [pendências de segurança e AWS](docs/PENDENCIAS_SEGURANCA_AWS_INTEGRACAO.md).

**Domínio de produção:** [fisiomapa.gofisio.com.br](https://fisiomapa.gofisio.com.br) — passos DNS em [`infra/DNS_fisiomapa.gofisio.com.br.md`](infra/DNS_fisiomapa.gofisio.com.br.md). Deploy automatizado: `scripts/deploy_fisiomapa_aws.ps1` + `infra/cloudformation-apprunner.yml`.

Arquitetura alvo:

| Camada | Onde roda | Dados |
|--------|-----------|--------|
| **Oracle FIAP** | `oracle.fiap.com.br:1521/ORCL` | `REABMAP_*` (ingestão/treino na sua máquina ou Lambda pontual) |
| **API + painel** | AWS (recomendado: **App Runner** com `infra/Dockerfile`) | Só leitura Oracle + `models/metricas.json` na imagem |
| **SPA separado** (opcional) | S3 + CloudFront (`infra/cloudformation.yml`) | Estático; chama API via `VITE_API_URL` |

Não use RDS, bucket de “dados brutos” nem CSV na AWS para o board.

## 1. Orçamento

Budget **5 USD** em `us-east-1`, alerta 80%. Sem NAT Gateway, sem RDS, sem SageMaker Endpoint.

## 2. Caminho recomendado — um serviço (API + SPA)

1. Teste local com Docker (usa seu `.env` Oracle):

   ```powershell
   docker build -f infra/Dockerfile -t fisiomapa .
   docker run --rm -p 8000:8000 --env-file src/api/.env fisiomapa
   ```

   Abra http://localhost:8000 — o painel e `/api/board` vêm do mesmo host.

2. **Amazon ECR**: crie repositório `fisiomapa`, faça push da imagem.

3. **AWS Secrets Manager**: segredo `fisiomapa/oracle` com chaves `ORACLE_HOST`, `ORACLE_PORT`, `ORACLE_SERVICE`, `ORACLE_USER`, `ORACLE_PASSWORD` (valores iguais ao `.env`).

4. **App Runner** → Create service → container no ECR → porta **8000** → variáveis de ambiente referenciando o segredo (ou Runtime environment secrets).

5. **Sem VPC** no App Runner (saída direta à internet para porta **1521** da FIAP).

6. Teste: `https://<seu-app-runner>/api/health` e abra a URL raiz para o SPA.

7. **Firewall FIAP**: se a conexão Oracle falhar na AWS, a ingestão/treino continuam no PC; só a **leitura** precisa funcionar na nuvem. Se a FIAP bloquear IP da AWS, use demo com API local ou peça liberação à coordenação.

### Oracle na AWS (único banco)

- Nenhuma tabela de negócio na AWS.
- A API chama `montar_board()` → `ler_indice`, `ler_painel`, `ler_predicoes`, log CNES opcional.
- Ingestão e `python -m src.modelo.treino` **não** precisam rodar na AWS; gravam no mesmo Oracle FIAP.

## 3. Caminho alternativo — front no S3, API no App Runner

1. Build do SPA com URL da API:

   ```powershell
   cd web
   npm install
   $env:VITE_API_URL="https://SEU_APP_RUNNER.awsapprunner.com"
   npm run build
   ```

2. CloudFormation: upload `infra/cloudformation.yml` → bucket `…-site`.

3. `aws s3 sync web/dist s3://fisiomapa-pr-571375-site/ --delete`

4. CloudFront + ACM para HTTPS (domínio `gs.gofisio.com.br` se aplicável).

## 4. O que **não** fazer

- Bucket S3 como fonte do board (removido do template antigo `BucketDados`).
- Lambda de ingestão pesada + `/tmp` com 1 GB de `.dbf` sem necessidade (ingestão pode ficar no PC).
- TensorFlow na imagem da API (use `requirements-api.txt`).

## 5. Checklist entrega GS

- [ ] Oracle populado (399 × 12 SIA, índice, predição).
- [ ] App Runner (ou EC2 temporário) com imagem `infra/Dockerfile` e segredo Oracle.
- [ ] URL pública do painel + `/api/health` ok.
- [ ] Ingestão/treino documentados como processo local contra Oracle FIAP.
- [ ] Instâncias desligadas após demo / vídeo.

## 6. Resposta honesta à tutoria

“Dados e modelo no **Oracle FIAP**; na AWS rodamos **hospedagem** do FastAPI + React (App Runner e, se quiser, S3/CloudFront). Ingestão e treino LSTM rodam em Python local, gravando no mesmo Oracle.”
