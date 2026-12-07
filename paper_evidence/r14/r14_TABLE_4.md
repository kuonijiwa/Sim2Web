**Table 4. Browser-side, trame server-side and build-time sections on the same workstation.**

A / C denotes the two cases. The browser and trame columns retain r6 values. For Sim2Web, first view, first visits and revisits are reported as median [minimum–maximum]. Switch rows add p95 by linear interpolation, as in r6. The retained r6 switch columns give median / p95. Memory values are peak JS heap / summed process working set in MB.

**LAN**

| Item | Browser-side | Server-side (trame) | Sim2Web 0.2.1 |
|---|---|---|---|
| Transfer before first section (MB) | A 31.77 / C 11.97 | Local A 3.72 / C 3.44<br>Remote A 2.15 / C 2.05 | A 4.81 [4.81–4.81] / C 3.33 [3.33–3.33] |
| Time to first section (s) | A 0.977 / C 0.746 | Local A 0.673 / C 0.718<br>Remote A 0.906 / C 0.875 | A 1.365 [1.121–1.923] / C 1.084 [0.989–1.469] |
| Browser memory peak (MB) | A 7.79 / 793.33 / C 7.15 / 798.59 | Local A 11.04 / 734.09 / C 10.80 / 749.60<br>Remote A 7.28 / 1137.42 / C 7.28 / 1137.06 | A 17.65 / 846.90 / C 17.57 / 821.89 |
| Server memory peak (MB) | A — / C — | Local A 666.91 / C 322.16<br>Remote A 667.62 / C 596.28 | A — / C — |
| Server start + model ready (s) | A — / C — | Local A 9.235 / C 4.656<br>Remote A 9.743 / C 4.650 | A — / C — |
| Per-section switch (ms) | A 31.3 / 32.1 / C 31.0 / 31.7 | Local A 71.5 / 82.0 / C 43.1 / 68.9<br>Remote A 618.0 / 634.1 / C 599.8 / 613.5 | A 31.10 [23.00–32.70] (p95 31.96) / C 31.15 [17.50–33.20] (p95 32.16) |
| Server CPU for 50 switches (s) | A — / C — | Local A 2.297 / C 1.422<br>Remote A 4.125 / C 3.406 | A — / C — |
| Server needed | Static hosting suffices | Running VTK/trame service | Static hosting suffices |
| Section position | Arbitrary | Arbitrary | Fixed during the build |
| Values checked | JS cuts vs vtkCutter | Server vtkCutter arrays vs independent reference export | sim2web validate |
| First-visit section switch (ms) | See r6 protocol | See r6 protocol | A 44.80 [28.40–110.80] (p95 88.71) / C 80.40 [49.80–99.00] (p95 97.25) |

**4G**

| Item | Browser-side | Server-side (trame) | Sim2Web 0.2.1 |
|---|---|---|---|
| Transfer before first section (MB) | A 31.77 / C 11.97 | Local A 3.72 / C 3.44<br>Remote A 2.15 / C 2.06 | A 4.81 [4.81–4.81] / C 3.33 [3.33–3.33] |
| Time to first section (s) | A 14.318 / C 5.817 | Local A 2.452 / C 2.325<br>Remote A 1.861 / C 1.853 | A 3.069 [2.949–3.304] / C 2.329 [2.228–2.489] |
| Browser memory peak (MB) | A 7.06 / 816.48 / C 7.06 / 800.99 | Local A 11.16 / 760.71 / C 11.15 / 781.82<br>Remote A 7.30 / 1130.75 / C 7.27 / 1136.68 | A 18.19 / 829.58 / C 18.11 / 848.98 |
| Server memory peak (MB) | A — / C — | Local A 667.44 / C 322.09<br>Remote A 667.04 / C 600.25 | A — / C — |
| Server start + model ready (s) | A — / C — | Local A 9.243 / C 4.632<br>Remote A 9.225 / C 4.655 | A — / C — |
| Per-section switch (ms) | A 31.3 / 31.8 / C 31.1 / 31.9 | Local A 91.7 / 107.6 / C 74.5 / 91.8<br>Remote A 648.6 / 714.0 / C 618.9 / 644.8 | A 31.40 [24.50–33.00] (p95 32.15) / C 31.30 [19.60–32.80] (p95 32.00) |
| Server CPU for 50 switches (s) | A — / C — | Local A 2.141 / C 1.391<br>Remote A 4.406 / C 3.500 | A — / C — |
| Server needed | Static hosting suffices | Running VTK/trame service | Static hosting suffices |
| Section position | Arbitrary | Arbitrary | Fixed during the build |
| Values checked | JS cuts vs vtkCutter | Server vtkCutter arrays vs independent reference export | sim2web validate |
| First-visit section switch (ms) | See r6 protocol | See r6 protocol | A 160.30 [89.20–329.10] (p95 322.56) / C 329.20 [246.40–453.50] (p95 430.66) |
