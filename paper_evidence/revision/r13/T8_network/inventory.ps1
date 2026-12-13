$timer=[Diagnostics.Stopwatch]::StartNew()
$info=[Diagnostics.ProcessStartInfo]::new()
$info.FileName="wsl.exe"
$info.Arguments="--list --verbose"
$info.UseShellExecute=$false
$info.CreateNoWindow=$true
$info.RedirectStandardOutput=$true
$info.RedirectStandardError=$true
$info.StandardOutputEncoding=[Text.Encoding]::Unicode
$info.StandardErrorEncoding=[Text.Encoding]::Unicode
$probe=[Diagnostics.Process]::Start($info)
$response=$probe.StandardOutput.ReadToEnd()+$probe.StandardError.ReadToEnd()
$probe.WaitForExit()
@{command="wsl.exe --list --verbose";exit_code=$probe.ExitCode;wall_seconds=$timer.Elapsed.TotalSeconds;response=$response;runtimes=@(Get-Command docker,podman,VBoxManage,qemu-system-x86_64,multipass -ErrorAction SilentlyContinue | Select-Object Name,Path);author_confirmation="No Linux environment available"} | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 "$PSScriptRoot/environment.json"
