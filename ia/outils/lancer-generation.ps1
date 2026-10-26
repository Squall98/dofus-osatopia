# Lance la generation des fiches de module en arriere-plan (chemins avec espaces geres ici).
$ici = $PSScriptRoot
$script = Join-Path $ici 'generer-toutes-les-fiches.py'
Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $ici 'generation.pid')
$argl = @(('"' + $script + '"'))
$p = Start-Process python -ArgumentList $argl -WorkingDirectory $ici `
    -RedirectStandardOutput (Join-Path $ici 'generation-stdout.log') `
    -RedirectStandardError (Join-Path $ici 'generation-stderr.log') `
    -WindowStyle Hidden -PassThru
Set-Content -Path (Join-Path $ici 'generation.pid') -Value $p.Id -Encoding ascii
"PID=$($p.Id)"
