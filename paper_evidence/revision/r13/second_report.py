"""Tabulate Windows browser and scale trials. Never convert a failed startup into a speed."""
from pathlib import Path
import json,statistics
root=Path(__file__).parent
def get(path,default=None):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else default
def med(a):
    return f"{statistics.median(a):.2f} [{min(a):.2f}, {max(a):.2f}]" if a else "未测"
lines=["### T7 · Windows 冷缓存浏览器","","| 算例 | 浏览器 | 成功 / 尝试 | 首帧 ms | 未缓存切换 ms | 扫查 JS 堆峰值 MiB | 进程树工作集峰值 MiB |", "|---|---|---:|---|---|---|---|"]
b=root/"T7_browsers"
for k in "AC":
    for e in ["Chrome","Edge","Firefox"]:
        runs=get(b/(k+"_"+e+".json"),[])
        ok=[r for r in runs if not r.get("error") and r.get("switches")]
        switches=[[x["ms"] for x in r["switches"] if not x["cached"]] for r in ok]
        data=[k,e,f"{len(ok)} / {len(runs)}",med([r["first_ms"] for r in ok]),med([statistics.median(s) for s in switches if s]),med([r["sampled_peak_js_heap_bytes"]/2**20 for r in ok if r.get("sampled_peak_js_heap_bytes")]),med([r["process_memory"]["sampled_peak_sum_working_sets_bytes"]/2**20 for r in ok if r.get("process_memory",{}).get("sampled_peak_sum_working_sets_bytes")])]
        lines.append("| "+" | ".join(data)+" |")
lines+=["","| 算例 | 浏览器与同例 Chrome 比较 | 任意 RGB 差异 | 任一通道差 > 8/255 | 中央模型前景任意差 | 初始渲染字段与索引一致 |","|---|---|---:|---:|---:|---|"]
for r in get(b/"pixels.json",[]):
    lines.append(f"| {r['case']} | {r['browser']} | {r['different_rgb_fraction']:.3%} | {r['over_8_levels_fraction']:.3%} | {r.get('central_foreground_difference',0):.3%} | {r['field_matches_index']} |")
lines+=["","原始记录中同时保存了各 actor 的数组、关联及数据范围。中央模型前景采用视口宽度 28%–80%、高度 5%–95% 的公共矩形，取两图任一通道低于 240 的像素。该指标避开侧栏和图例，只代表该区域。Chrome 在 A 的一次新页面创建时意外关闭，保留原尝试后用新配置重试至三轮成功。"]
lines+=["","冷缓存首图、严格像素比较和 JS 堆采样的定义见 [浏览器方法](T7_browsers/README.md)。浏览器无法正常启动或绘制时，不给出像素一致性结论。Linux 与 macOS 未测。","","### T8 · Linux 网络条件","","本机 WSL 命令退出 1，作者确认没有 Linux 环境。没有 tc netem 或 nginx 共享出口的有效测量。参见 [条件矩阵及复测设计](T8_network/README.md) 和 [环境记录](T8_network/environment.json)。","","### T9 · 更大六面体模型","","| 模型 | 单元 | 文件 MB | 构建成功 / 尝试 | 已成功构建 s | 所有尝试峰值工作集 GiB |","|---|---:|---:|---:|---|---|"]
scale=root/"T9_scale"
for k in ("5M","10M"):
    src=get(scale/(k+"_source.json"),{});runs=[r for i in (1,2,3) if (r:=get(scale/(k+"_"+str(i)+"_build.json")))]
    ok=[r for r in runs if r["exit_code"]==0]
    lines.append(f"| {k} | {src.get('cells','未测')} | {src.get('bytes',0)/1e6:.2f} | {len(ok)} / {len(runs)} | {med([r['seconds'] for r in ok])} | {med([r['peak_child_working_set']/2**30 for r in runs])} |")
for k in ("5M","10M"):
    builds=[r for i in (1,2,3) if (r:=get(scale/(k+"_"+str(i)+"_build.json")))]
    ok=[r for r in builds if r["exit_code"]==0]
    if not ok:
        lines+=["",f"{k} 的下游指标未测。已记录试次退出码 {[r['exit_code'] for r in builds]}。"]
        stopped=[r for r in builds if r.get("stop_reason")]
        if stopped:
            lines.append(f"工作站剩余可提交内存低于 768 MiB，基准脚本终止了 {len(stopped)} 次构建。至停止耗时 {med([r['seconds'] for r in stopped])} s，子进程提交峰值 {med([r['peak_child_commit']/2**30 for r in stopped])} GiB，剩余可提交内存最低观测值 {med([r['minimum_available_commit']/2**20 for r in stopped])} MiB。未观测到操作系统拒绝分配或 Python 抛出 MemoryError。")
        continue
    r=ok[0]
    lines+=["",f"{k} 主表面 {r['primary']/1e6:.3f} MB，{r['sections']} 个剖面，完整包 {statistics.median(q['total_bytes'] for q in ok)/1e6:.3f} MB（三轮字节范围 {min(q['total_bytes'] for q in ok)}–{max(q['total_bytes'] for q in ok)}，含带计时的 build_report.json）。"]
    for name in ["validate","sample"]:
        runs=[r for i in (1,2,3) if (r:=get(scale/(k+"_"+str(i)+"_"+name+".json")))]
        lines.append(f"{k} {name} 用时 {med([r['seconds'] for r in runs])} s，退出码 {[r['exit_code'] for r in runs]}。耗时包括实际运行后报告验证失败的试次。")
    browsers=[r for i in (1,2,3) if (r:=get(scale/(k+"_"+str(i)+"_Chrome.json")))]
    br=[v for r in browsers for v in r if not v.get("error") and v.get("switches")]
    lines.append(f"浏览器首帧 {med([r['first_ms'] for r in br])} ms，切换中位数 {med([statistics.median(x['ms'] for x in r['switches'] if not x['cached']) for r in br])} ms。")
    lines.append(f"剖面扫查实际采样的 JS 堆峰值 {med([r['sampled_peak_js_heap_bytes']/2**20 for r in br if r.get('sampled_peak_js_heap_bytes')])} MiB。")
    lines.append(f"浏览器进程树采样峰值工作集 {med([r['process_memory']['sampled_peak_sum_working_sets_bytes']/2**20 for r in br if r.get('process_memory',{}).get('sampled_peak_sum_working_sets_bytes')])} MiB。")
diag=get(scale/"10M_diagnostic.json",{})
if diag:
    lines.append(f"额外诊断复测退出码 {diag['exit_code']}，详见 [实时栈和构建阶段记录](T9_scale/10M_diagnostic.log)。最后一次采样栈位于生成显示点场的 cell_data_to_point_data，随后日志记下 internal faces: auto -> keep；停止时输出目录中有 {len(diag['completed_files'])} 个文件。采样间隔为 2 秒，无法确定具体分配调用。此复测不计入三轮统计。")
norm=get(scale/"float32_norm.json",[])
if norm:
    lines.append(f"512 单元复现样本中，两层 {sum(r['points'] for r in norm)} 个表面点读数有 {sum(r['mismatches_vs_f64_norm_rounded'] for r in norm)} 个位移模量与独立校验器不相等，最大 {max(r['max_ulp'] for r in norm)} ULP；与 Float32 输入上直接计算的范数相比差异数为 {sum(r['mismatches_vs_native_f32_norm'] for r in norm)}。构建器与验证器的计算精度不同，既有 A–H 的 VTU 是 Float64，故这项问题不能从原算例测试中发现。")
for key in ("5M","10M"):
    evidence=get(scale/(key+"_norm.json"),[])
    if evidence:lines.append(f"{key} 外表面和开挖面上共有 {sum(r['mismatches_vs_f64_norm_rounded'] for r in evidence)} / {sum(r['points'] for r in evidence)} 个位移模量与 Float64 参考舍入不一致，最大 {max(r['max_ulp'] for r in evidence)} ULP。")
lines+=["","[生成器、资源停止判据和记录](T9_scale/README.md)。","","### T10 · 极值显示与定位",""]
legend=get(root/"T10_extrema"/"C_Chrome.json",[])
if legend and legend[0].get("legend"):
    lines.append("算例 C 的实际百分位图例文字："+legend[0]["legend"].replace("\n"," · ")+"。")
    if legend[0].get("pick"):lines.append("拾取示例的来源单元为 "+str(legend[0]["pick"].get("sourceCell"))+"。")
    rng=legend[0].get("indexed_stage_range",{})
    if rng:lines.append(f"字段 {legend[0]['field']}，发布范围 {rng['min']:.6g} 至 {rng['max']:.6g}；P5–P95 为 {rng['p5']:.6g} 至 {rng['p95']:.6g}。")
    lines+=["","[百分位色标与点选截图](T10_extrema/percentiles_probe.png)，[全范围图例](T10_extrema/full_range.png)。"]
lines+=["","[现有功能与开发估算](T10_extrema/README.md)。当前图例显示所选范围端点，不能通过端点导航到空间极值。建议的 3–5 人日为开发估算，本轮未实施。"]
(root/"second_group.md").write_text("\n".join(lines)+"\n",encoding="utf8")
