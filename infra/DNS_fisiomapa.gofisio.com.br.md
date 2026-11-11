# DNS — `fisiomapa.gofisio.com.br`

Oracle FIAP continua em `oracle.fiap.com.br`. Na AWS só rodam **App Runner** (API + SPA).

## 1. Deploy da pilha

```powershell
cd C:\Users\Ede\GS-2026.2-ReabMap
# AWS CLI autenticado (aws login ou credenciais válidas)
.\scripts\deploy_fisiomapa_aws.ps1 -OracleSecretArn "arn:aws:secretsmanager:us-east-1:CONTA:secret:fisiomapa/oracle-AbCdEf"
```

## 2. Registros no DNS do `gofisio.com.br`

Depois que o stack criar a associação de domínio:

1. Abra **AWS Console → App Runner → fisiomapa → Domínios personalizados**.
2. Copie os registros que a AWS mostrar (normalmente **2 a 3 CNAME**):
   - **Validação** do certificado (ACM), ex.: `_xxxx.acm-validations.aws.`
   - **Apontamento** do subdomínio `fisiomapa` para o target do App Runner (ex.: `xxxxx.awsapprunner.com`).

No painel onde você gerencia `gofisio.com.br` (Registro.br, Cloudflare, Route 53, etc.):

| Nome / host | Tipo | Valor |
|-------------|------|--------|
| `fisiomapa` | CNAME | *(target do App Runner na console)* |
| `_…` (validação) | CNAME | *(valor da validação ACM)* |

Propagacao: alguns minutos até 48 h.

## 3. Testes

```text
https://fisiomapa.gofisio.com.br/api/health   → {"ok":true,"produto":"FisioMAPA"}
https://fisiomapa.gofisio.com.br/             → painel FisioMAPA
```

Se `/api/health` retornar 503, a API subiu mas o **Oracle FIAP** bloqueou o IP da AWS — ingestão/treino seguem no PC; só a leitura na nuvem precisa de liberação ou demo local.

## 4. Atualizar código

Sempre que mudar API ou front:

```powershell
.\scripts\deploy_fisiomapa_aws.ps1 -OracleSecretArn "MESMO_ARN"
```

(O script refaz build, push ECR e `start-deployment`.)
