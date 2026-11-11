# Pendências de segurança e AWS — integração de 11/11/2026

Revisão estática de arquivos recebidos da `origin/main` (`9810006`). Nenhuma
conta, segredo, arquivo `.env`, serviço Oracle ou recurso AWS foi consultado.
Nenhum build de imagem, instalação, alteração de infraestrutura ou deploy foi
executado. Esta lista não certifica a segurança da aplicação ou da conta AWS.

| ID | Evidência local | Pendência para revisão independente |
|---|---|---|
| SEG-INT-01 | `src/db/conexao.py` recebia carregamento de `.env` no import e sobreposição do ambiente do processo | Ajustado localmente: carregar apenas em `conectar()`, preservando variáveis do processo. Ainda definir usuário Oracle da API com privilégios somente SELECT e política de rotação; nenhum usuário real foi inspecionado ou alterado. |
| SEG-INT-02 | `infra/Dockerfile` copia `src` e `web` recursivamente | `.dockerignore` agora explicita `.env` aninhados e pastas `.aws`. Revisar variantes `.env.*`, certificados e demais arquivos locais antes de construir imagem. Não procurar nem imprimir seus conteúdos durante a auditoria. Não há evidência de vazamento nesta revisão. |
| SEG-INT-03 | API pública e CORS amplo no código recebido | Revisar quais agregados/diagnósticos podem ser públicos, origens CORS, proteção contra abuso e limites de requisição. Erros de conexão foram generalizados; logs, observações livres e credenciais não devem integrar respostas. Autenticação/proteções de produção não foram implantadas ou certificadas. |
| AWS-INT-01 | `scripts/deploy_fisiomapa_aws.ps1` chama CloudFormation antes de construir/enviar a imagem; URI ECR do serviço é montada sem dependência explícita do recurso ECR | A primeira implantação pode tentar iniciar sem imagem disponível. Rever bootstrap em fases e dependências antes de usar o script; nenhuma tentativa realizada. |
| AWS-INT-02 | Script AWS/Docker não verifica explicitamente cada código de saída e informa sucesso ao final | Definir interrupção por falha nativa, verificação de prontidão, aprovação, versionamento e rollback. `$ErrorActionPreference` isolado não demonstra esse controle para todos os hosts PowerShell. |
| AWS-INT-03 | `cloudformation-apprunner.yml` usa sufixos de chave JSON em segredos e recurso/atributos de domínio customizado | Confirmar suporte e sintaxe com documentação oficial e validação autorizada do template. Compatibilidade não foi testada e não se presume que o template seja implantável. Revisar KMS se o segredo usar chave gerenciada pelo cliente. |
| AWS-INT-04 | Template descreve HOST/PORT/SERVICE opcionais no segredo, mas fixa esses valores no serviço | Conciliar contrato de configuração, conectividade de saída, restrições de rede e TLS Oracle. Esta revisão não comprova acesso da AWS ao Oracle nem a configuração real do servidor. |
| AWS-INT-05 | `cloudformation.yml` define website S3 com bloqueio público integral, sem distribuição declarada | A URL de website não demonstra publicação pública funcional nessa configuração. Projetar distribuição/HTTPS e acesso à origem mantendo bucket privado, sem simplesmente liberar o bucket. |
| AWS-INT-06 | Dockerfile sem `USER` explícito, imagens-base por tags e implantação com tag padrão `latest` | Revisar usuário de execução, endurecimento, versões/digests, análise de dependências e rastreabilidade de imagens para rollback. Nenhuma imagem foi construída ou examinada. |
| AWS-INT-07 | Templates não explicitam todas as proteções de API, alertas e limites de escala/custo | Definir observabilidade, retenção de logs sem segredos, limites financeiros e operacionais. Ausência no arquivo não prova ausência na conta AWS. |
| SEG-INT-04 | Título de commit recebido menciona configuração Oracle; arquivo de credenciais não consta da árvore versionada consultada | A revisão de histórico/rotação, caso necessária, deve usar processo separado e autorizado que não exponha valores. O título não comprova publicação de segredo e não foi feita busca de conteúdo sensível. |

O IAM de leitura do segredo no template está limitado ao ARN parametrizado;
isso não valida permissões efetivas, conteúdo do segredo ou necessidade de
permissões adicionais. Os exemplos de ambiente não foram usados para conexão.

Antes de qualquer implantação: revisão independente desta lista, aprovação
específica, dependências disponíveis em ambiente autorizado, testes ASGI/React
completos e validação de dados reais (VAL-01). O merge local não autoriza deploy.
