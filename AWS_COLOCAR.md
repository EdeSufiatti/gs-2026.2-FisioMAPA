# Como colar esta PoC na AWS

Tudo já roda localmente em Python. Só siga este arquivo depois de `python -m src.pipeline` e do dashboard funcionarem na sua máquina. Não deixe instâncias ligadas. Região sugerida: `us-east-1`.

## 1. Orçamento (faça primeiro)

1. Abra **AWS Billing → Budgets → Create budget**.
2. Tipo **Cost budget**, valor **5 USD**, alerta em 80% para o seu e-mail.
3. Isto evita surpresa. Não use NAT Gateway, SageMaker Endpoint nem RDS: o banco da aplicação é o **Oracle FIAP** (`oracle.fiap.com.br:1521/ORCL`), que já é gratuito para aluno.

## 2. Bucket e site (CloudFormation)

1. Abra **CloudFormation → Create stack → With new resources**.
2. Upload do arquivo `infra/cloudformation.yml`.
3. Em `NomeBucket`, troque `SEU_RM` (ex.: `reabmap-pr-571375`).
4. Envie a pilha e anote os dois buckets da aba Outputs.

## 3. Subir o modelo

Os dados ficam só no Oracle FIAP (tabelas `REABMAP_*`); não há CSV para enviar. No terminal local, com a AWS CLI já autenticada, suba apenas as métricas do modelo:

```bash
aws s3 cp models/metricas.json s3://reabmap-pr-SEU_RM/models/metricas.json
```

## 4. Lambda de ingestão (equivalente a `src/ingestao/baixar.py`)

1. Crie uma função Lambda **Python 3.12**, 256 MB, timeout 2 minutos, sem VPC (VPC cobra NAT).
2. Cole o conteúdo de `src/ingestao/baixar.py` (microdados em `/tmp`; o resultado vai para o Oracle FIAP).
3. Variáveis: `S3_BUCKET=reabmap-pr-SEU_RM` e as mesmas `ORACLE_*` do `.env` (prefira o AWS Secrets Manager; a ingestão oficial grava no Oracle FIAP, não em CSV).
4. No **EventBridge**, crie uma regra `cron(0 11 1 * ? *)` (dia 1 de cada mês, 11:00 UTC) apontando para a Lambda.
5. Tratamento, treino e índice leem direto do Oracle; rode-os em sequência depois da ingestão.

O treino **não** fica em endpoint. Rode `python -m src.modelo.treino` na sua máquina (ou num job único e desligado): ele lê do Oracle e grava as previsões em `REABMAP_PREDICAO`.

## 5. Dashboard no domínio `gs.gofisio.com.br`

Dois caminhos, do mais barato ao mais fiel:

**A. Estático (recomendado na entrega):** build do SPA em `web/` (`npm run build`) + `python scripts/export_snapshot.py` (grava `web/public/data/snapshot.json`). Publique o conteúdo de `web/dist` no bucket `…-site`. Sem servidor Python na AWS. Crie certificado **ACM** em `us-east-1` para `gs.gofisio.com.br`, **CloudFront** na origem do bucket e CNAME no DNS. ACM e o tráfego de demo cabem no Free Tier.

**B. App ao vivo (demo local/Oracle):** API `python -m src.api.app` + `cd web && npm run dev` (ou um `t3.micro` Free Tier com a API, **desligado depois do vídeo**). Streamlit na 8501 é só fallback. Não deixe instância ligada até 19/11.


## 5.1. Publicar usando o Oracle FIAP

A ingestão e o consumo usam o banco de aluno, não um RDS na AWS. A Lambda (ou o job na sua máquina) grava em `REABMAP_MUNICIPIO` e `REABMAP_SIA_MENSAL`; o dashboard lê essas tabelas e também `REABMAP_PREDICAO` e `REABMAP_INDICE`.

1. Coloque `ORACLE_HOST`, `ORACLE_PORT`, `ORACLE_SERVICE`, `ORACLE_USER` e `ORACLE_PASSWORD` no Secrets Manager ou nas variáveis da função/instância.
2. A função precisa de saída à internet na porta 1521 até `oracle.fiap.com.br`. Sem VPC (sem NAT).
3. Teste a conexão com `python -m src.db.conexao` antes da demo. Se o firewall da FIAP bloquear o IP da AWS, rode a ingestão na sua máquina e publique o dashboard estático (opção A) — o banco continua sendo o Oracle FIAP, sem CSV.

## 6. O que não colar

- SageMaker Endpoint (cobra por hora).
- Lambda dentro de VPC.
- Banco RDS (o Oracle da FIAP já cobre a persistência, sem custo de RDS).
- Dado de paciente do GoFisio.

Quando a tutoria perguntar o que rodou na AWS, a resposta honesta desta PoC é: o armazenamento, o agendamento da ingestão, o CloudFormation e a publicação no domínio. O treino e a EDA foram feitos em Python local, com os mesmos scripts.
