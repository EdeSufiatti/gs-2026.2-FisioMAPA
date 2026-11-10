Set-Location "C:\Users\Ede\GS-2026.2-ReabMap"
$env:PYTHONUNBUFFERED = "1"
$log = "C:\Users\Ede\GS-2026.2-ReabMap\data\ingestao_noturna.log"
"=== ingestao iniciada $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File -FilePath $log -Encoding utf8
& ".\.venv\Scripts\python.exe" -u -m src.ingestao.baixar *>> $log
"=== ingestao terminou $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') exit $LASTEXITCODE ===" | Out-File -FilePath $log -Append -Encoding utf8
