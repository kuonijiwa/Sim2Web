# B1、C4 与 B2 的原始出处

访问日期 2026-12-13。下表区分手册约定与本次输入的实测属性。命令语法中的 b 是布尔值，s 是槽名。

|软件 / 手册与章节|关键摘录|结论与读取方式|
|---|---|---|
|[FLAC3D 7.0 · Zone Commands · zone vtk](https://docs.itascacg.com/flac3d700/flac3d/zone/doc/manual/zone_manual/zone_commands/cmd_zone.vtk.html)、[9.0 同章](https://docs.itascasoftware.com/itasca900/flac3d/zone/doc/manual/zone_manual/zone_commands/cmd_zone.vtk.html)|`zone vtk` 的 `groups b <slot s>`，7.0 “include group assignments to zones in the slot s in the vtk file”，9.0 “Include group assignments to zones in the slot s in the vtk file.”|支持 zone group。stress 说明是 “average stresses in each zone.”，该命令页未指定六列顺序。A、B、D 实际 XX YY ZZ XY XZ YZ，A/B 配置声明并检查，D 读文件。|
|[3DEC 7.0 · Block Commands · block vtk](https://docs.itascacg.com/3dec700/3dec/block/doc/manual/block_manual/block_commands/block/cmd_block.vtk.html)、[9.0 同章](https://docs.itascacg.com/itasca900/3dec/block/doc/manual/block_manual/block_commands/block/cmd_block.vtk.html)|`block vtk` 的 `groups b <slot s>`，两版均为 “include group assignments to zones int the slot s in the vtk file” （原文 int）|有分组选项，手册明确的是 zones。未找到可据此保证直接写出 block group 的说明。stress 同样只说 “average stresses in each zone.”。C、F 文件均为 XX YY ZZ XY XZ YZ，C 配置核对，F 读取名称。|
|[Abaqus 2025 · Writing field output data](https://docs.software.vt.edu/abaqusv2025/English/SIMACAECMDRefMap/simacmd-c-odbintrowritefieldpyc.htm)|“TENSOR_3D_FULL 11, 22, 33, 12, 13, 23”|这是完整三维张量的表项。实际为 2020 ODB，按 S 的 componentLabels 映射 S11 S22 S33 S12 S13 S23 到 XX YY ZZ XY XZ YZ，见 [导出日志](export/crankshaft_subdivide.log)。|
|[OpenGeoSys 6.5.9 · OGS Conventions · Symmetric tensors and Kelvin mapping](https://www.opengeosys.org/6.5.9/docs/userguide/basics/conventions/)|“The input and output of symmetric tensors consists of the full (symmetric) tensor elements (without the factor $\\sqrt{2}$), retaining the same order.”|sigma 输出 XX YY ZZ XY YZ XZ。E 无列名，使用配置显式声明，见 [简单剪切说明](../../../examples/ogs_slope/sim2web.yaml)。|
|[MOOSE 2024-03-08 · SolidMechanics · generate_output](https://mooseframework.inl.gov/releases/moose/2024-03-08/syntax/Physics/SolidMechanics/Dynamic/index.html)|“Add scalar quantity output for stress and/or strain”|输出为具名标量，未规定所有 Exodus 的列顺序。H 的 [2024-02-28 样例](../../../examples/moose_elastic_patch/README.md) 含 stress_xx、stress_yy、stress_zz、stress_xy、stress_yz、stress_zx，convert 按后缀组装并写分量名。|
|[CDP · Network.emulateNetworkConditions](https://chromedevtools.github.io/devtools-protocol/tot/Network/)|“WebRTC packet loss (percent, 0-100).”|Chrome 接受 packetLoss，HTTP 静态资源不在这一参数声明的范围内。未将请求中断视作 1% 丢包测试。|

[VTU 实测记录](inventory.json) · [顺序解析](../../../src/sim2web/config.py) · [ODB 导出](../../../tools/abaqus_odb_to_vtu.py) · [Exodus 转换](../../../src/sim2web/convert.py)
