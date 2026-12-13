"""Compose the author report from versioned raw records, with line references."""
import csv,json,re
from pathlib import Path
from statistics import median
from common import HERE, ROOT, save
from tables import table,read,med
def rows(p):
    with (HERE/p).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def ref(file, line=1):
    return f"[{file}:{line}](https://github.com/kuonijiwa/Sim2Web/blob/evidence/r14/paper_evidence/r14/{file}#L{line})"
def locate(path, token):
    lines=(HERE/path).read_text(encoding="utf-8-sig").splitlines()
    return ref(path,next(i for i,line in enumerate(lines,1) if token in line))
def build():
    num=[json.loads(x) for x in (HERE/"case_numbers.jsonl").read_text(encoding="utf8").splitlines()]
    p=read(HERE/"precision_summary.json"); scale=read(HERE/"scale_final/5M/1/validate/validation_summary.json")
    s=next(iter(scale["stages"].values())); unit=rows("T3_units/matrix.csv")
    syn=rows("T1_contacts/synthetic.csv");br=read(HERE/"web/render_checks.json");power=read(HERE/"web/sensitivity_counts.json")
    fix=[
        ["无名张量的草稿","order 留空并提示必填；工作台要求选择，inspect 不推测 ZZ","CLI 草稿拒绝 + 工作台回归","通过"],
        ["单单元标量","独立一维数组写入，直接分量保持标量","一至三个单元、两种排列、构建和 validate","通过"],
        ["派生量精度","用 Float64 计算模长和主应力，再写 Float32","两种源类型；512 和 4,999,700 单元全验和抽验",f"大模型 {s['exact_mismatches']} 个逐位不匹配"],
        ["单位自检","打印 consistent / inconsistent / indeterminate、原因和等效重度","81 种真实/声明单位及应力场组合",f"{sum(i['result']=='pass' for i in unit)} 一致，{sum(i['result']=='warning' for i in unit)} 警告，{sum(i['result']=='indeterminate' for i in unit)} 无法判定"],
        ["窄缝与部分覆盖","绝对间距上限、相向绕序、法向采样、容差带内整面覆盖","原 T1 全部、阈值等号、同向重面、外露边带",f"{sum(int(x['missing'])==int(x['extra'])==0 for x in syn)}/{len(syn)} 合成面集合匹配"],
        ["相对误差预算","以全源场最大绝对值归一化；直接、派生和剖面按字段记录；全零场仅允许零误差","独立体探针及来源边探针、跨界跳跃、严格预算失败路径","默认 5e-5；"+str(sum(x['mismatches'] if isinstance(x['mismatches'],int) else int(x['mismatches']) for x in rows('validation_counts.csv')))+" 个逐位不匹配"],
        ["Abaqus 分量别名","完整 S11 至 S23 集按文件实际顺序映射","原序、交换、显式及别名输入","通过"]]
    old={"A":"49,677 / 5.099 / 132 / 84.503 / 99.6","B":"38,789 / 3.841 / 154 / 87.879 / 134.1","C":"21,293 / 2.620 / 151 / 133.852 / 101.6","D":"20,293 / 2.248 / 112 / 62.766 / 144.5","E":"7,920 / 0.338 / 30 / 2.856 / 21.5","F":"19,394 / 2.353 / 150 / 111.938 / 132.9"}
    numbers=[]
    for i,r in enumerate(num):
        k=r['case']
        numbers.append(["表 1 / "+k,"与 r13 源 VTU 的 SHA-256、字节、单元数逐项相同",f"{r['cells']:,} 单元；{r['source_bytes']:,} B",ref("case_numbers.jsonl",i+1)])
        if k in old:
            numbers.append(["表 3 / "+k,old[k],f"{r['main_faces']:,} / {r['main_bytes']/1e6:.3f} / {r['sections']} / {median(r['package_MB']):.3f} / {median(r['build_s']):.2f}",ref("case_numbers.jsonl",i+1)])
    base=[x for x in num if x["case"] in list("ABCDEF")]
    reduction=[x['primary_reduction_percent'] for x in base]
    numbers.append(["表 3 / 主表面缩减","87.6–97.8%",f"{min(reduction):.2f}–{max(reduction):.2f}%",ref("case_numbers.jsonl")])
    for i,x in enumerate(rows("block_products.csv")):
        numbers.append(["§3.2 / "+x["case"],"通用 56.7 / 42.9 MB，57–58%；处理后 2.7–3.1%",f"通用 {int(x['generic_faces']):,} 面，{int(x['generic_bytes'])/1e6:.3f} MB（{float(x['generic_percent']):.3f}%）；处理后 {int(x['published_faces']):,} 面，{float(x['published_percent']):.3f}%",ref("block_products.csv",i+2)])
    for k in "ABCDF":
        path="r14_TABLE_2.md";ls=(HERE/path).read_text(encoding="utf8").splitlines();i=next(i for i,v in enumerate(ls) if v.startswith("| "+k+" |"))
        numbers.append(["表 2 / "+k,"ParaView 两列沿用 r13；Sim2Web 原为单次计时",ls[i].strip("|").replace("|","；"),ref(path,i+1)])
        matches=[(j,line.strip("|").split("|")) for j,line in enumerate(ls,1) if line.startswith("| "+k+" |")]
        prev=(HERE/"r13_baseline/T6_comparison/TABLE_2_DETAIL.md").read_text(encoding="utf8").splitlines()
        ops_before=next(line for line in prev if line.startswith(f"| {k} | Workflow actions")).split("|")[5].strip()
        old_diff=next(line for line in prev if line.startswith(f"| {k} | Maximum difference from published")).split("|")[4].strip()
        numbers.append(["表 2 / "+k+" / Sim2Web 操作数",ops_before,matches[1][1][-1].strip(),ref(path,matches[1][0])])
        numbers.append(["表 2 / "+k+" / 重排 ParaView 对发布主应力最大差",old_diff+" MPa",matches[2][1][3].strip()+" MPa",ref(path,matches[2][0])])
    numbers += [["表 4 / LAN 和模拟 4G","r6 的 W 列","重新测量 W；新访问、再访问和内存详见英文表",ref("r14_TABLE_4.md")],
        ["§3.3 / 逐位核对","直接对应项通过",f"{p['source_aligned_tuples']:,} 个源 ID 对应标量（含类别），{p['exact_mismatches']} 个数组不符",ref("validation_counts.csv")],
        ["§3.3 / 位移剖面最大绝对偏差","1.3×10⁻⁶ m",f"全体积探针 {p['max_volume_probe_displacement_error']['volume_max_abs_m']:.6g} m；来源边预算 {p['max_section_displacement_error']:.6g} m（A–F）",ref("precision_summary.json")],
        ["§3.3 / 浏览器核对","A/C/D 180/180/270",", ".join(f"{a['case']} {a['checks']} 次，失败 {a['failed']}" for a in br),ref("web/render_checks.json")],
        ["§3.3 / 参数扫描","28 次","；".join(f"{a['case']} {a['same']}/{a['combinations']} 一致" for a in power),ref("web/sensitivity_counts.json")],
        ["§3.3 / 预算","新增，作者最终设为 5e-5","；".join(f"{c} {x:.7g}" for c,x in p['max_ratio'].items()),ref("field_maxima.csv")]]
    old_table=(ROOT/"paper_evidence/web_slicing_figures_stages/web_slicing/table6.md").read_text(encoding="utf8").splitlines()
    new_table=(HERE/"r14_TABLE_4.md").read_text(encoding="utf8").splitlines()
    for prefix in ("Transfer before", "Time to first", "Per-section switch", "Browser memory", "First-visit section"):
        before=[l.split("|")[-2].strip() for l in old_table if l.startswith("| "+prefix)]
        after=[(i,l.split("|")[-2].strip()) for i,l in enumerate(new_table,1) if l.startswith("| "+prefix)]
        for j,(line,val) in enumerate(after):
            numbers.append(["表 4 / "+("LAN","4G")[j]+" / "+prefix,before[j] if before else "原表未单列",val,ref("r14_TABLE_4.md",line)])
    test_counts=[]
    for kind in ["python","viewer","workbench","realdata"]:
        t=(HERE/f"release_tests/{kind}.log").read_text(encoding="utf8",errors="replace")
        mt=re.search(r"(\d+) passed",t) or re.search(r"pass (\d+)",t)
        test_counts.append(mt.group(1) if mt else "见日志")
    numbers.append(["§3.3 / 测试","53 + 8 + 7 + 8"," + ".join(test_counts),ref("release_tests/python.log")])
    for i,x in enumerate(rows("five_stages.csv")):
        txt=f"{int(x['faces']):,} 面，{float(x['area']):,.2f} m²，{x['sections']} 剖面"
        for net in ("LAN","4G"):
            for way in ("forward","backward"):
                val=x.get(f"{net}_{way}_latencyMs")
                if val:txt+=f"；{net} {way} {float(val):.0f} ms / {float(x[f'{net}_{way}_encodedHttpBytes'])/1e6:.3f} MB"
        numbers.append(["§3.4 / "+x["stage"],"五步，133 剖面；原 LAN 267–391 ms、4G 1.3–2.2 s、返回 41–51 ms",txt,ref("five_stages.csv",i+2)])
    stage_rows=rows("five_stages.csv")
    def stage_range(network,direction,key,scale,digits):
        vals=[float(r[f"{network}_{direction}_{key}"])/scale for r in stage_rows if r.get(f"{network}_{direction}_{key}")]
        return f"{min(vals):.{digits}f}–{max(vals):.{digits}f}"
    summary_text=(f"新步 LAN {stage_range('LAN','forward','latencyMs',1,0)} ms；模拟 4G {stage_range('4G','forward','latencyMs',1000,2)} s；"
                  f"返回 LAN {stage_range('LAN','backward','latencyMs',1,0)} ms、4G {stage_range('4G','backward','latencyMs',1,0)} ms；"
                  f"新步 {stage_range('4G','forward','encodedHttpBytes',1e6,2)} MB。区间基于各步三次中位数。")
    numbers.append(["§3.4 / 跨施工步范围","LAN 267–391 ms；4G 1.3–2.2 s；返回 41–51 ms；新步 2.6–4.3 MB",summary_text,ref("five_stages.csv",2)])
    d=read(HERE/"timings/D/1/build_report.json")["stages"][0]["excavation_boundary"]
    numbers.append(["图 3 图题 / D","17,004 面、6,418 m²、89,901 内部面",f"{d['faces']:,} 面、{d['area']:,.3f} m²；开挖层剔除 {d['internal_faces_removed']:,}，外表面剔除 {d['internal_contact_faces']:,}",locate("timings/D/1/build_report.json",'"excavation_boundary"')])
    for i,x in enumerate(num,1):
        if x["case"] in ["C","D","F"]:
            numbers.append(["图 4 / "+x["case"]+" 主表面",old[x["case"]].split(" / ")[0]+" 面",f"{x['main_faces']:,} 面，{x['main_bytes']:,} B",ref("case_numbers.jsonl",i)])
    render=read(HERE/"figure_check/Fig6_render.json")
    panels=render["panels"]
    numbers.append(["图 6 / C","917,062 → 21,293 面，处理后 2.620 MB",f"{panels['a']['faces']:,} → {panels['b']['faces']:,} 面，图中两文件 {panels['a']['bytes']/1e6:.3f} / {panels['b']['bytes']/1e6:.3f} MB",ref("figure_check/Fig6_render.json")])
    lines=["# SOFTX-D-26-01689 · r14 返修与发布核验","","## 修复清单","",*table(["问题","修复","回归","结果"],fix),"","## 论文数字对照","","表 3 一行中的数字依次为主表面面数、主表面 MB、剖面数、完整包 MB、Windows 构建秒数。所有 MB 为十进制。","",*table(["位置","原稿或来源","v0.2.1 实测","记录"],numbers)]
    lines+=["","## 几何与数值核验","","默认缝宽容差为原始阶段包围盒对角线的百万分之一。例如，对角线为 100 m 时为 0.1 mm。这个量级给导出坐标的小偏移留出余量，单位换算时也相应缩放。它与局部网格尺寸无关；在特别大的模型中，作者应按最小需保留的实际裂隙宽度设定绝对上限。接触要求严格小于容差；等号按真实缝处理。整面覆盖试验补足五点采样可能遗漏的边角。不协调界面仍可出现 T 形网格边。"]
    open_cases=[x for x in syn if int(x["open_edges"])]
    lines+=["",f"全部 {len(syn)} 个合成模型的面集都与参考对应。{len(open_cases)} 个不协调网格存在未细分的 T 形边；逐边统计为 "+", ".join(f"{x['test']} {x['open_edges']}（参考 {x['reference_open_edges']}）" for x in open_cases)+"。面积和覆盖检查不能替代网格拓扑闭合检查。"+ref("T1_contacts/synthetic.csv")]
    for k in "CDF":
        gap=read(HERE/f"timings/{k}/1/build_report.json")["stages"][0]["contact_gap_tolerance"]
        x=read(HERE/f"T1_contacts/{k}.json");old=read(HERE/f"r13_baseline/T1_contacts/{k}.json")
        lines.append(f"- {k} 外表面 {old['published_faces']:,} → {x['published_faces']:,} 面，实际缝宽容差 {gap:.8g} m；焊合参考 {x['reference_faces']:,} 面，参考独有 {x['missing']:,} 面、{x['missing_area']:,.6g} m²，发布独有 {x['extra']:,} 面、{x['extra_area']:,.6g} m²。"+locate(f"T1_contacts/{k}.json",'"published_faces"'))
        if k in "CF":
            cl=read(HERE/f"T1_contacts/{k}_classification.json")
            lines.append("  分类（面积指整面面积）"+ "；".join(f"({g}) {cl[g]['faces']:,} 面 / {cl[g]['area']:,.6g} m²" for g in "abc")+f"。其中 (b) 未覆盖面积 {cl['b']['uncovered_area']:.6g} m²。"+ref(f"T1_contacts/{k}_classification.csv"))
    lines+=["","Abaqus 预算以角点线性化后的 VTU 为起点。r13 T5 的曲轴示例中，中间主应力相对完整二次 ODB 的最大误差 36.02% 色标跨度、RMS 1.00%；该简化单独报告。节点平均显示副本、类别与来源 ID 不参与定量预算。全零参考字段仅允许零误差。","",
        "单位检查中，两组非重力低梯度应力场（Pa 声明为 kPa、kPa 声明为 MPa）推得约 20 kN/m³，错配仍通过。独立实验为单位自检的局限提供了反例。T4 的无名无声明、显式矛盾和未支持顺序按预期拒绝，受支持的 Abaqus 别名可构建并验证。显式启用覆盖时，矛盾顺序可构建，独立验证仍报告矛盾并退出 1。","",
        "## 实验条件与交付","","Windows 同机、同一 GPT 会话；正式构建与验证串行独立启动进程。三轮分别保留命令、退出码、时间、空闲内存和运行前 CPU 负载；未清除操作系统文件缓存。无 Linux 环境。ParaView 5.13.3 和 trame/browser 两列使用 r13、r6 已归档数据。控制量和随输出改变的体积均有来源记录。",
        "", "修复文件按功能列示：草稿和工作台使用 inspect.py、workbench/src/lib/model.js；字段归属、别名和计算精度使用 fields.py、vtkxml.py、pipeline.py；单位状态使用 checks.py、pipeline.py；整面接触判据使用 geometry.py、config.py；预算使用 validate.py、config.py。算例 D 配置启用按连通区域保留剖面间断。Python 回归在 tests/test_release_contract.py、test_workbench.py 和 test_convert.py；Exodus 测试网格生成器修复了 HEX8 节点顺序。", "",
        "C、F 的独立分类使用焊合参考三角形与容差带内相向面的投影交集面积；(a) 为整面覆盖，(b) 有真实露出，(c) 为其他情形。F 有两张参考面在焊合后顶点移动 4.24×10⁻⁵ m，按坐标键会落入参考独有。原始母单元和 Float32 顶点逐位核对分别定位到发布面 20144、20134，两张都保留在输出中。详细记录见 T1_contacts/F_native_face_check.json。面积单位 m²。诊断用的仅抽样算法曾把部分外露边带当作接触面，原始坐标与位置图保存在 T1_contacts/centre_samples_only。", "",
        "论文计时均取 timings/，大模型最终安装包的核查取 scale_final/。preflight/、candidate/ 和几何修复的中间目录保留历次诊断。C、D、F 各图层在独立几何审核与正式三轮构建中的 SHA-256 逐一相同，见 "+ref("T1_contacts/timed_product_identity.json")+"。正式输入清单见 "+ref("source_check.csv")+"；生成表 1 时逐案断言输入 SHA-256、字节数和单元数与 r13 相同。"]
    volume=p["max_volume_probe_displacement_error"]
    lines+=["",f"作为与旧版探针列的直接对照，保留的全体积 vtkProbeFilter 位移统计最大差为 {volume['volume_max_abs_m']:.7g} m（{volume['case']} / {volume['field']}）。不连续边界处体积定位器可能选择另一侧。来源边预算另外采用已知母单元和独立插值。"+ref("volume_probe.csv")]
    crossed=p["above_original_1e_minus_5"]
    lines+=["",f"各阶段共有 {len(crossed)} 个字段记录超过最初提出的 1e-5。最终上限为 5e-5；三类逐字段最大值均在上限内。"+ref("precision_summary.json")]
    if crossed:
        lines+=table(["算例","阶段","字段","归一化最大误差"],[[v["case"],v["stage"],v["field"],f"{v['ratio']:.7g}"] for v in crossed])
    prior_syn=rows("r13_baseline/T1_contacts/synthetic.csv")
    previous={x["test"]:x for x in prior_syn}
    changes=[x["test"] for x in syn if x["test"] in previous and (x["missing"],x["extra"])!=(previous[x["test"]]["missing"],previous[x["test"]]["extra"])]
    prior_unit={tuple(x[n] for n in ("scenario","true","declared")):x for x in rows("r13_baseline/T3_units/matrix.csv")}
    n_unit=sum(x["result"]!=prior_unit[tuple(x[n] for n in ("scenario","true","declared"))]["result"] for x in unit)
    lines+=["","## r13 回归对照","",f"T1 共 {len(syn)} 个解析或焊合参考的合成网格。逐面多删、少删数发生变化的模型为 {', '.join(changes)}。薄层和非协调网格边数见原始 CSV。"+ref("T1_contacts/synthetic.csv"),"",
        f"T3 相同 81 个场与单位组合中，{n_unit} 个改变了判定。r13 为 17 一致、46 警告、18 无法判定。算例 A 的开挖重分布场垂直梯度拟合度不足，标为无法判定。"+ref("T3_units/matrix.csv"),""]
    cause=read(HERE/"T1_contacts/same_owner_allowed/C_coverage_trace.json")[0]
    lines+=["",f"独立覆盖核对还定位到 C 单元 {cause['source_cell']}（参考面 {cause['face']}）。允许同一单元的反向面参与时，几何上会掩盖 {cause['missing_excluding_self']:.7g} m² 的实际外露边缘。v0.2.1 的法向检测、整三角形检测和多邻面覆盖均排除同一源单元；原始位置和放大图保存在 same_owner_allowed。"+ref("T1_contacts/same_owner_allowed/C_coverage_trace.json")]
    old_order={r["test"]:r for r in read(HERE/"r13_baseline/T4_order/builds.json")}
    current_order=read(HERE/"T4_order/builds.json")
    lines+=table(["T4 输入","r13 构建退出码","v0.2.1 构建退出码","v0.2.1 验证退出码"],[[x["test"],old_order.get(x["test"],{}).get("exit","—"),x["exit"],x.get("validation",{}).get("exit","—")] for x in current_order])
    figs=HERE/"figure_check"
    if (figs/"print_check.json").exists():
        checked=read(figs/"print_check.json");delta=read(figs/"comparison.json")
        lines+=["","## 图件核对","",f"按 r11 原相机重新渲染并对齐像素，归档更新的图为 {', '.join(sorted(checked))}。保留 Turbo、16.5 cm 印刷宽度和 600 dpi。图 3 为稿件的工作台图。图 6 的通用网格与 §3.2 的紧凑 VTP 使用不同字段和序列化选项，分别引用各自实际文件字节数。"+ref("figure_check/print_check.json")]
        fractions=", ".join(f"{k}: {100*delta['case_'+k].get('fraction_gt16',1):.4f}%" for k in "ABCDEF")
        lines+=["","图 4 原相机下每个面板 RGB 最大通道差超过 16/255 的像素占比为 "+fractions+"。"+ref("figure_check/comparison.json")]
    lines+=["",f"T9 的 4,999,700 单元输入采用自动保留外表面。r13 完整验证退出 1，v0.2.1 完整验证退出 0。{s['exact_arrays']} 个源对齐数组中逐位核对失败 {s['exact_mismatches']} 个。"+ref("scale_final/5M/1/validate/validation_summary.json")]
    ci=read(HERE/"release_tests/main_ci.json")[0]
    lines+=["",f"发布合并前 PR 通过 8 项 GitHub Actions 检查。合并后前两次 CI 的 macOS arm64 / Python 3.12 因托管服务容量未获分配执行器，未执行测试；其余 7 项成功。第三次查询到 main CI 状态 {ci['status']} / {ci['conclusion']}。"+ref("release_tests/main_ci.json")+" "+ref("release_tests/main_ci_attempt1_annotations.json"),
            "本地 Python 的 21 条警告来自 VTK 9.5 对 vtkIdFilter 的弃用提示。"+ref("release_tests/warning_details.log")]
    rel=read(HERE/"release.json")
    lines+=["","## Release 与归档","",f"[GitHub Release]({rel['url']})。"+(f"版本 DOI [{rel['doi']}](https://doi.org/{rel['doi']})。" if rel.get("doi") else rel["zenodo_status"]),"","## 需要作者决定的事项","","默认上限 5e-5 已实施，软件侧没有待批的发布决定。请作者确认正文 §3.3 如何同时呈现来源边误差预算与全体积探针的差异，并保留各字段实际最大值。涉及贯通节理的论述应区分几何覆盖和逐边闭合；单位检查只能说明与自重梯度相容。请依据表中的新测量替换正文、英文表格和图题，区分完整输出和抽样输出。"]
    (HERE/"r14_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf8")
if __name__=="__main__":build()
