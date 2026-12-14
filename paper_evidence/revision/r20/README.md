# Figure 2 · Sim2Web v0.2.2

Case A, five construction stages. The primary image shows the minimum of the algebraically smallest principal stress, over the IV-2 excavation surface and the visible X = 38 m section. The second image shows the maximum of the same field, for reference.

## Reproduction

Start at the repository root with all five LFS inputs available. Use an isolated Python environment containing the released wheel (see package_checks.json), VTK 9.5.2, NumPy and its other dependencies. Use Node.js with playwright-core and Chrome. Copy the configuration and inputs into an empty directory so the older example site stays untouched. In PowerShell, with `$work` set to this directory and `$wheel` to the release wheel:

```powershell
$src = 'examples/flac3d_cavern_stages'
$d = 'paper_evidence/revision/r20'
Copy-Item -LiteralPath "$src/sim2web.yaml" -Destination $work
Copy-Item -LiteralPath "$src/input" -Destination $work -Recurse
Push-Location $work
try {
  foreach ($task in 'build','validate') {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $arguments = @('-m','sim2web',$task,'sim2web.yaml')
    if ($task -eq 'validate') { $arguments += @('--sections','all') }
    python @arguments
    $rc = $LASTEXITCODE
    $sw.Stop()
    @{command="python $arguments"; seconds=$sw.Elapsed.TotalSeconds; exit=$rc} |
      ConvertTo-Json | Set-Content "$task.json" -Encoding utf8
    if ($rc) { throw $task }
  }
} finally { Pop-Location }
node "$d/capture.mjs" "$work/site" $d
python "$d/verify.py" "$work/site" "$d/independent.json"
python "$d/manifest.py" $work $wheel
```

Run capture and evidence scripts in a disposable copy for a repeat trial. Timing metadata in build.json and validate.json is supplied by the launcher as command, seconds and exit. The two records are also included in package_checks.json.

## Interpretation

- capture.mjs reads the earlier full-interface view in web_slicing_figures_stages/r11/print_check.json (then Fig. 3). It keeps the field, stage, section, projection, roll and elevation. The published viewer recenters on the selected face. The original line of sight crosses an intervening cavern wall. Rotate in azimuth to clear it, with a small scale adjustment for the full scene. Use the same orientation and zoom for both buttons.
- The server serves unaltered files. Through the Chrome debugging protocol, the script switches off lighting on the two live actors as in the earlier figure. It changes no response, UI element, CSS or screenshot pixels. capture.json stores the two marker positions, focal points, label text, active arrays, layout checks and legend values.
- verify.py scans cell arrays directly with VTK and NumPy. Each location is the arithmetic mean of the polygon vertices. For ties, the first face in file order is used. A line test counts intersections from the camera to just before the target, using the original and adjusted viewing directions. The maximum is behind the section in the reference view. The viewer's native yellow ring remains visible there.
- site.sha256 covers the full site, including the build report, excluding validation/. Its SHA-256 is the digest of the sorted UTF-8 manifest with LF endings. Timestamps in a fresh build can change the digest. The wheel, source pointers, configuration, index entries, viewer files, full validation summary and screenshots are checked separately. Large inputs and the site stay outside this directory.
