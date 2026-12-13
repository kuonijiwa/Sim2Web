# Sim2Web r16 — 块体接触面快速模式

| 论文位置 / 工况 | r14（v0.2.1） | r16（v0.2.2） | 原始记录 |
|---|---:|---:|---|
| C / 主表面面数 | 22399 | 22219 | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 主表面 MB | 2.776257 | 2.749433 | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 外表面 / 源文件 | 2.856% | 2.828% | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 剖面数 | 151 | 151 | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 完整包 MB | 134.008 [134.008–134.008] | 133.981 [133.981–133.981] | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 构建 s | 924.43 [899.38–1039.19] | 118.95 [118.67–129.53] | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 完整验证 s | 119.57 [114.50–134.31] | 137.91 [125.11–142.95] | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 构建及完整验证 s | 1044.00 [1013.88–1173.50] | 256.58 [244.05–272.47] | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 抽样验证 s | 19.32 [17.67–21.64] | 20.60 [19.50–21.45] | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 操作数 | 20 | 21 | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 与重排 ParaView 最大差 MPa | 3.767e-06 | 3.767e-06 | r14、r16 的 timings/C/1–3，comparison 或 geometry、actions |
| C / 焊接参考 (b) 面数；实际外露 m² | 0；0.000000 | 178；10.662706 | r14 T1_contacts/C_classification.json，r16 geometry/C_categories.json |
| C / 构建加速比 | 1.00× | 7.77× | 同机两版各 3 次构建的中位数之比 |
| F / 主表面面数 | 20233 | 20084 | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 主表面 MB | 2.463556 | 2.443576 | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 外表面 / 源文件 | 3.286% | 3.259% | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 剖面数 | 150 | 150 | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 完整包 MB | 112.049 [112.049–112.049] | 112.029 [112.029–112.029] | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 构建 s | 791.94 [790.91–817.04] | 106.71 [101.10–107.09] | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 完整验证 s | 74.95 [74.64–77.76] | 94.21 [81.07–107.33] | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 构建及完整验证 s | 866.89 [865.54–894.80] | 201.29 [187.78–208.42] | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 抽样验证 s | 12.75 [12.50–12.88] | 15.60 [13.57–15.93] | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 操作数 | 17 | 18 | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 与重排 ParaView 最大差 MPa | 1.419e-05 | 1.419e-05 | r14、r16 的 timings/F/1–3，comparison 或 geometry、actions |
| F / 焊接参考 (b) 面数；实际外露 m² | 0；0.000000 | 147；8.076443 | r14 T1_contacts/F_classification.json，r16 geometry/F_categories.json |
| F / 构建加速比 | 1.00× | 7.42× | 同机两版各 3 次构建的中位数之比 |
| 表 3 / A–F 主表面缩减范围 | 87.64–97.82% | 87.64–97.82% | r14 的 A/B/D/E 和 r16 的 C/F 原始字节 |

## Release

候选版本 **0.2.2**。作者要求先审阅本报告，main、v0.2.2 标签、GitHub Release 和 Zenodo 版本 DOI 均待发布决定。当前公开版本为 [v0.2.1](https://github.com/kuonijiwa/Sim2Web/releases/tag/v0.2.1)，其 DOI 为 [10.5281/zenodo.24939556](https://doi.org/10.5281/zenodo.24939556)。本报告中 r16 的测量绑定到候选 wheel SHA-256：9019bdc2837b57a132cbe56d9251adbbabeba8b33f51e9b7e91f8216ce5d75e8

## Table 2. Sim2Web on Windows

| Case | Build (s) | Full validation (s) | Build + full validation (s) | Sampled validation (s) | Actions | Max. principal stress difference vs reordered ParaView (MPa) |
|---|---:|---:|---:|---:|---:|---:|
| C | 118.95 [118.67–129.53] | 137.91 [125.11–142.95] | 256.58 [244.05–272.47] | 20.60 [19.50–21.45] | 21 | 3.767e-06 |
| F | 106.71 [101.10–107.09] | 94.21 [81.07–107.33] | 201.29 [187.78–208.42] | 15.60 [13.57–15.93] | 18 | 1.419e-05 |

Three sequential trials. Brackets give the observed range. The combined time is calculated within each trial. Sampled validation checks interpolation on every tenth section as in r14 (see CLI arguments).

## Table 3. Size and build time

| Case | Source (MB) | Exterior faces | Exterior (MB) | Reduction | Sections | Package (MB) | Windows build (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| C | 97.225 | 22219 | 2.749 | 97.172% | 151 | 133.981 [133.981–133.981] | 118.95 [118.67–129.53] |
| F | 74.976 | 20084 | 2.444 | 96.741% | 150 | 112.029 [112.029–112.029] | 106.71 [101.10–107.09] |

Decimal MB. A, B, D and E retain the r14 timing estimates.

## 几何差异

### 算例 C

full 22,399 面，sampled 22,219 面，净变化 -180。以 full 外表面积 1025423.256260 m² 为分母。

| 相对 full | 面数 | 整面面积 m² | 占 full 外表面积 |
|---|---:|---:|---:|
| 多删 | 180 | 603.869774 | 0.058890% |
| 少删 | 0 | 0.000000 | 0.000000% |

焊接参考独有 10573 面，发布结果独有 90 面（44.655227 m²）。后者逐面距同源单元焊接面和原生面的距离见 geometry/C_product_only.json。

| 参考独有面类别 | 面数 | 整面面积 m² | 未覆盖面积 m² |
|---|---:|---:|---:|
| a 不协调接触 | 10395 | 103749.653812 | 0.000000 |
| b 含真实外露部分，误删 | 178 | 603.204575 | 10.662706 |
| c 其他，见同源顶点复核 | 0 | 0.000000 | 0.000000 |

独立核对原始未焊接源面（源坐标下的投影面积）。同一面内可同时存在接触与外露部分。

| 比较方向 | 完全覆盖面数 / 整面面积 m² | 含外露部分面数 / 整面面积 m² | 其中实际外露面积 m² |
|---|---:|---:|---:|
| sampled 比 full 多删 | 0 / 0.000000 | 180 / 603.870822 | 10.727849 |
| sampled 发布独有，相对于焊接参考 | 10 / 7.107339 | 80 / 37.548439 | 31.973925 |

### 算例 F

full 20,233 面，sampled 20,084 面，净变化 -149。以 full 外表面积 1021609.376197 m² 为分母。

| 相对 full | 面数 | 整面面积 m² | 占 full 外表面积 |
|---|---:|---:|---:|
| 多删 | 149 | 701.450207 | 0.068661% |
| 少删 | 0 | 0.000000 | 0.000000% |

焊接参考独有 9971 面，发布结果独有 93 面（111.534780 m²）。后者逐面距同源单元焊接面和原生面的距离见 geometry/F_product_only.json。

| 参考独有面类别 | 面数 | 整面面积 m² | 未覆盖面积 m² |
|---|---:|---:|---:|
| a 不协调接触 | 9822 | 101813.067156 | 0.000000 |
| b 含真实外露部分，误删 | 147 | 700.775125 | 8.076443 |
| c 其他，见同源顶点复核 | 2 | 0.417294 | 0.289084 |

独立核对原始未焊接源面（源坐标下的投影面积）。同一面内可同时存在接触与外露部分。

| 比较方向 | 完全覆盖面数 / 整面面积 m² | 含外露部分面数 / 整面面积 m² | 其中实际外露面积 m² |
|---|---:|---:|---:|
| sampled 比 full 多删 | 0 / 0.000000 | 149 / 701.450561 | 8.160426 |
| sampled 发布独有，相对于焊接参考 | 10 / 7.646784 | 83 / 103.887862 | 91.587438 |

## 完整验证的字段误差预算

| Case | Group | Field | Max. relative error (3 trials) |
|---|---|---|---:|
| C | derived | Stress_Max_Principal | 4.6761415e-08 |
| C | derived | Stress_Mid_Principal | 2.3033591e-08 |
| C | derived | Stress_Min_Principal | 1.7831822e-08 |
| C | derived | TotalDisplacement | 2.816763e-08 |
| C | direct | Stress_XX | 1.5619199e-08 |
| C | direct | Stress_YY | 2.4753684e-08 |
| C | direct | Stress_ZZ | 3.0032448e-08 |
| C | direct | X_Disp | 5.0219532e-08 |
| C | direct | Y_Disp | 3.4653748e-08 |
| C | direct | Z_Disp | 3.4091291e-08 |
| C | section_interpolation | TotalDisplacement | 9.2952812e-06 |
| C | section_interpolation | X_Disp | 1.0349718e-05 |
| C | section_interpolation | Y_Disp | 4.9152834e-06 |
| C | section_interpolation | Z_Disp | 1.0452836e-05 |
| F | derived | Stress_Max_Principal | 1.1140973e-08 |
| F | derived | Stress_Mid_Principal | 3.9466995e-08 |
| F | derived | Stress_Min_Principal | 3.1386175e-08 |
| F | derived | TotalDisplacement | 3.1795473e-08 |
| F | direct | Stress_XX | 3.6590247e-08 |
| F | direct | Stress_YY | 2.6355127e-08 |
| F | direct | Stress_ZZ | 4.7313381e-08 |
| F | direct | X_Disp | 2.6860386e-08 |
| F | direct | Y_Disp | 4.7501959e-08 |
| F | direct | Z_Disp | 2.8735564e-08 |
| F | section_interpolation | TotalDisplacement | 2.0443045e-06 |
| F | section_interpolation | X_Disp | 2.5494717e-06 |
| F | section_interpolation | Y_Disp | 1.5330239e-06 |
| F | section_interpolation | Z_Disp | 4.4458753e-06 |

## 版本、复现与兼容性

检查 v0.2.1 的 config.py、geometry.py 和 CONFIGURATION.md 后确认，这一版本的 geometric 路径在采样命中后总会运行投影覆盖核验。coincident 只剔除顶点完全一致且方向相反的面。v0.2.2 新增 geometry.contact_coverage，默认 full，只有 C、F 的示例显式选择 sampled。距离上限仍严格排除等于容差的边界；各施工步的实际模式与容差见 build_report.json。

候选 wheel 的 SHA-256 见 package/wheel_hash.json。Windows 工作站配置见 workstation.json；三轮按 C、F 顺序串行，保持 ChatGPT 会话，记录每个独立进程前的 CPU 使用率、可用内存、命令、耗时和退出码。计时包含 CLI 启动，保留操作系统文件缓存。操作数相对 inspect 草稿按独立设置逐项计数，两例各增加一次覆盖模式选择（actions/）。ParaView 使用 r13 归档的重排源单元原生结果，按 Source_Cell_ID 比较当前所有表面及剖面。

| 默认 full 的算例 | 完全相同的 VTP / 比较数 | 其他发生变化的文件 |
|---|---:|---|
| A | 133 / 133 | model_cache/build_report.json, model_cache/index.json |
| B | 156 / 156 | model_cache/build_report.json, model_cache/index.json |
| D | 114 / 114 | model_cache/build_report.json, model_cache/index.json, validation/validation_summary.json |
| E | 31 / 31 | model_cache/build_report.json, model_cache/index.json |

逐文件哈希、索引与构建报告的逐字段差异见 compatibility/。索引携带生成器版本；config_sha256 也包含本次独立输出目录覆盖项。报告记录本次运行时间及选用的覆盖模式。D 旧目录中的 validation/validation_summary.json 是 r14 图件脚本另行复制的验证摘要（figure_check/capture.py），新建站点只执行了构建。

## 回归与使用边界

Python 常规 73 项、查看器 8 项、工作台 7 项、真实数据 8 项分别通过。Python 常规命令跳过的 8 项在真实数据命令中单独执行。见 tests/ 中的命令、退出码和日志。

25 个 T1 合成模型逐面计数均为多删 0、少删 0。逐模型面积、边共享计数见 T1/synthetic.csv，逐面对应见 T1/face_pairs.csv。另设精确可表示的 0.125 容差，分别测试缝宽 0、0.0625、0.125、0.25，后两种缝宽的两张缝面均保留。单独构造的局部接触案例有完整外露窄边，full 删除 1 面、sampled 删除 2 面。

两种模式共用中心及中心至各顶点中点的邻接测试，三角形共 4 点、四边形共 5 点，均排除同一单元。sampled 省略后续投影覆盖，未采到的外露部分可能与其余面一起被整面删除。分类中区分被删整面面积与真正未被对面覆盖的面积。焊接参考容差为 1e-7，比较多边形顶点集合及重数；几何焊接可移动顶点，另用原生单元和顶点核对。

## 图件

Fig. 4 与 Fig. 6 沿用 r14 机位、Turbo 色谱及版面。复核图 4 的 C/F 分图、图 6 的整体与细部图，像素差见 figures/pixels.json。图 4 沿用 r14 的可见差异判据（RGB 任一通道差值大于 16 的像素比例大于 0.01%）。图 6 标题直接标注面数，随实际面数更新。

- 图 4 算例 C，83 / 7,056,000 个像素超过 16 级阈值（0.00118%），保留原图。
- 图 4 算例 F，296 / 7,056,000 个像素超过 16 级阈值（0.00420%），保留原图。
- 图 6 顶部图注，通用表面 917,062 面 / 187.6 MB；快速模式 22,219 面 / 2.7 MB（精确值 2,749,433 字节）。
- 图 6，3898 × 2651 px，600 dpi，16.5 cm。

## 原始记录索引

- C：[r14 三轮原始数据](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r14/paper_evidence/r14/timings/C)，[r16 三轮数据与每字段误差](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/timings/C)，[逐面差异及主应力](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/geometry)，[操作逐项清单](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/actions/C.json)。
- F：[r14 三轮原始数据](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r14/paper_evidence/r14/timings/F)，[r16 三轮数据与每字段误差](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/timings/F)，[逐面差异及主应力](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/geometry)，[操作逐项清单](https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/actions/F.json)。

## 复现顺序

在单独的 evidence/r14 检出中保留 r14 实测目录。设置 R14_REPO 指向该检出，R14_SCRATCH 指向其已归档的站点，R16_SCRATCH 指向新的临时目录。Python 环境使用当前候选 wheel，三个根目录及 Python 的实际路径见各命令原始记录。

1. 在仓库根目录运行 python paper_evidence/r16/run.py suites。该命令分别运行常规、查看器、工作台、25 个 T1 合成模型及真实数据测试。
2. 运行 python paper_evidence/r16/run.py compare，核对 A、B、D、E 的整包文件清单与 VTP 哈希。
3. 运行 python paper_evidence/r16/run.py timings，交替串行运行 C、F 三轮。
4. 运行 python paper_evidence/r16/analysis.py compare 和 python paper_evidence/r16/actions.py，生成逐面、字段及操作清单。独立的 ParaView 原始数组沿用 r13 的归档。
5. 运行 python paper_evidence/r16/figures.py 核对图件，随后运行 python paper_evidence/r16/report.py 汇总。
