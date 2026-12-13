param([string]$Mode="benchmark")
$engines=[ordered]@{Chrome="C:/Program Files/Google/Chrome/Application/chrome.exe";Edge="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";Firefox="C:/swv_run_20261121/playwright_browsers/firefox-1466/firefox/firefox.exe"}
foreach($k in @("A","C")){
 foreach($e in $engines.Keys){
  if($Mode -eq "legend" -and ($k -ne "C" -or $e -ne "Chrome")){continue}
  $params=@("$PSScriptRoot/measure.mjs",$k,$e,$engines[$e],"F:/sim2web_r13_measurements/$k/site",$Mode)
  $timer=[Diagnostics.Stopwatch]::StartNew()
  & node @params
  @{command=@("node")+$params;exit_code=$LASTEXITCODE;wall_seconds=$timer.Elapsed.TotalSeconds} | ConvertTo-Json -Compress | Add-Content "$PSScriptRoot/commands.jsonl"
 }
}
