# 分量顺序

输入是非对称排列的六个独立分量，组成一个对称应力张量。底层数值为 XX = −19、YY = −12、ZZ = −2、XY = 3、XZ = 7、YZ = 1。每种情况使用实际 CLI 构建；读取写出的外表面 VTP 的三个主应力。以未置换的输出为逐位可表示的 Float32 数值基准，错误输入检查进程退出码和原始错误文本。见 `builds.json`。

| 求解器 | VTU 分量名 | 发布过程 | 源码 |
|---|---|---|---|
| FLAC3D（A、B、D） | XX YY ZZ XY XZ YZ | A、B 配置声明并与文件核对；D 从文件读取 | `config.py::resolve_stress_order` |
| 3DEC（C、F） | XX YY ZZ XY XZ YZ | C 声明并核对；F 从文件读取 | 同上 |
| Abaqus（G） | XX YY ZZ XY XZ YZ | ODB 的 S11 等由导出脚本映射为轴名，再读取 VTU | `tools/abaqus_odb_to_vtu.py::main` 中的 comp_map |
| OpenGeoSys（E） | 无分量名 | 配置显式声明 XX YY ZZ XY YZ XZ；配置注释记载独立简单剪切试验 | `examples/ogs_slope/sim2web.yaml` |
| MOOSE（H） | XX YY ZZ XY YZ ZX | convert 按源分量后缀组装，写入轴名，再从 VTU 读取 | `src/sim2web/convert.py`、`vtkxml.py::component_names` |

`config.py::STRESS_ORDERS` 只接受三个序列。允许的两种剪切列互换产生相同结果；任意逆序即使带完整轴名也会拒绝。小写轴名会转大写。直接写 S11 等别名的 VTU 会被默认构建器拒绝。缺名时可由作者显式声明。冲突默认报错；显式关闭核对可得到不同的数值。独立验证器仍检查名称冲突。

构建与生成草稿应分别表述。构建默认要求有效元数据或声明。`inspect.py::draft_config` 对无名应力数组会预填 Itasca 顺序并标 REVIEW；`inspect_vtu` 在没有 ZZ 名称时还会默认用第三列作单位提示。因此“在任何情况下从不猜测顺序”没有依据。建议把草稿改为需要用户选择的状态，再另行评估兼容性。A–H 的实际文件或已声明顺序见各算例 `T0_precision/*_source.json`。


基线 16dc5bb 的可定位源码：[配置白名单及入口](../../../src/sim2web/config.py#L262)、[VTU 轴名规范化](../../../src/sim2web/vtkxml.py#L35)、[草稿的缺名候选](../../../src/sim2web/inspect.py#L63)、[独立验证器](../../../src/sim2web/validate.py#L39)、[Abaqus 别名映射](../../../tools/abaqus_odb_to_vtu.py#L128)、[OpenGeoSys 剪切试验说明及声明](../../../examples/ogs_slope/sim2web.yaml#L21)、[MOOSE 分量组装](../../../src/sim2web/convert.py#L199)。

单单元试验另暴露独立缺陷。读取 N×6 的 PyVista 数组并写回其列视图时，N=1 的视图仍附着六分量 VTK 对象，正应力数组被写成六分量。相同数据显式转为独立一维 NumPy 副本后，VTK 分量数由 6 变为 1。N=2、3 的两种合法顺序都通过全量验证，正应力与主应力均与基准序列相同。N=1 的两种顺序虽然给出相同特征值，整个定量产品未通过验证。见 [最小复现](singleton.py) 和 [逐案原始数据](singleton.json)。强制使用显式顺序处理 S11 别名可以构建，但独立验证退出 2 并报告 S11；应先规范化别名。
