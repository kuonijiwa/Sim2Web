**Table 2. Same-workstation comparison of two ParaView-to-Glance pipelines and Sim2Web.** Timings are seconds, reported as median [minimum–maximum] across three serial runs per case.

| Case | Measure | ParaView → Glance, native input order | ParaView → Glance, reordered tensor | Sim2Web |
|---|---|---:|---:|---:|
| A | Workflow actions, initial setup and execution | 338 | 340 | 24 |
| A | VTU to standalone HTML / static package (s) | 50.59 [50.27–66.32] | 52.01 [50.89–52.48] | 74.19 [73.52–75.50] |
| A | Additional tensor reorder (s, included above) | — | 0.08 [0.08–0.11] | — |
| A | Full independent validation (s) | — | — | 54.08 [53.74–54.28] |
| A | Build + full validation (s) | — | — | 128.27 [127.25–129.77] |
| A | Validation with every tenth section (s) | — | — | 13.52 [13.39–14.08] |
| A | Maximum principal error against source-derived Float64 values (MPa) | 10.6 | 2.13e-14 | See Float32 rounding audit |
| A | Source cells in tension only in the native filter output (strict sign test) | 14711 | 0 | Reference sign |
| A | Maximum difference from published Sim2Web VTP values (MPa) | 8.66 | 1.74e-06 | Reference VTP |
| A | Published primary faces | 51973 | 51973 | 49677 (excavation) |
| A | Glance HTML / complete static package (decimal MB) | 256.296 | 256.279 | 84.503 |
| C | Workflow actions, initial setup and execution | 407 | 409 | 20 |
| C | VTU to standalone HTML / static package (s) | 75.13 [60.42–75.56] | 61.02 [58.56–68.71] | 61.35 [60.95–67.16] |
| C | Additional tensor reorder (s, included above) | — | 0.07 [0.06–0.08] | — |
| C | Full independent validation (s) | — | — | 120.89 [120.29–136.82] |
| C | Build + full validation (s) | — | — | 182.24 [181.24–203.99] |
| C | Validation with every tenth section (s) | — | — | 18.71 [17.03–20.18] |
| C | Maximum principal error against source-derived Float64 values (MPa) | 36.3 | 8.53e-14 | See Float32 rounding audit |
| C | Source cells in tension only in the native filter output (strict sign test) | 19608 | 0 | Reference sign |
| C | Maximum difference from published Sim2Web VTP values (MPa) | 36.3 | 3.77e-06 | Reference VTP |
| C | Published primary faces | 917062 | 917062 | 21293 (exterior) |
| C | Glance HTML / complete static package (decimal MB) | 424.555 | 424.414 | 133.852 |
| D | Workflow actions, initial setup and execution | 303 | 305 | 22 |
| D | VTU to standalone HTML / static package (s) | 37.28 [37.11–42.47] | 39.24 [39.14–39.46] | 54.75 [54.41–54.78] |
| D | Additional tensor reorder (s, included above) | — | 0.07 [0.06–0.09] | — |
| D | Full independent validation (s) | — | — | 20.09 [19.83–20.26] |
| D | Build + full validation (s) | — | — | 74.87 [74.24–75.01] |
| D | Validation with every tenth section (s) | — | — | 9.16 [9.09–9.17] |
| D | Maximum principal error against source-derived Float64 values (MPa) | 3.15 | 8.88e-15 | See Float32 rounding audit |
| D | Source cells in tension only in the native filter output (strict sign test) | 3808 | 0 | Reference sign |
| D | Maximum difference from published Sim2Web VTP values (MPa) | 2.76 | 4.73e-07 | Reference VTP |
| D | Published primary faces | 105508 | 105508 | 20293 (exterior) |
| D | Glance HTML / complete static package (decimal MB) | 200.174 | 200.135 | 62.766 |
| B | Workflow actions, initial setup and execution | 426 | 428 | 17 |
| B | VTU to standalone HTML / static package (s) | 55.70 [54.94–55.91] | 54.80 [54.76–55.26] | 65.16 [65.11–65.23] |
| B | Additional tensor reorder (s, included above) | — | 0.06 [0.06–0.07] | — |
| B | Full independent validation (s) | — | — | 32.56 [32.18–34.48] |
| B | Build + full validation (s) | — | — | 97.79 [97.29–99.64] |
| B | Validation with every tenth section (s) | — | — | 10.40 [9.95–10.60] |
| B | Maximum principal error against source-derived Float64 values (MPa) | 0.899 | 6.52e-15 | See Float32 rounding audit |
| B | Source cells in tension only in the native filter output (strict sign test) | 16668 | 0 | Reference sign |
| B | Maximum difference from published Sim2Web VTP values (MPa) | 0.899 | 2.5e-07 | Reference VTP |
| B | Published primary faces | 38789 | 38789 | 38789 (exterior) |
| B | Glance HTML / complete static package (decimal MB) | 253.357 | 253.346 | 87.879 |
| F | Workflow actions, initial setup and execution | 404 | 406 | 17 |
| F | VTU to standalone HTML / static package (s) | 57.57 [55.80–62.96] | 55.87 [55.69–56.43] | 52.25 [52.06–52.26] |
| F | Additional tensor reorder (s, included above) | — | 0.08 [0.05–0.09] | — |
| F | Full independent validation (s) | — | — | 74.69 [74.57–75.27] |
| F | Build + full validation (s) | — | — | 126.83 [126.74–127.51] |
| F | Validation with every tenth section (s) | — | — | 13.12 [13.05–13.15] |
| F | Maximum principal error against source-derived Float64 values (MPa) | 53.2 | 1.14e-13 | See Float32 rounding audit |
| F | Source cells in tension only in the native filter output (strict sign test) | 15613 | 0 | Reference sign |
| F | Maximum difference from published Sim2Web VTP values (MPa) | 53.2 | 1.42e-05 | Reference VTP |
| F | Published primary faces | 693022 | 693022 | 19394 (exterior) |
| F | Glance HTML / complete static package (decimal MB) | 350.797 | 350.762 | 111.938 |

The corrected workflow adds one Programmable Filter and sets one script parameter. All source cells are checked against eigenvalues of a named-component symmetric tensor before Float32 publication. The VTP comparison instead uses Source_Cell_ID for each published cell occurrence. The strict sign test has no numerical dead band.

Operations refer to independently displayed sections from a fresh project. Native default properties already equal to the requested values are excluded. Sim2Web operations reproduce the shipped configuration from the inspect draft, including presentation metadata. An existing ParaView state or a shipped Sim2Web configuration can be reused on subsequent runs. Calculation time does not measure human interaction time.

Both ParaView columns include the final standalone HTML write. Sim2Web includes process startup and reports validation separately. Generic Extract Surface retains contacts and may combine excavation and exterior surfaces. Output geometries differ across tools. The existing GUI Trace and line-edit counts are supplemental workload indicators (supplement.csv). Previously published Glance first-frame times concern the earlier browser experiment and were not remeasured by this packaging test.
