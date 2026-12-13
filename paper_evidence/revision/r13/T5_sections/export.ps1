$scratch="F:/sim2web_r13_measurements"
$script=Join-Path $scratch "odb_connectivity.py"
Copy-Item -LiteralPath "$PSScriptRoot/odb_connectivity.py" -Destination $script
$root="F:/SIMULIA/EstProducts/2020/win_b64"
$exe="$root/code/bin/ABQLauncher.exe"
$argsList=@("python",$script,"$root/Durability_resources/data/Abaqus/crankshaft_TCD_nodal_averaged_R2020.odb","$scratch/crankshaft_odb.npz")
$timer=[Diagnostics.Stopwatch]::StartNew()
Push-Location $scratch
try { & $exe @argsList *> "$PSScriptRoot/odb_export.log"; $rc=$LASTEXITCODE } finally { Pop-Location }
@{command=@($exe)+$argsList;exit_code=$rc;wall_seconds=$timer.Elapsed.TotalSeconds} | ConvertTo-Json | Set-Content -Encoding utf8 "$PSScriptRoot/odb_command.json"
exit $rc
