# Table 2 browser measurements, v0.2.2

Base commit a3793e895b6861c294df0529c59687b72798fcbd. This directory contains measurements only. All runs used the existing packages without rebuilding them.

## Reproduction

Use Windows, Python 3.12 with psutil, Node.js 24.19.0 with the repository's playwright-core, and Google Chrome at the path in the scripts. From the repository root set R4 to the directory containing Glance_Kitware.html, T6 to the r13 comparison directory (case/default/scene.html and scene.vtkjs), and R17 to the root with case/site and candidate/. Local defaults are in runner.py. Use a separate copy without raw/ to repeat the benchmarks. Existing process records are skipped.

```
python -B paper_evidence/revision/r19/inputs.py
python -B paper_evidence/revision/r19/runner.py glance sim field
python -B paper_evidence/revision/r19/effort.py
python -B paper_evidence/revision/r19/summary.py
```

- inputs.json records file digests, sizes, object counts and camera settings. inputs.py checks the complete embedded payload and surrounding template, the release viewer against the wheel, and all VTP files against r17 trial 3. Inputs and large scenes are not duplicated here.
- raw/{case}_{mode}_{trial}.json is the browser output. Each process handles one trial, so the local run counter starts at 1. Its companion .process.json records argv, time, UTC start, return code, system CPU and available RAM before launch, and the sampled peak sum of Chrome working sets (shared pages can be counted repeatedly). The process scope includes the whole benchmark, including the section sweep and rotation for sim.
- glance.mjs follows windows_r4/repro_scripts/glance_geometry_events.mjs. Serve Kitware's template and the exact embedded scene as two resources. The standalone HTML size is a packaging metric. The frame is the first qualifying physical draw plus two animation frames. Keep request failures separate from scene completion.
- sim.mjs follows benchmark/browser_benchmark.mjs. Use the built-in displacement magnitude URL state for all five sites, including B. Record firstRender and ten evenly spaced sections on each axis. field.mjs follows windows_r4/repro_scripts/sim2web_field_switch.mjs in separate fresh processes. Both use prefetch=0. Camera settings follow the original reset or exported scene.
- traffic.mjs records CDP HTTP completions and sums encodedDataLength through the frame cutoff. Rows ending after that cutoff, including the subsequent section sweep, do not count. loopbackBytes excludes external responses. startupBytes is the legacy, narrower model-only quantity.
- summary.json uses [median, minimum, maximum] over three independent launches. sliderMs uses the mean of the two central observations per run, sliderUpperR4Ms keeps the historical upper central observation. fieldMs is the median across the four fields per run before pooling the three runs. Constant counts come from inputs.json. JS heap snapshots and working-set peaks are separate metrics.
- effort.json groups existing r14 and r16 action lists by purpose. Basic includes inspection, draft save, field and color settings, solver and geometry. Sections include the default axis. Export includes presentation metadata, build and validation. ParaView counts use the default workflow in r17 historical.json.
