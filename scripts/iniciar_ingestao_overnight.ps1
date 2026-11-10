# Inicia ingestão overnight Paraná (região a região) em background.
# Não apaga REABMAP_MUNICIPIO / REABMAP_SIA_MENSAL — só completa o que falta.
# Monitor: Get-Content -Wait logs\ingestao_parana_overnight.log

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

New-Item -ItemType Directory -Force -Path (Join-Path $Root "logs") | Out-Null
$env:PYTHONUNBUFFERED = "1"
$env:RECORTE = "regioes"

$stdout = Join-Path $Root "logs\overnight_stdout.log"
$stderr = Join-Path $Root "logs\overnight_stderr.log"
$python = Join-Path $Root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Python do venv não encontrado: $python"
}

$proc = Start-Process -FilePath $python `
    -ArgumentList @("-u", "-m", "src.ingestao.overnight") `
    -WorkingDirectory $Root `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr `
    -WindowStyle Hidden `
    -PassThru

"Iniciado PID=$($proc.Id) em $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Tee-Object -FilePath (Join-Path $Root "logs\overnight_pid.txt")
Write-Host "PID $($proc.Id)"
Write-Host "Log principal: logs\ingestao_parana_overnight.log"
Write-Host "Stdout: $stdout"
Write-Host "Stderr: $stderr"
