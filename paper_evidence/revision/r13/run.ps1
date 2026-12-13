param([Parameter(Mandatory)][string]$Experiment,[string[]]$Arguments)
$repo = (Resolve-Path "$PSScriptRoot/../..").Path
Set-Location $repo
$env:PYTHONPATH="$repo/src;C:/swv_r8_20261122/vtk-9.5.2;C:/swv_r4_20261121/venv/Lib/site-packages"
$env:PYTHONUTF8="1"
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONDONTWRITEBYTECODE="1"
$python="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$script=Join-Path $PSScriptRoot $Experiment
$log=Join-Path (Split-Path $script) ("run_"+(Get-Date -Format 'yyyyMMdd_HHmmssfff')+".log")
$timer=[Diagnostics.Stopwatch]::StartNew()
& $python -u $script @Arguments 2>&1 | Out-File -Encoding utf8 $log
$status=$LASTEXITCODE
[ordered]@{utc=[DateTime]::UtcNow.ToString("o");command=@($python,"-u",$Experiment)+@($Arguments);exit_code=$status;wall_seconds=$timer.Elapsed.TotalSeconds;log=(Split-Path $log -Leaf)} | ConvertTo-Json -Compress | Add-Content -Encoding utf8 (Join-Path (Split-Path $script) "commands.jsonl")
Get-Content $log -Tail 5
exit $status
