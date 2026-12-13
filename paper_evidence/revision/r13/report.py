"""Collate only on-disk records. Missing cells stay unmeasured, failures are not used in medians."""
from pathlib import Path
import csv,json,statistics,sys
root=Path(__file__).parent
out=[]
def say(s=""):out.append(s)
def raw(t,p):
    f=root/t/p
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}
def csvrows(t,p):
    f=root/t/p
    if not f.exists():return []
    with f.open(encoding="utf-8-sig") as h:return list(csv.DictReader(h))
def fmt(x):
    if x is None or x=="":return "—"
    return f"{float(x):.5g}"
def med(v):
    return f"{statistics.median(v):.2f} [{min(v):.2f}, {max(v):.2f}]" if v else "未测"
def section(title):say();say("## "+title);say()
def tbl(headers,rows):
    say("| "+" | ".join(headers)+" |");say("|"+"---|"*len(headers))
    for row in rows:say("| "+" | ".join(str(x).replace("|","／").replace("\n"," ") for x in row)+" |")
    say()
stage2="--final" in sys.argv
t0="T0_precision";t1="T1_contacts";t2="T2_zero_stress";t3="T3_units";t4="T4_order";t5="T5_sections";t6="T6_comparison"
cases=[*list("ABCDEFGH"),"G_plate",*["A_"+v for v in ("I-1","I-3","II-2","III-3","IV-2")]]
pr={k:csvrows(t0,k+".csv") for k in cases}
direct=[r for rows in pr.values() for r in rows]
n=sum(int(r["values"]) for r in direct);bits=sum(int(r["bit_mismatches"]) for r in direct)
geo=csvrows(t1,"synthetic.csv");geo_by={r["test"]:r for r in geo}
units=csvrows(t3,"matrix.csv")
false=[r for r in units if r["result"]=="pass" and r["true"]!=r["declared"]]
checked=[raw(t6,k+"_check_1.json") for k in "ACDBF"]
peak=max((max(r["max_abs_mpa"]) for r in checked if "max_abs_mpa" in r),default=None)
order_tests=raw(t4,"builds.json")
jump=raw(t5,"jump.json");curve=raw(t5,"abaqus.json")
refine=csvrows(t5,"refinement.csv")
say("# SOFTX-D-26-01689 · r13 返修验证"+("（最终汇总）" if stage2 else "（第一组中间报告）"));say()
rows=[
["T0","Float32 与源精度","有限制",f"{n:,} 个对应标量；逐位差异 {bits}","摘要、Highlights 和贡献中的 lossless 限定为未简化选中面、定量值保留到一次 Float32 舍入。"],
["T4","分量顺序","有限制",f"{len(order_tests)} 种 CLI 情况；单单元正应力标量写成六分量","将自动识别限定于已支持的命名序列；草稿可预填待核对的顺序。"],
["T6","公平对照","有限制",f"正确配置原生滤镜与独立 Float64 特征值最大差 {fmt(peak)} MPa","表 2 分默认、正确配置两列；初建操作、计算时间及几何产物的差别明示。"],
["T1","接触和窄缝","失败（正窄缝保真与严格闭合）",f"{len(geo)} 种合成几何；g/h=0.01 漏面 {geo_by.get('gap_0.01',{}).get('missing','未测')}","内部面处理说明加入相对分辨尺度、非协调边和参考方法的局限。"],
["T2","零应力误判","有限制","两个零应力实体在全部六个阈值被误判；可信标签 Jaccard 1/3 或 1/4","注明严格零应力非开挖体无法单凭应力识别，优先使用标签。"],
["T5","剖面可靠性","有限制",f"{len(refine)} 组；跳跃 {jump.get('all_both','未测')}；曲轴中主应力最大差为全色标 {100*curve.get('fields',{}).get('Stress_Mid_Principal',{}).get('max_fraction',0):.2f}%","线性插值与非线性场离散误差分开报告，二次单元角点近似另列。"],
["T3","单位自检","有限制",f"{len(units)} 种组合；{len(false)} 次错配仍通过","将单位验证改为重力梯度相容性提示，注明缺少足够深度数据时的行为。"]]
if stage2:
    builds={k:[raw("T9_scale",f"{k}_{i}_build.json") for i in (1,2,3)] for k in ("5M","10M")}
    scale_summary="；".join(f"{k} 成功构建 {sum(r.get('exit_code')==0 for r in runs)}/3" for k,runs in builds.items())+"；5M 全量及抽样验证均失败"
    for k,problem,result,num,impact in [
      ("T7","跨浏览器渲染","有限制","Edge 对 Chrome 全图差异 0；Firefox 在 A/C 为 6.70% / 7.06%","只描述已测操作系统、浏览器和画面。"),
      ("T8","Linux 弱网和并发","无法检查","无 Linux 环境，0 组实测","保留原有单客户端条件，不推广到丢包或多人访问。"),
      ("T9","更大模型","失败（全流程）",scale_summary,"按实际完成的步骤限定可支持的规模和工作站内存。"),
      ("T10","色标外极值","有限制","3 种连续量显示范围","注明百分位色标隐藏尾部空间位置，定位操作尚待开发。")]: rows.append([k,problem,result,num,impact])
tbl(["测试","问题","结论","关键数字","稿件影响"],rows)
env=raw(".","host.json");say("基线提交为 `"+env.get("commit","?")+"`。CPU "+env["cpu"][0]["Name"]+"，"+str(env["cpu"][0]["NumberOfCores"])+" 核 / "+str(env["cpu"][0]["NumberOfLogicalProcessors"])+" 线程，物理内存 "+fmt(env["ram_bytes"]/2**30)+" GiB。"+env["os"]["Caption"]+"（"+env["os"]["Version"]+"）"+"，GPU、驱动和三个浏览器的精确版本见 [host.json](host.json)。GPT 按作者确认保留，串行测时。文件系统缓存没有强制清空。")
say("各目录的脚本、commands.jsonl、log、CSV 或 JSON 组成复核记录。大型模型、ODB、VTU、VTP 和 HTML 放在仓库外的临时目录。表中的范围以最小值和最大值表示；空白项没有用估算值填入。")
section("T0 · 数值精度")
tbl(["算例","源坐标 / U / S","直接比较标量数","最大归一化绝对误差","最大逐值相对误差","不一致位型数"],[[k," / ".join(raw(t0,k+"_source.json").get(x,"—") for x in ["coordinates","displacement","stress"]),sum(int(r["values"]) for r in rs),fmt(max((float(r["max_relative_to_source_max"]) for r in rs if r["max_relative_to_source_max"]),default=None)),fmt(max((float(r["max_per_value"]) for r in rs),default=None)),sum(int(r["bit_mismatches"]) for r in rs)] for k,rs in pr.items()])
say("每个算例 × 每个数组的绝对误差及其单位继承自源数组，详见 [T0 方法与数据](T0_precision/README.md)。位置、位移和应力单位各异，不以跨数组最大绝对误差作为一个物理指标。")
cast=[r for k in cases for r in csvrows(t0,"serialization_"+k+".csv")]
if cast:say(f"另从实际写入器入口保留副本，再读回 VTP，逐位检查 {sum(int(r['values']) for r in cast):,} 个浮点标量，差异 {sum(int(r['bit_mismatches']) for r in cast)}。该实验覆盖显示平均及剖面插值之后的存储转换，不能证明前序运算自身没有误差。")
section("T4 · 应力顺序")
say("五种求解器的分量名、声明及源码位置见 [求解器对照表](T4_order/README.md)。")
tbl(["试验","构建退出码","与原序列的三个主应力相同"],[[r["test"],r["exit"],r.get("same_as_original","未构建")] for r in order_tests])
one=raw(t4,"singleton.json")
if one:
    tbl(["源单元数","文件顺序","写入列视图 / 独立副本的 VTK 分量数","验证退出码","相对原序：全部应力字段相同"],[[r["source_cells"],",".join(r["order"]),r["vtk_components_view_vs_owned_copy"],r["validate"]["exit_code"],all(r["matches_original_order"].values()) if r["matches_original_order"] is not None else "基准"] for r in one])
    say("发现单单元缺陷：主应力仍正确，但三个正应力列可能被写成各六分量数组，独立验证退出 1。最小复现和二、三单元对照见 [singleton.json](T4_order/singleton.json)。原始 S11 别名即使强制覆盖通过构建，验证仍退出 2 并报告 S11。")
section("T6 · 可用于替换稿件表 2 的同机对照")
say("可直接用于返修稿的英文表：[Table 2](T6_comparison/TABLE_2.md)。")
timingrows=[]
for k in "ACDBF":
    records={a:[raw(t6,f"{k}_{a}_{i}.json") for i in (1,2,3)] for a in ("default","corrected","build","validate","sample")}
    def vals(name,field):
        return [r[field] for r in records[name] if r.get("exit_code")==0 and field in r]
    cols=[med(vals(a,"seconds_open_to_html" if a in ("default","corrected") else "wall_seconds")) for a in records]
    total=[a["wall_seconds"]+b["wall_seconds"] for a,b in zip(records["build"],records["validate"]) if a.get("exit_code")==b.get("exit_code")==0]
    timingrows.append([k,*cols[:2],*cols[2:4],med(total),cols[4]])
tbl(["算例","ParaView 默认 → HTML s","ParaView 重排 → HTML s","Sim2Web 构建 s","全验证 s","构建 + 全验证 s","每十剖面抽一 s"],timingrows)
ops=[]
for k in "ACDBF":
    recs=[raw(t6,f"{k}_{a}_{i}.json") for a in ("default","corrected") for i in (1,2,3)]
    act=lambda rs:next((len(r["operations"]) for r in rs if "operations" in r),"—")
    r=raw(t6,k+"_check_1.json")
    audit=raw(t6,k+"_pv_actions.json");sim=raw(t6,k+"_sim_actions_detail.json") or raw(t6,k+"_sim_actions.json")
    ops.append([k,len(audit["default"]) if "default" in audit else act(recs[:3]),len(audit["corrected"]) if "corrected" in audit else act(recs[3:]),len(sim.get("actions",[])),med([e["reorder_seconds"] for e in recs[3:] if e.get("exit_code")==0 and "reorder_seconds" in e]),fmt(max(r["max_abs_mpa"])) if "max_abs_mpa" in r else "—"])
tbl(["算例","ParaView 默认操作","ParaView 正确配置操作","Sim2Web 初建操作","重排计算 s","正确配置最大误差 MPa"],ops)
say("操作清单及脚本与人工时间的边界见 [T6 口径](T6_comparison/README.md)。corrected 的初版测量脚本未显式传递全部数组，且导出后审计发生名称冲突；原失败记录保留，修正限于本目录实验脚本。")
native=[(k,raw(t6,k+"_published_principal.json")) for k in "ACDBF"]
if all(v.get("check",{}).get("max_vs_published_mpa") and v.get("check_default",{}).get("max_vs_published_mpa") for k,v in native):
    tbl(["算例","默认 / 正确：源张量最大差 MPa","默认 / 正确：实际 VTP 最大差 MPa","默认 / 正确：源单元误报受拉"],[[k,fmt(max(v["check_default"]["max_abs_mpa"]))+" / "+fmt(max(v["check"]["max_abs_mpa"])),fmt(max(v["check_default"]["max_vs_published_mpa"]))+" / "+fmt(max(v["check"]["max_vs_published_mpa"])),str(v["check_default"]["false_tensile_cells"])+" / "+str(v["check"]["false_tensile_cells"])] for k,v in native])
supp=csvrows(t6,"supplement.csv")
if supp:tbl(["算例","既有 GUI Trace 有效行","本次草稿有效行","最终 YAML 有效行","草稿至成品改行"],[[r["case"],r["archived_r4_native_gui_trace_lines"] or "无旧 Trace",r["r13_draft_noncomment_lines"],r["r13_final_noncomment_lines"],r["changed_lines_including_inline_comments"]] for r in supp])
section("T1 · 接触面")
tbl(["合成样本","参考面","发布面","多删 / 少删","相对面积差","单侧边 / >2面边"],[[r["test"],r["reference_faces"],r["published_faces"],r["missing"]+" / "+r["extra"],fmt(r["area_relative"]),r["open_edges"]+" / "+r["nonmanifold_edges"]] for r in geo])
tbl(["真实算例","焊合参考面","发布面","参考独有 / 发布独有","两者独有面积","相对面积差"],[[k,r.get("reference_faces"),r.get("published_faces"),str(r.get("missing"))+" / "+str(r.get("extra")),fmt(r.get("missing_area"))+" / "+fmt(r.get("extra_area")),fmt(r.get("relative_area"))] for k in "CFD" if (r:=raw(t1,k+".json"))])
say("相对偏移为 0.02√面面积，开挖 contact_tolerance 不参与外表面的该项判断。逐边闭合、T 形节点和非协调接触的参考解释见 [T1 判据](T1_contacts/README.md)。")
say("在单位正方形面上，g/h = 0.02000 仍删去两张真实缝面，0.02001 起保留。临界区间与 0.02h 的偏移一致。漏删/多删应结合具体几何说明；本窄缝例多删两面，面积低估 1/6，出现 8 条单侧边。薄层试验的外露面均保留。1:2、1:3 两种非协调界面均剔除了内部面，外表面逐面与解析参考一致；长短边的 T 形接点不满足逐边二面共享。")
diagnosis=raw(t1,"D_missing_face.json")
if diagnosis.get("candidate_matches"):
    f=diagnosis["candidate_matches"][0]
    say(f"D 的源单元 {f['source_cell']} 有一张三角面，面积 {f['area']:.8g} m²。该面存在于原始外表面与焊合参考，两侧探测偏移 {f['offset']:.8g} m 时均命中，几何阶段将它删除。D 的发布外表面有 3 条单侧边，焊合参考为 0；这一差异解释了 20,294 与 20,293 的面数差。不能用“绝对封闭”描述发布结果。")
section("T2 · 开挖误判")
tbl(["算例","标签命中数","保留集依据","max abs 阈值计数","张量 Frobenius 阈值计数"],[[k,r.get("label_count"),r.get("retained_basis"),r.get("max_abs",{}).get("retained"),r.get("tensor_frobenius",{}).get("retained")] for k in "ABD" if (r:=raw(t2,k+".json"))])
say("四个阈值依次为 1e−6、1e−4、1e−2 和 1 MPa。各例实际标签值和使用口径见 [T2 原始数据说明](T2_zero_stress/README.md)。")
labeled=[k for k in cases if raw(t2,k+".json").get("matched")]
say("具有独立可识别开挖标签的真实算例："+("、".join(labeled) if labeled else "未检出。真实标签与应力逐面一致率无法估计。"))
tbl(["阈值 MPa","被选单元 ID","阈值附近保留数","标签 Jaccard"],[[r["threshold_MPa"],r["classified_void"],r["diagnostics"]["near_null_retained_cells"],fmt(r["diagnostics"]["label_agreement"]["jaccard"])] for r in raw(t2,"synthetic.json")])
say("已知真值的合成数据中，严格零应力的卸载实体和脱开块体在所有正阈值都被误判。低阈值扫描可保持完全稳定，而 near_null_retained_cells 仍可为零；引入可信标签后 Jaccard 为 1/3 或 1/4，能指出不一致。")
section("T5 · 剖面插值")
tbl(["单元","几何","场","网格级数","与独立探测最大差","最细网格解析最大差","末级收敛阶"],[[kind,label,field,"4/8/16",fmt(max(float(r["max_probe"]) for r in rs)),fmt(rs[-1]["max_analytic"]),fmt(rs[-1]["order"])] for kind in ("hex8","tet4","wedge") for aspect,angle,label in [(1,0,"规则"),(10,0,"1:10"),(50,0,"1:50"),(1,30,"30°"),(1,60,"60°")] for field in ("x2","xy","sin") if (rs:=[r for r in refine if r["kind"]==kind and int(r["aspect"])==aspect and int(r["twist_degrees"])==angle and r["field"]==field])])
say(f"跳跃试验两侧 1 / 7 均保留：{jump.get('all_both','未测')}。失效探针逐行记录在 [原始收敛表](T5_sections/refinement.csv)。")
if refine:
    peakrow=max(refine,key=lambda r:float(r["max_probe_relative_source_scale"]))
    bad=sum(int(r["invalid"]) for r in refine)
    say(f"全部组合的最大探测差除以源场最大绝对值为 {fmt(peakrow['max_probe_relative_source_scale'])}（{peakrow['kind']}，扭转 {peakrow['twist_degrees']}°，n={peakrow['n']}，{peakrow['field']}）。失效探针计数合计 {bad}；同一节点按场重复计数。该差值可达数个 Float32 机器精度，不能称为逐点一次舍入。规则网格上 x² 的末级收敛阶约 2，正弦场为 1.92–1.99；规则 hex8 的 xy 可由形函数表示，误差已到舍入量级，阶数无解释意义。")
if curve:
    say(f"Abaqus 二次单元：最大中节点到直边距离 {fmt(curve['max_edge_deviation'])}（源长度单位），最大相对单元直径 {fmt(curve['max_fraction_element_diameter'])}。共有 {curve['locations']} 个面中心，两个网格均有效 {curve['valid_both']} 个。")
    tbl(["字段","绝对最大差","RMS","最大差 / 色标宽度","RMS / 色标宽度"],[[k,fmt(v["max"]),fmt(v["rms"]),fmt(v["max_fraction"]),fmt(v["rms_fraction"])] for k,v in curve["fields"].items()])
    if curve.get("coverage"):say(f"采用单元定位器，线性网格命中 {curve['coverage']['valid_linear']} 个，二次网格命中 {curve['coverage']['valid_quadratic']} 个；共同命中中有 {curve['coverage']['same_element']} 个落在同编号单元。默认定位器的原始记录另存，未用其较小交集代表全部采样。表中主应力误差单位继承 ODB，未自行指定 MPa。")
section("T3 · 单位自检")
tbl(["应力场","组合数","正确通过","错配通过","警告","无法判定"],[[s,len(rs),sum(r["result"]=="pass" and r["true"]==r["declared"] for r in rs),sum(r["result"]=="pass" and r["true"]!=r["declared"] for r in rs),sum(r["result"]=="warning" for r in rs),sum(r["result"]=="indeterminate" for r in rs)] for s in dict.fromkeys(r["scenario"] for r in units) if (rs:=[r for r in units if r["scenario"]==s])])
say("逐组合等效重度与状态见 [完整矩阵](T3_units/matrix.csv)。样本不足返回 not enough stressed cells 或 not enough depth bins；现有构建只有状态 ok 且声明不相容才打印单位警告，因此没有警告不能解释为通过。")
say("在纯自重、K=2/3、分层密度和算例 A 的 45 种组合中，15 种正确声明通过、30 种错配均警告。均匀构造应力对全部 9 种组合都警告。附加反例的真实 Pa/声明 kPa 和真实 kPa/声明 MPa 都误判为通过，声明下均约 20 kN/m³。")
if stage2:
    section("T7–T10 · 浏览器、网络、规模、色标")
    addition=root/"second_group.md"
    if addition.exists():say(addition.read_text(encoding="utf8"))
section("发现的缺陷、成因与已发表数字的影响")
tbl(["现象与原因","影响范围","建议处置"],[
["正缝窄于两侧采样偏移时会命中邻块；D 的一张三角面因此被剔除。","表 3 的 D 外表面 20,293 是实测产物；焊合参考 20,294。C、F 的数量差另含非协调剖分，不可都判作漏面。","增加局部缝宽/最近交点判据或显式保留界面；对现有面数、体积及可见性重做回归后再决定发版。"],
["单单元应力数组的 PyVista 列视图沿用了父 VTK 数组，三个正应力字段各被写成六分量；主应力本身正确。","T4 的单单元夹具 validate 失败；对 T0 实测的 A–H 有源 ID 的已发布正应力未见同类偏差。","写入分量前生成独立的一维 NumPy 数组，增加单单元构建、验证和标量分量数回归测试。"],
["无分量名时 inspect 的草稿含一个已填好的 Itasca 顺序。","表 1 的 E 使用已验证的显式声明；本次没有发现 A–H 已发布顺序因此改变。任意无名新文件可能产生错误主应力。","将未经确认的顺序表示为待选，另行验证 UI 和旧配置兼容性。"],
["重度检查只检验斜率量级；错误单位可能恰好落在可接受区间。","原案例的推算值仍可复现；不能将单位栏的通过解释成输入单位的证明。","提示检查前提及无法判定状态，要求独立的求解器单位依据。"],
["零应力筛选缺乏材料状态信息，严格零应力的实体与真开挖不可分。","A/B 的保留集依赖该规则；缺少独立真实标签时无依据修改既有面积或给出误判率。","有标签时独立比较两种掩码；无标签时公开阈值扫描的盲区。"],
["Abaqus 二次单元按角点输出，曲面与二次形函数信息丢失。","G 的结果是线性化模型的结果。中主应力局部误差可达自身全色标约 36%，不能把线性 VTU 的通过等同于完整 ODB 的数值保真。","首先限定高阶单元适用范围。保留中节点或自适应细分应作为独立开发任务。"]])
if stage2 and raw("T9_scale","float32_norm.json"):
    say("大模型预检另发现 Float32 位移输入的验证不一致。fields.derive_fields 用输入精度计算模长，而 validate.reference_fields 先提升至 Float64。A–H 的源 VTU 已核实为 Float64，本项不改变其已发表的验证结果；不能据此推广到 Float32 位移输入。建议统一派生量的计算精度并为两种输入类型加回归测试。")
section("需要作者决定的事项")
say("1. 将 lossless 限定为已选择面的几何筛选和可追踪定量字段的 Float32 发布精度。主应力为派生量，切点插值及高阶单元线性化的误差应另列。")
say("2. 单位和分量顺序的提示不是独立物理真值。建议作者决定无元数据时是否禁止生成可直接运行的应力顺序，以及单位无法判定时是否显式打印提示。")
say("3. 作者需决定对真实窄缝的工程容差，是否将几何判据改成可配置，并用 T1 做回归。已发表的文件大小与面数描述特定算法的产物，不能证明所有真实自由面都完整保留。")
say("4. 表 2 采用默认和正确配置的独立列，保留变量、渲染内容与操作口径限制。表 3 原有单次构建时间的实验条件不同，重复计时不应回填成原试次。")
say("5. 是否开发极值导航及是否发布后续版本交由作者决定。本次实验在证据分支进行。")
(root/"REPORT_r13.md").write_text("\n".join(out)+"\n",encoding="utf8")
