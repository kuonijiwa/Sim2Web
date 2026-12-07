# SOFTX-D-26-01689 · r14 返修与发布核验

## 修复清单

| 问题 | 修复 | 回归 | 结果 |
|---|---|---|---|
| 无名张量的草稿 | order 留空并提示必填；工作台要求选择，inspect 不推测 ZZ | CLI 草稿拒绝 + 工作台回归 | 通过 |
| 单单元标量 | 独立一维数组写入，直接分量保持标量 | 一至三个单元、两种排列、构建和 validate | 通过 |
| 派生量精度 | 用 Float64 计算模长和主应力，再写 Float32 | 两种源类型；512 和 4,999,700 单元全验和抽验 | 大模型 0 个逐位不匹配 |
| 单位自检 | 打印 consistent / inconsistent / indeterminate、原因和等效重度 | 81 种真实/声明单位及应力场组合 | 14 一致，31 警告，36 无法判定 |
| 窄缝与部分覆盖 | 绝对间距上限、相向绕序、法向采样、容差带内整面覆盖 | 原 T1 全部、阈值等号、同向重面、外露边带 | 25/25 合成面集合匹配 |
| 相对误差预算 | 以全源场最大绝对值归一化；直接、派生和剖面按字段记录；全零场仅允许零误差 | 独立体探针及来源边探针、跨界跳跃、严格预算失败路径 | 默认 5e-5；0 个逐位不匹配 |
| Abaqus 分量别名 | 完整 S11 至 S23 集按文件实际顺序映射 | 原序、交换、显式及别名输入 | 通过 |

## 论文数字对照

表 3 一行中的数字依次为主表面面数、主表面 MB、剖面数、完整包 MB、Windows 构建秒数。所有 MB 为十进制。

| 位置 | 原稿或来源 | v0.2.1 实测 | 记录 |
|---|---|---|---|
| 表 1 / A | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 1,211,385 单元；225,499,841 B | [case_numbers.jsonl:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L1) |
| 表 3 / A | 49,677 / 5.099 / 132 / 84.503 / 99.6 | 49,677 / 5.099 / 132 / 84.503 / 73.34 | [case_numbers.jsonl:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L1) |
| 表 1 / B | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 613,688 单元；107,876,873 B | [case_numbers.jsonl:2](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L2) |
| 表 3 / B | 38,789 / 3.841 / 154 / 87.879 / 134.1 | 38,789 / 3.841 / 154 / 87.879 / 64.36 | [case_numbers.jsonl:2](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L2) |
| 表 1 / C | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 495,965 单元；97,224,531 B | [case_numbers.jsonl:3](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L3) |
| 表 3 / C | 21,293 / 2.620 / 151 / 133.852 / 101.6 | 22,399 / 2.776 / 151 / 134.008 / 924.43 | [case_numbers.jsonl:3](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L3) |
| 表 1 / D | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 548,417 单元；102,899,853 B | [case_numbers.jsonl:4](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L4) |
| 表 3 / D | 20,293 / 2.248 / 112 / 62.766 / 144.5 | 20,294 / 2.248 / 112 / 66.180 / 58.91 | [case_numbers.jsonl:4](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L4) |
| 表 1 / E | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 15,360 单元；2,737,668 B | [case_numbers.jsonl:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L5) |
| 表 3 / E | 7,920 / 0.338 / 30 / 2.856 / 21.5 | 7,920 / 0.338 / 30 / 2.856 / 3.75 | [case_numbers.jsonl:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L5) |
| 表 1 / F | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 393,228 单元；74,976,421 B | [case_numbers.jsonl:6](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L6) |
| 表 3 / F | 19,394 / 2.353 / 150 / 111.938 / 132.9 | 20,233 / 2.464 / 150 / 112.049 / 791.94 | [case_numbers.jsonl:6](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L6) |
| 表 1 / G | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 88,226 单元；23,219,703 B | [case_numbers.jsonl:7](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L7) |
| 表 1 / G_plate | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 925 单元；965,023 B | [case_numbers.jsonl:8](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L8) |
| 表 1 / H | 与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同 | 7 单元；6,420 B | [case_numbers.jsonl:9](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L9) |
| 表 3 / 主表面缩减 | 87.6–97.8% | 87.64–97.82% | [case_numbers.jsonl:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L1) |
| §3.2 / C | 通用 56.7 / 42.9 MB，57–58%；处理后 2.7–3.1% | 通用 917,062 面，56.683 MB（58.301%）；处理后 22,399 面，2.856% | [block_products.csv:2](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/block_products.csv#L2) |
| §3.2 / F | 通用 56.7 / 42.9 MB，57–58%；处理后 2.7–3.1% | 通用 693,022 面，42.920 MB（57.244%）；处理后 20,233 面，3.286% | [block_products.csv:3](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/block_products.csv#L3) |
| 表 2 / A | ParaView 两列沿用 r13；Sim2Web 原为单次计时 |  A ； 50.59 [50.27–66.32] ； 52.01 [50.89–52.48] ； 73.34 [73.16–94.41] ； 58.58 [57.42–78.10] ； 131.92 [130.58–172.51] ； 14.86 [14.27–19.14]  | [r14_TABLE_2.md:7](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L7) |
| 表 2 / A / Sim2Web 操作数 | 24 | 25 | [r14_TABLE_2.md:17](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L17) |
| 表 2 / A / 重排 ParaView 对发布主应力最大差 | 1.74e-06 MPa | 1.74e-06 MPa | [r14_TABLE_2.md:27](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L27) |
| 表 2 / B | ParaView 两列沿用 r13；Sim2Web 原为单次计时 |  B ； 55.70 [54.94–55.91] ； 54.80 [54.76–55.26] ； 64.36 [63.95–78.28] ； 35.52 [34.90–49.33] ； 99.87 [98.85–127.61] ； 10.56 [10.40–12.43]  | [r14_TABLE_2.md:8](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L8) |
| 表 2 / B / Sim2Web 操作数 | 17 | 17 | [r14_TABLE_2.md:18](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L18) |
| 表 2 / B / 重排 ParaView 对发布主应力最大差 | 2.5e-07 MPa | 2.5e-07 MPa | [r14_TABLE_2.md:28](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L28) |
| 表 2 / C | ParaView 两列沿用 r13；Sim2Web 原为单次计时 |  C ； 75.13 [60.42–75.56] ； 61.02 [58.56–68.71] ； 924.43 [899.38–1039.19] ； 119.57 [114.50–134.31] ； 1044.00 [1013.88–1173.50] ； 19.32 [17.67–21.64]  | [r14_TABLE_2.md:9](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L9) |
| 表 2 / C / Sim2Web 操作数 | 20 | 20 | [r14_TABLE_2.md:19](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L19) |
| 表 2 / C / 重排 ParaView 对发布主应力最大差 | 3.77e-06 MPa | 3.77e-06 MPa | [r14_TABLE_2.md:29](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L29) |
| 表 2 / D | ParaView 两列沿用 r13；Sim2Web 原为单次计时 |  D ； 37.28 [37.11–42.47] ； 39.24 [39.14–39.46] ； 58.91 [57.42–62.63] ； 23.82 [22.51–27.32] ； 82.73 [79.93–89.95] ； 10.65 [9.43–12.51]  | [r14_TABLE_2.md:10](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L10) |
| 表 2 / D / Sim2Web 操作数 | 22 | 23 | [r14_TABLE_2.md:20](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L20) |
| 表 2 / D / 重排 ParaView 对发布主应力最大差 | 4.73e-07 MPa | 4.73e-07 MPa | [r14_TABLE_2.md:30](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L30) |
| 表 2 / F | ParaView 两列沿用 r13；Sim2Web 原为单次计时 |  F ； 57.57 [55.80–62.96] ； 55.87 [55.69–56.43] ； 791.94 [790.91–817.04] ； 74.95 [74.64–77.76] ； 866.89 [865.54–894.80] ； 12.75 [12.50–12.88]  | [r14_TABLE_2.md:11](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L11) |
| 表 2 / F / Sim2Web 操作数 | 17 | 17 | [r14_TABLE_2.md:21](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L21) |
| 表 2 / F / 重排 ParaView 对发布主应力最大差 | 1.42e-05 MPa | 1.42e-05 MPa | [r14_TABLE_2.md:31](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_2.md#L31) |
| 表 4 / LAN 和模拟 4G | r6 的 W 列 | 重新测量 W；新访问、再访问和内存详见英文表 | [r14_TABLE_4.md:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L1) |
| §3.3 / 逐位核对 | 直接对应项通过 | 70,293,090 个源 ID 对应标量（含类别），0 个数组不符 | [validation_counts.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/validation_counts.csv#L1) |
| §3.3 / 位移剖面最大绝对偏差 | 1.3×10⁻⁶ m | 全体积探针 2.34739e-06 m；来源边预算 3.68858e-07 m（A–F） | [precision_summary.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/precision_summary.json#L1) |
| §3.3 / 浏览器核对 | A/C/D 180/180/270 | A 180 次，失败 0, C 180 次，失败 0, D 270 次，失败 0 | [web/render_checks.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/web/render_checks.json#L1) |
| §3.3 / 参数扫描 | 28 次 | A 28/28 一致；B 28/28 一致 | [web/sensitivity_counts.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/web/sensitivity_counts.json#L1) |
| §3.3 / 预算 | 新增，作者最终设为 5e-5 | direct 5.487576e-08；section_interpolation 1.045284e-05；derived 5.479548e-08 | [field_maxima.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/field_maxima.csv#L1) |
| 表 4 / LAN / Transfer before | A 4.81 / C 3.22 | A 4.81 [4.81–4.81] / C 3.33 [3.33–3.33] | [r14_TABLE_4.md:9](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L9) |
| 表 4 / 4G / Transfer before | A 4.81 / C 3.22 | A 4.81 [4.81–4.81] / C 3.33 [3.33–3.33] | [r14_TABLE_4.md:25](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L25) |
| 表 4 / LAN / Time to first | A 1.262 / C 1.131 | A 1.365 [1.121–1.923] / C 1.084 [0.989–1.469] | [r14_TABLE_4.md:10](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L10) |
| 表 4 / 4G / Time to first | A 3.029 / C 2.220 | A 3.069 [2.949–3.304] / C 2.329 [2.228–2.489] | [r14_TABLE_4.md:26](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L26) |
| 表 4 / LAN / Per-section switch | A 31.0 / 31.8 / C 31.1 / 32.1 | A 31.10 [23.00–32.70] (p95 31.96) / C 31.15 [17.50–33.20] (p95 32.16) | [r14_TABLE_4.md:14](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L14) |
| 表 4 / 4G / Per-section switch | A 31.1 / 32.1 / C 30.7 / 31.8 | A 31.40 [24.50–33.00] (p95 32.15) / C 31.30 [19.60–32.80] (p95 32.00) | [r14_TABLE_4.md:30](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L30) |
| 表 4 / LAN / Browser memory | A 17.03 / 847.15 / C 17.03 / 863.52 | A 17.65 / 846.90 / C 17.57 / 821.89 | [r14_TABLE_4.md:11](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L11) |
| 表 4 / 4G / Browser memory | A 17.35 / 864.51 / C 17.27 / 847.74 | A 18.19 / 829.58 / C 18.11 / 848.98 | [r14_TABLE_4.md:27](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L27) |
| 表 4 / LAN / First-visit section | 原表未单列 | A 44.80 [28.40–110.80] (p95 88.71) / C 80.40 [49.80–99.00] (p95 97.25) | [r14_TABLE_4.md:19](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L19) |
| 表 4 / 4G / First-visit section | 原表未单列 | A 160.30 [89.20–329.10] (p95 322.56) / C 329.20 [246.40–453.50] (p95 430.66) | [r14_TABLE_4.md:35](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/r14_TABLE_4.md#L35) |
| §3.3 / 测试 | 53 + 8 + 7 + 8 | 67 + 8 + 7 + 8 | [release_tests/python.log:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/release_tests/python.log#L1) |
| §3.4 / I-1 | 五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms | 20,142 面，14,468.05 m²，133 剖面；LAN backward 41 ms / 0.000 MB；4G backward 40 ms / 0.000 MB | [five_stages.csv:2](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L2) |
| §3.4 / I-3 | 五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms | 26,182 面，18,840.75 m²，133 剖面；LAN forward 268 ms / 2.614 MB；LAN backward 46 ms / 0.000 MB；4G forward 1331 ms / 2.614 MB；4G backward 49 ms / 0.000 MB | [five_stages.csv:3](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L3) |
| §3.4 / II-2 | 五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms | 27,837 面，20,545.42 m²，133 剖面；LAN forward 255 ms / 2.736 MB；LAN backward 45 ms / 0.000 MB；4G forward 1390 ms / 2.736 MB；4G backward 61 ms / 0.000 MB | [five_stages.csv:4](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L4) |
| §3.4 / III-3 | 五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms | 30,644 面，22,412.21 m²，133 剖面；LAN forward 274 ms / 2.929 MB；LAN backward 50 ms / 0.000 MB；4G forward 1492 ms / 2.929 MB；4G backward 49 ms / 0.000 MB | [five_stages.csv:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L5) |
| §3.4 / IV-2 | 五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms | 49,677 面，31,376.72 m²，133 剖面；LAN forward 366 ms / 4.338 MB；4G forward 2183 ms / 4.338 MB | [five_stages.csv:6](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L6) |
| §3.4 / 跨施工步范围 | LAN 267–391 ms；4G 1.3–2.2 s；返回 41–51 ms；新步 2.6–4.3 MB | 新步 LAN 255–366 ms；模拟 4G 1.33–2.18 s；返回 LAN 41–50 ms、4G 40–61 ms；新步 2.61–4.34 MB。区间基于各步三次中位数。 | [five_stages.csv:2](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/five_stages.csv#L2) |
| 图 3 图题 / D | 17,004 面、6,418 m²、89,901 内部面 | 17,005 面、6,418.370 m²；开挖层剔除 85,214，外表面剔除 89,900 | [timings/D/1/build_report.json:80](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/timings/D/1/build_report.json#L80) |
| 图 4 / C 主表面 | 21,293 面 | 22,399 面，2,776,257 B | [case_numbers.jsonl:3](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L3) |
| 图 4 / D 主表面 | 20,293 面 | 20,294 面，2,248,234 B | [case_numbers.jsonl:4](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L4) |
| 图 4 / F 主表面 | 19,394 面 | 20,233 面，2,463,556 B | [case_numbers.jsonl:6](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/case_numbers.jsonl#L6) |
| 图 6 / C | 917,062 → 21,293 面，处理后 2.620 MB | 917,062 → 22,399 面，图中两文件 187.591 / 2.776 MB | [figure_check/Fig6_render.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/figure_check/Fig6_render.json#L1) |

## 几何与数值核验

默认缝宽容差为原始阶段包围盒对角线的百万分之一。例如，对角线为 100 m 时为 0.1 mm。这个量级给导出坐标的小偏移留出余量，单位换算时也相应缩放。它与局部网格尺寸无关；在特别大的模型中，作者应按最小需保留的实际裂隙宽度设定绝对上限。接触要求严格小于容差；等号按真实缝处理。整面覆盖试验补足五点采样可能遗漏的边角。不协调界面仍可出现 T 形网格边。

全部 25 个合成模型的面集都与参考对应。4 个不协调网格存在未细分的 T 形边；逐边统计为 nonconforming_2 12（参考 12）, shifted_2 28（参考 28）, nonconforming_3 16（参考 16）, shifted_3 36（参考 36）。面积和覆盖检查不能替代网格拓扑闭合检查。[T1_contacts/synthetic.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/synthetic.csv#L1)
- C 外表面 21,293 → 22,399 面，实际缝宽容差 0.00093950086 m；焊合参考 32,702 面，参考独有 10,395 面、103,750 m²，发布独有 92 面、45.3215 m²。[T1_contacts/C.json:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/C.json#L5)
  分类（面积指整面面积）(a) 10,395 面 / 103,750 m²；(b) 0 面 / 0 m²；(c) 0 面 / 0 m²。其中 (b) 未覆盖面积 0 m²。[T1_contacts/C_classification.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/C_classification.csv#L1)
- D 外表面 20,293 → 20,294 面，实际缝宽容差 0.00023941804 m；焊合参考 20,294 面，参考独有 0 面、0 m²，发布独有 0 面、0 m²。[T1_contacts/D.json:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/D.json#L5)
- F 外表面 19,394 → 20,233 面，实际缝宽容差 0.00093920195 m；焊合参考 29,962 面，参考独有 9,824 面、101,813 m²，发布独有 95 面、112.21 m²。[T1_contacts/F.json:5](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/F.json#L5)
  分类（面积指整面面积）(a) 9,822 面 / 101,813 m²；(b) 0 面 / 0 m²；(c) 2 面 / 0.417294 m²。其中 (b) 未覆盖面积 0 m²。[T1_contacts/F_classification.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/F_classification.csv#L1)

Abaqus 预算以角点线性化后的 VTU 为起点。r13 T5 的曲轴示例中，中间主应力相对完整二次 ODB 的最大误差 36.02% 色标跨度、RMS 1.00%；该简化单独报告。节点平均显示副本、类别与来源 ID 不参与定量预算。全零参考字段仅允许零误差。

单位检查中，两组非重力低梯度应力场（Pa 声明为 kPa、kPa 声明为 MPa）推得约 20 kN/m³，错配仍通过。独立实验为单位自检的局限提供了反例。T4 的无名无声明、显式矛盾和未支持顺序按预期拒绝，受支持的 Abaqus 别名可构建并验证。显式启用覆盖时，矛盾顺序可构建，独立验证仍报告矛盾并退出 1。

## 实验条件与交付

Windows 同机、同一 GPT 会话；正式构建与验证串行独立启动进程。三轮分别保留命令、退出码、时间、空闲内存和运行前 CPU 负载；未清除操作系统文件缓存。无 Linux 环境。ParaView 5.13.3 和 trame/browser 两列使用 r13、r6 已归档数据。控制量和随输出改变的体积均有来源记录。

修复文件按功能列示：草稿和工作台使用 inspect.py、workbench/src/lib/model.js；字段归属、别名和计算精度使用 fields.py、vtkxml.py、pipeline.py；单位状态使用 checks.py、pipeline.py；整面接触判据使用 geometry.py、config.py；预算使用 validate.py、config.py。算例 D 配置启用按连通区域保留剖面间断。Python 回归在 tests/test_release_contract.py、test_workbench.py 和 test_convert.py；Exodus 测试网格生成器修复了 HEX8 节点顺序。

C、F 的独立分类使用焊合参考三角形与容差带内相向面的投影交集面积；(a) 为整面覆盖，(b) 有真实露出，(c) 为其他情形。F 有两张参考面在焊合后顶点移动 4.24×10⁻⁵ m，按坐标键会落入参考独有。原始母单元和 Float32 顶点逐位核对分别定位到发布面 20144、20134，两张都保留在输出中。详细记录见 T1_contacts/F_native_face_check.json。面积单位 m²。诊断用的仅抽样算法曾把部分外露边带当作接触面，原始坐标与位置图保存在 T1_contacts/centre_samples_only。

论文计时均取 timings/，大模型最终安装包的核查取 scale_final/。preflight/、candidate/ 和几何修复的中间目录保留历次诊断。C、D、F 各图层在独立几何审核与正式三轮构建中的 SHA-256 逐一相同，见 [T1_contacts/timed_product_identity.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/timed_product_identity.json#L1)。正式输入清单见 [source_check.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/source_check.csv#L1)；生成表 1 时逐案断言输入 SHA-256、字节数和单元数与 r13 相同。

作为与旧版探针列的直接对照，保留的全体积 vtkProbeFilter 位移统计最大差为 2.347385e-06 m（F / Y_Disp）。不连续边界处体积定位器可能选择另一侧。来源边预算另外采用已知母单元和独立插值。[volume_probe.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/volume_probe.csv#L1)

各阶段共有 2 个字段记录超过最初提出的 1e-5。最终上限为 5e-5；三类逐字段最大值均在上限内。[precision_summary.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/precision_summary.json#L1)
| 算例 | 阶段 | 字段 | 归一化最大误差 |
|---|---|---|---|
| C | slopemodel | X_Disp | 1.034972e-05 |
| C | slopemodel | Z_Disp | 1.045284e-05 |

## r13 回归对照

T1 共 25 个解析或焊合参考的合成网格。逐面多删、少删数发生变化的模型为 gap_1e-05, gap_0.0001, gap_0.001, gap_0.01, gap_0.01999, gap_0.02。薄层和非协调网格边数见原始 CSV。[T1_contacts/synthetic.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/synthetic.csv#L1)

T3 相同 81 个场与单位组合中，18 个改变了判定。r13 为 17 一致、46 警告、18 无法判定。算例 A 的开挖重分布场垂直梯度拟合度不足，标为无法判定。[T3_units/matrix.csv:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T3_units/matrix.csv#L1)


独立覆盖核对还定位到 C 单元 364627（参考面 26347）。允许同一单元的反向面参与时，几何上会掩盖 2.128368e-05 m² 的实际外露边缘。v0.2.1 的法向检测、整三角形检测和多邻面覆盖均排除同一源单元；原始位置和放大图保存在 same_owner_allowed。[T1_contacts/same_owner_allowed/C_coverage_trace.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/T1_contacts/same_owner_allowed/C_coverage_trace.json#L1)
| T4 输入 | r13 构建退出码 | v0.2.1 构建退出码 | v0.2.1 验证退出码 |
|---|---|---|---|
| original | 0 | 0 | 0 |
| swap | 0 | 0 | 0 |
| arbitrary | 2 | 2 | — |
| missing | 2 | 2 | — |
| contradiction | 2 | 2 | — |
| explicit_override | 0 | 0 | 1 |
| abaqus_alias | 2 | 0 | 0 |
| alias_declared | 2 | 0 | 0 |
| alias_override | 0 | 0 | 0 |
| lowercase | 0 | 0 | 0 |
| unnamed_declared | 0 | 0 | 0 |

## 图件核对

按 r11 原相机重新渲染并对齐像素，归档更新的图为 Fig3, Fig4, Fig6。保留 Turbo、16.5 cm 印刷宽度和 600 dpi。图 3 为稿件的工作台图。图 6 的通用网格与 §3.2 的紧凑 VTP 使用不同字段和序列化选项，分别引用各自实际文件字节数。[figure_check/print_check.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/figure_check/print_check.json#L1)

图 4 原相机下每个面板 RGB 最大通道差超过 16/255 的像素占比为 A: 0.0000%, B: 0.0000%, C: 0.0117%, D: 0.0521%, E: 0.0000%, F: 0.0424%。[figure_check/comparison.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/figure_check/comparison.json#L1)

T9 的 4,999,700 单元输入采用自动保留外表面。r13 完整验证退出 1，v0.2.1 完整验证退出 0。74 个源对齐数组中逐位核对失败 0 个。[scale_final/5M/1/validate/validation_summary.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/scale_final/5M/1/validate/validation_summary.json#L1)

发布合并前 PR 通过 8 项 GitHub Actions 检查。合并后前两次 CI 的 macOS arm64 / Python 3.12 因托管服务容量未获分配执行器，未执行测试；其余 7 项成功。第三次查询到 main CI 状态 completed / success。[release_tests/main_ci.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/release_tests/main_ci.json#L1) [release_tests/main_ci_attempt1_annotations.json:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/release_tests/main_ci_attempt1_annotations.json#L1)
本地 Python 的 21 条警告来自 VTK 9.5 对 vtkIdFilter 的弃用提示。[release_tests/warning_details.log:1](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/release_tests/warning_details.log#L1)

## Release 与归档

[GitHub Release](https://github.com/kuonijiwa/Sim2Web/releases/tag/v0.2.1)。版本 DOI [10.5281/zenodo.24939556](https://doi.org/10.5281/zenodo.24939556)。

## 需要作者决定的事项

默认上限 5e-5 已实施，软件侧没有待批的发布决定。请作者确认正文 §3.3 如何同时呈现来源边误差预算与全体积探针的差异，并保留各字段实际最大值。涉及贯通节理的论述应区分几何覆盖和逐边闭合；单位检查只能说明与自重梯度相容。请依据表中的新测量替换正文、英文表格和图题，区分完整输出和抽样输出。
