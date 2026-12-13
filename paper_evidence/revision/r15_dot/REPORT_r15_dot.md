# Sim2Web r15: Linux browser measurements and network feasibility
**SoftwareX revision SOFTX-D-26-01689 · 2026-12-07 UTC**  
Tested **main** at `16dc5bbffd931bc3af94828d54438336e181a3cb`; the remote had no `v0.2.1` tag (only `v0.2.0`). No change to application source, configurations or datasets.

| Test | Condition | Result: median [min–max] | Conclusion |
|---|---|---|---|
| Linux browser, A | Chromium 151, SwiftShader, unrestricted loopback | First section 1.174 [1.089–1.457] s; new sections 37.0 [33.0–39.0] ms | Pass, 3/3 |
| Linux browser, A | Firefox 153, llvmpipe via virtual X display, unrestricted loopback | First section 1.934 [1.371–2.814] s; new sections 65.0 [56.5–65.5] ms | Pass, 3/3 |
| Linux browser, C | Chromium 151, SwiftShader, unrestricted loopback | First section 0.833 [0.821–1.082] s; new sections 103.4 [74.0–112.6] ms | Pass, 3/3 |
| Linux browser, C | Firefox 153, llvmpipe via virtual X display, unrestricted loopback | First section 1.122 [1.086–1.159] s; new sections 86.5 [86.0–103.5] ms | Pass, 3/3 |
| Initial rendering | A and C, Chromium and Firefox | 12/12 match indexed field, point association and colour mapping range; both visible VTP arrays match native bounds | Pass |
| Screenshot comparison | A / C, 1600×900, central viewport crop | Exact RGB difference 2.574% / 5.289%; any channel difference >10/255: 0.069% / 0.023% | Limited: software-renderer comparison, not an equivalence threshold |
| Network (Part 1) | N0–N7 and bandwidth variation | No runs; `ip netns`, veth and `tc` denied | Not measurable |
| Concurrent access (Part 2) | N=1, 5, 10, 20 at shared 20 Mbit/s | No runs; same prerequisite | Not measurable |

## 0. Environment and builds

Debian GNU/Linux 13.7, Linux 6.18.64, x86_64; Intel Xeon Platinum 8573C, 9 logical CPUs available to the process, 9.73 GiB visible RAM, no GPU device. UID 1000, no sudo executable, no effective Linux capabilities. Creating a network namespace and veth pair returned `Operation not permitted` from netlink. Direct netem and tbf probes also returned `Cannot open netlink socket: Operation not permitted` before any queue discipline could be created. This is an access-policy failure, not evidence that the kernel lacks the modules. No qdisc was installed. No CDP throttling, proxy or other substitute was used for Parts 1–2.

`git clone` and targeted Git LFS pull/checkout worked. Source VTU sizes were 225,499,841 B (A, `examples/flac3d_cavern_iv2`) and 97,224,531 B (C, `examples/3dec_slope`). Both fresh `sim2web build` commands exited successfully, producing `site/` with 132 and 151 sections respectively. Used the repository's pinned Python dependencies on Python 3.12.16 (VTK 9.5.2, PyVista 0.46.3) and locked npm dependencies (Node 24.22.3, npm 11.19.1). Build logs are archived. Playwright 1.62.0; Chrome for Testing headless shell 151.0.7922.34; Playwright Firefox 153.0. An unprivileged extraction of Debian nginx 1.26.3 verified `nginx -v`; nginx was not used for the browser-only measurements.

Full Chrome was blocked by the host's Unix-domain socket policy; Chrome headless shell worked. Native headless Firefox had no WebGL2 context; the measured Firefox was headed under an invisible, authenticated Xvfb display (X.Org 21.1.16), using Mesa software rendering. Chromium reported ANGLE Vulkan SwiftShader, not a physical GPU. These are separate runtime paths, not a controlled engine-only comparison.

## 1. Single-client network conditions

| Condition | A | C | Status |
|---|---|---|---|
| N0, N1, N2, N3 | — | — | Not measured under the network protocol |
| N4, N5, N6, N7 | — | — | Not measured under the network protocol |
| Downlink switching every 5 s | — | — | Not measured |

The unrestricted browser-only measurements in §3 are not reported as N0. They use localhost rather than the requested veth topology and nginx. No inference is made about loss, jitter or dynamic bandwidth.

| Case | Original 4G first section | Original 4G new-section switching | r15 N1 |
|---|---:|---:|---|
| A | 3.03 s | 155 ms | Not measured |
| C | 2.22 s | 341 ms | Not measured |

The original values above are the manuscript comparison figures supplied for r15, not new observations. The local measurements below cannot validate, replace or directly explain those 4G values.

## 2. Concurrent access

| Independent cold clients | Repetitions executed | Median / P90 / maximum, server CPU and RAM |
|--:|--:|---|
| 1 | 0 | Not measured |
| 5 | 0 | Not measured |
| 10 | 0 | Not measured |
| 20 | 0 | Not measured |

No inference about maximum sustainable concurrency. Completing this part requires a Linux host on which a private network namespace, veth pair and both traffic-control policies can be configured.

## 3. Linux browser tests, unrestricted loopback

| Case | Browser | First section (s) | New section (ms) | Revisit (ms) | Sampled peak browser-tree RSS (MiB) |
|---|---|---:|---:|---:|---:|
| A | Chromium | 1.174 [1.089–1.457] | 37.0 [33.0–39.0] | 30.1 [28.3–31.1] | 730.0 [727.4–731.7] |
| A | Firefox | 1.934 [1.371–2.814] | 65.0 [56.5–65.5] | 48.0 [41.0–51.0] | 1120.6 [1110.7–1135.2] |
| C | Chromium | 0.833 [0.821–1.082] | 103.4 [74.0–112.6] | 28.1 [18.0–31.4] | 713.6 [705.3–714.2] |
| C | Firefox | 1.122 [1.086–1.159] | 86.5 [86.0–103.5] | 34.0 [28.0–63.0] | 1126.9 [1115.1–1135.9] |

Each row comprises 3 serial, independent cold launches. New section is the median of the 3 per-run medians, with the range of those medians. All 120 non-cached switches and 12 cached revisits were recorded. No formal run failed or timed out. Full Chrome and native headless Firefox preflight limitations are reported above and not included as formal client results. Browser RSS sums browser process descendants sampled every 100 ms; shared pages can be counted more than once, and brief peaks can be missed. It excludes the Playwright driver, server and Xvfb. It is not JS heap or total system memory.

### Timing protocol

The published `paper_evidence/web_slicing_figures_stages/web_slicing/` directory contains evidence records; its implementation is in `benchmark/web_slicing/measure.mjs`. The latter's Sim2Web arm uses `summary().events.firstRender` and browser-side elapsed time around `setSection`. r15 retained those endpoints using a standalone Playwright harness because the existing runner is Chromium/CDP-specific and coordinates multiple comparison methods. `firstRender` is navigation time origin to the viewer's completed first render (after two animation frames); the run also required a fetched section and visible section actor. This is both the first recorded model frame and the first section here, not first browser FCP. A switch starts just before `setSection` and ends after viewer rendering and two animation frames. The initial position was revisited at the end and confirmed cached. App prefetch was off.

Both engines used 1600×900 CSS pixels at DPR 1, viewer defaults, a new browser process and context each trial, service workers blocked, and an uncompressed loopback static server with `Cache-Control: no-store`. Chromium disabled cache via CDP; Firefox disabled disk cache by preference. These are **browser-cold** tests, not cold OS page-cache tests. Measurements were serial in A-Chromium, C-Chromium, A-Firefox, C-Firefox order, not randomized. r15 uses stock default layers, camera and centre X section, rather than the manuscript benchmark's isolated section, camera overrides or gzip setup.

- A: default X = 63 m. New X positions: −112, −72, −32, 8, 48, 88, 128, 168, 203, 238 m.
- C: default X = 840 m. New X positions: 570, 630, 690, 750, 810, 870, 930, 990, 1050, 1110 m.
- First render app asset bytes were 6,071,587 (A) and 3,619,133 (C) in both engines, per the viewer's file-fetch ledger. This is not total HTTP wire traffic and excludes headers and some page assets.

### Initial fields and screenshot evidence

| Case | Field / association | Stage index colour range | Initial section data range |
|---|---|---|---|
| A | TotalDisplacement / point | 0–0.01697235182 m | 0–0.01692307554 m |
| C | TotalDisplacement / point | 0–0.01423980203 m | 0–0.00345161604 m |

A local section need not span the global colour range. The viewer selected the indexed field and association, its colour mapping matched the full stage range (tolerance 10⁻⁶ relative plus 10⁻¹² absolute floor), and the section and surface actor data ranges and mesh counts matched independent PyVista reads of their VTP payloads. This is an initial-render check for this field and these two models, not an exhaustive field or mesh equivalence claim.

For each case the same-index Chromium and Firefox screenshots used the same crop pixels `[448:1280,45:855]` (673,920 pixels), without rescaling or alignment. The numerator is the number of pixels with any different RGB channel. Across 3 paired runs, each engine reproduced byte-identical PNGs within case. Exact differences were 2.574% (A) and 5.289% (C); the fraction with any channel differing by more than 10 raw intensity levels was 0.069% and 0.023%. No threshold was imposed for browser parity, and the result does not isolate the contribution of antialiasing, rasterizer or display backend.

The timings establish reproducible rendering on this Linux configuration, not a ranking of general browser performance or prediction for a GPU-equipped field laptop. These are local static-delivery timings from one VM, with three runs per cell and software rendering. No observation of field network variability, resource contention at scale, real-user performance or packet loss was made.

## Reproduction files

- `commands.jsonl`, `host.json`, `build_A.log`, `build_C.log`: environment, setup/build commands and output.
- `measure_browser.py`, `firefox_xvfb.sh`, `probe_host.py`, `verify_index.py`, `compare_pixels.py`: standalone evidence scripts. Run from a separate tools environment and choose a new output directory for each measurement campaign. Python harness dependencies: Playwright, psutil, Pillow and NumPy; index verification additionally needs the build's PyVista/VTK stack.
- `browser_runs.jsonl`, `index_checks.json`, `pixel_comparison.json`, `screenshots/`: raw browser measurements and verification. Screenshots use the repository's example data (CC BY 4.0, HydroChina Itasca).
