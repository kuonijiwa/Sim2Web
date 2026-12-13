**Table 2. Same-workstation comparison of native ParaView-to-Glance processing, component-reordered ParaView-to-Glance processing, and Sim2Web.**

**(a) Median elapsed time (s), three independent process runs.**

| Case | ParaView default to HTML | ParaView reordered to HTML | Sim2Web build | Full validation | Build + full validation | Every tenth section |
|---|---|---|---|---|---|---|
| A | 50.59 | 52.01 | 74.19 | 54.08 | 128.27 | 13.52 |
| C | 75.13 | 61.02 | 61.35 | 120.89 | 182.24 | 18.71 |
| D | 37.28 | 39.24 | 54.75 | 20.09 | 74.87 | 9.16 |
| B | 55.70 | 54.80 | 65.16 | 32.56 | 97.79 | 10.40 |
| F | 57.57 | 55.87 | 52.25 | 74.69 | 126.83 | 13.12 |

**(b) Actions to set up and execute the workflow.**

| Case | ParaView default | ParaView reordered | Sim2Web from draft | Reorder compute time (s) |
|---|---|---|---|---|
| A | 338 | 340 | 24 | 0.08 |
| C | 407 | 409 | 20 | 0.07 |
| D | 303 | 305 | 22 | 0.07 |
| B | 426 | 428 | 17 | 0.06 |
| F | 404 | 406 | 17 | 0.08 |

**(c) Principal stress agreement. Errors are maxima over the three principal stresses, in MPa.**

| Case | Default vs source | Reordered vs source | Reordered vs published VTP | False tensile cells, default | False tensile cells, reordered |
|---|---|---|---|---|---|
| A | 10.6 | 2.13e-14 | 1.74e-06 | 14711 | 0 |
| C | 36.3 | 8.53e-14 | 3.77e-06 | 19608 | 0 |
| D | 3.15 | 8.88e-15 | 4.73e-07 | 3808 | 0 |
| B | 0.899 | 6.52e-15 | 2.5e-07 | 16668 | 0 |
| F | 53.2 | 1.14e-13 | 1.42e-05 | 15613 | 0 |

Source comparisons cover all cells and use named-component Float64 eigenvalues. VTP comparisons cover cells actually published on surfaces and sections, using source identifiers. Sim2Web stores quantitative products as Float32. A strict positive sign defines tension.

ParaView uses one actor per independently displayed section. The native and reordered pipelines differ by one filter and its script parameter. The operation count excludes unchanged default filter properties. Sim2Web counts separately changed settings, including presentation metadata, plus inspection, draft saving, build and validation. Published geometries differ, particularly for excavation and block contacts. Ranges across runs, package sizes, face counts and the timing boundaries are given in [the detailed table](TABLE_2_DETAIL.md).
