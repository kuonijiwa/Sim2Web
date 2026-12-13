**Table 2. Same-workstation ParaView-to-Glance and Sim2Web comparison.**

Seconds are median [minimum–maximum] across three independent processes. ParaView 5.13.3 results are retained from r13. Sim2Web uses v0.2.1. A sampled check examines every tenth section on each axis.

| Case | Default ParaView → HTML | Reordered ParaView → HTML | Build | Full validation | Build + validation | Sampled validation |
|---|---|---|---|---|---|---|
| A | 50.59 [50.27–66.32] | 52.01 [50.89–52.48] | 73.34 [73.16–94.41] | 58.58 [57.42–78.10] | 131.92 [130.58–172.51] | 14.86 [14.27–19.14] |
| B | 55.70 [54.94–55.91] | 54.80 [54.76–55.26] | 64.36 [63.95–78.28] | 35.52 [34.90–49.33] | 99.87 [98.85–127.61] | 10.56 [10.40–12.43] |
| C | 75.13 [60.42–75.56] | 61.02 [58.56–68.71] | 924.43 [899.38–1039.19] | 119.57 [114.50–134.31] | 1044.00 [1013.88–1173.50] | 19.32 [17.67–21.64] |
| D | 37.28 [37.11–42.47] | 39.24 [39.14–39.46] | 58.91 [57.42–62.63] | 23.82 [22.51–27.32] | 82.73 [79.93–89.95] | 10.65 [9.43–12.51] |
| F | 57.57 [55.80–62.96] | 55.87 [55.69–56.43] | 791.94 [790.91–817.04] | 74.95 [74.64–77.76] | 866.89 [865.54–894.80] | 12.75 [12.50–12.88] |

Setup and execution, counted by individual setting, filter or command.

| Case | Default ParaView | Reordered ParaView | Sim2Web from draft |
|---|---|---|---|
| A | 338 | 340 | 25 |
| B | 426 | 428 | 17 |
| C | 407 | 409 | 20 |
| D | 303 | 305 | 23 |
| F | 404 | 406 | 17 |

Maximum principal stress differences are in MPa. Source comparisons and false-tension counts cover all source cells. The VTP column uses source-cell IDs represented in published surfaces and sections.

| Case | Default vs source | Reordered vs source | Reordered vs published VTP | False tensile, default | False tensile, reordered |
|---|---|---|---|---|---|
| A | 10.6 | 2.13e-14 | 1.74e-06 | 14711 | 0 |
| B | 0.899 | 6.52e-15 | 2.5e-07 | 16668 | 0 |
| C | 36.3 | 8.53e-14 | 3.77e-06 | 19608 | 0 |
| D | 3.15 | 8.88e-15 | 4.73e-07 | 3808 | 0 |
| F | 53.2 | 1.14e-13 | 1.42e-05 | 15613 | 0 |

Package sizes use decimal MB. Browser first-frame time is the navigation-to-first-render interval in three fresh Chromium sessions.

| Case | Default Glance HTML (MB) | Reordered Glance HTML (MB) | Sim2Web site (MB) | Archived Glance first image (ms) | Sim2Web first frame (ms) |
|---|---|---|---|---|---|
| A | 256.296 | 256.279 | 84.503 [84.503–84.503] | 31214.0 [23722.0–42481.4] | 1318.1 [1049.6–1530.8] |
| B | 253.357 | 253.346 | 87.879 [87.879–87.879] | unmeasured | 1120.9 [1045.3–1183.1] |
| C | 424.555 | 424.414 | 134.008 [134.008–134.008] | 49043.2 [39360.1–52694.7] | 1388.7 [1070.9–1514.9] |
| D | 200.174 | 200.135 | 66.180 [66.180–66.180] | 23636.0 [23432.4–24634.6] | 1146.7 [1052.0–1451.4] |
| F | 350.797 | 350.762 | 112.049 [112.049–112.049] | unmeasured | 964.6 [924.3–1097.7] |

The timing comparison above ends at Glance HTML export. Glance startup values use the r4 split viewer/scene protocol, Chrome 160, and a model-draw marker followed by two animation frames. The r14 Sim2Web startup uses its first-render event in Chrome 161. Startup values from these two protocols are descriptive. Sim2Web constructs a static site with declared sections and provenance; validation is timed separately.
