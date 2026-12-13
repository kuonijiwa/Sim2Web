# Revision evidence • SOFTX-D-26-01689

Use the [r17 report](r17/r17_REPORT.md) for current results. Earlier folders are historical snapshots. A statement in an older report describes the software tested at that time. Published numbers should distinguish processing, validation and interactive actions.

| Reviewer | Manuscript | Question | Evidence |
|---|---|---|---|
| R1.1 | §§2.2, 3.3 | Precision and rounding | [T0](r13/T0_precision/), [r14](r14/) |
| R1.2 | §§2.2, 3.3 | High-order geometry and stress | [T5](r13/T5_sections/), [fixed probes](r17/G.json), [ODB runs](r17/runs/) |
| R1.3 | §3.2, Table 2 | Correct tensor permutation | [T6](r13/T6_comparison/), [r16 actions](r16/actions/) |
| R1.4 | §3.2, Table 2 | Count actions consistently | [categories](r17/historical.json), [loop](r17/pv_loop.py) |
| R1.5 | §3.2, Tables 2–3 | End-to-end time | [r14](r14/), [r16](r16/timings/), [r17 stages](r17/runs/) |
| R1.6 | §§2.2, 3.2 | Narrow gaps and thin layers | [T1](r13/T1_contacts/), [r14](r14/T1_contacts/), [full](r17/full/synthetic.csv), [sampled](r17/sampled/synthetic.csv) |
| R1.7 | §§2.2, 4 | Extremes outside percentile limits | [T10](r13/T10_extrema/), [three engines](r17/web/) |
| R1.8 | §4 | Safety and cost | No economic or safety endpoints measured. Restrict statements to observed workflow and transfer metrics. |
| R1.9 | §4, ref. 31 | Digital-twin literature | Editorial citation check. No digital-twin experiment. |
| R2.1 | §§2.2, 3.2, S2 | Geometry reference | [T1](r14/T1_contacts/), [sampled trade-off](r16/geometry/), [case D](r17/caseD.json) |
| R2.2 | §§2.2, 4 | Zero stress and labels | [T2](r13/T2_zero_stress/), [grouped](r17/grouped.json), [actual inputs](r17/inventory.json) |
| R2.3 | §2.2 | Gravity diagnostic | [T3](r13/T3_units/), [r14](r14/) |
| R2.4 | §§1, 2.2, S3 | Tensor conventions | [T4](r13/T4_order/), [manuals](r17/sources.md), [actual inputs](r17/inventory.json) |
| R2.5 | §§2.2, 3.3 | Interpolation and precision | [T0](r13/T0_precision/), [T5](r13/T5_sections/), [r14](r14/) |
| R2.6 | §3.2, Table 2 | Breadth and repeatability | [T6](r13/T6_comparison/), [r16](r16/r16_REPORT.md) |
| R2.7 | §§3.3, 4 | Browser / OS | [T7](r13/T7_browsers/), [Debian](r15_dot/REPORT_r15_dot.md), [screenshots](r17/web/) |
| R2.8 | Table 4, §4 | Network variability | [T8](r13/T8_network/), [network](r17/web/), [Caddy](r17/parallel/) |
| R2.9 | §§3.3, 4 | Larger models | [T9](r13/T9_scale/), [rerun](r17/runs/5M/) |
| R2.10 | §§2.2, 4, Table 4 | Fixed cuts | [web trials](r14/web/), [original benchmark](../../benchmark/web_slicing/) |
| R2.11 | §4 | Static publication | [design limitations](../../README.md). No live synchronization measured. |

## Provenance and replay

[Inventory](r17/archive_inventory.json) and [collector](r17/collect.py) identify the source objects for r13 (3e05d03), r14 (c239d55), r15-dot (94885fa) and r16 (a975370). The original scripts retain their original paths. Restore the matching snapshot and its original directory layout to replay those versions. Some paths, licenses and browser installations are specific to the workstation. Inputs and generated models are excluded. Use Git LFS for images. The evidence is independent of the confidential reviewer letter.

For r17 use the repository root as the working directory. See [bench.py](r17/bench.py) for paths and per-process measurement, [sequence.py](r17/sequence.py) for order, [groups.py](r17/groups.py) for the analytical models, [accuracy.py](r17/accuracy.py) for the ODB probes, [network.mjs](r17/network.mjs) and [parallel.py](r17/parallel.py) for the browser and Caddy trials. Logs and command records accompany each run. Use a fresh scratch directory. The controlled network harness retains the r6 camera-bounds overlay and uses the r14 positions. No full VTU, VTP or ODB is needed to inspect the tables.
