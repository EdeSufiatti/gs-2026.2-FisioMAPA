# Deploy FisioMAPA → ECR + App Runner (região us-east-1 recomendada).
# Pré-requisitos: Docker, AWS CLI autenticado (aws login), segredo Oracle no Secrets Manager.
#
# Uso:
#   .\scripts\deploy_fisiomapa_aws.ps1 -OracleSecretArn "arn:aws:secretsmanager:us-east-1:ACCOUNT:secret:fisiomapa/oracle-XXXX"
#
param(
  [string]$Region = "us-east-1",
  [string]$StackName = "fisiomapa-apprunner",
  [string]$ServiceName = "fisiomapa",
  [string]$DomainName = "fisiomapa.gofisio.com.br",
  [string]$OracleSecretArn = "",
  [string]$ImageTag = "latest"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Set-Location $Root

if (-not $OracleSecretArn) {
  Write-Host @"

ERRO: informe -OracleSecretArn.

Crie o segredo (uma vez), sem commitar senha:

  aws secretsmanager create-secret --name fisiomapa/oracle --region $Region `
    --secret-string '{\"ORACLE_USER\":\"SEU_RM\",\"ORACLE_PASSWORD\":\"SUA_SENHA\"}'

Anote o ARN retornado e rode este script de novo.

"@ -ForegroundColor Yellow
  exit 1
}

Write-Host "Verificando AWS..." -ForegroundColor Cyan
$ident = aws sts get-caller-identity --region $Region | ConvertFrom-Json
$AccountId = $ident.Account
Write-Host "Conta: $AccountId"

Write-Host "CloudFormation (ECR + App Runner + domínio $DomainName)..." -ForegroundColor Cyan
aws cloudformation deploy `
  --region $Region `
  --stack-name $StackName `
  --template-file infra/cloudformation-apprunner.yml `
  --parameter-overrides `
    ServiceName=$ServiceName `
    DomainName=$DomainName `
    ImageTag=$ImageTag `
    OracleSecretArn=$OracleSecretArn `
  --capabilities CAPABILITY_NAMED_IAM `
  --no-fail-on-empty-changeset

$EcrUri = "$AccountId.dkr.ecr.$Region.amazonaws.com/$ServiceName"

Write-Host "Build Docker..." -ForegroundColor Cyan
docker build -f infra/Dockerfile -t "${ServiceName}:${ImageTag}" .

Write-Host "Login ECR..." -ForegroundColor Cyan
aws ecr get-login-password --region $Region | docker login --username AWS --password-stdin "$AccountId.dkr.ecr.$Region.amazonaws.com"

docker tag "${ServiceName}:${ImageTag}" "${EcrUri}:${ImageTag}"
docker push "${EcrUri}:${ImageTag}"

$Arn = aws apprunner list-services --region $Region --query "ServiceSummaryList[?ServiceName=='$ServiceName'].ServiceArn | [0]" --output text
if ($Arn -and $Arn -ne "None") {
  Write-Host "Atualizando App Runner..." -ForegroundColor Cyan
  aws apprunner start-deployment --region $Region --service-arn $Arn | Out-Null
}

Write-Host @"

Imagem enviada. Se for o primeiro deploy, aguarde o serviço ficar Running.

1. Console: App Runner → $ServiceName → Domínio personalizado → copie CNAMEs de validação e de rota.
2. DNS (gofisio.com.br): crie os registros para $DomainName.
3. Teste: https://$DomainName/api/health
4. Oracle FIAP deve aceitar conexão a partir da AWS (porta 1521).

URL temporária App Runner:
"@ -ForegroundColor Green
aws cloudformation describe-stacks --region $Region --stack-name $StackName `
  --query "Stacks[0].Outputs" --output table
