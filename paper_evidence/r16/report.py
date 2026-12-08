"""Generate manuscript rows from three paired CLI trials and the r14 records."""
import json
import statistics
from pathlib import Path
import csv
from run import OUT, OLD, SCRATCH, R14, save

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def stats(xs,places=2):
    return f"{statistics.median(xs):.{places}f} [{min(xs):.{places}f}–{max(xs):.{places}f}]"

def times(folder):
    rows=[[read(folder/str(i)/(name+".json"))["seconds"] for name in ("build","validate","sample")] for i in (1,2,3)]
    return [stats([r[j] for r in rows]) for j in (0,1)]+[stats([r[0]+r[1] for r in rows]),stats([r[2] for r in rows])]

def generate():
    lines=["# Sim2Web r16 — 块体接触面快速模式","",
       "| 论文位置 / 工况 | r14（v0.2.1） | r16（v0.2.2） | 原始记录 |","|---|---:|---:|---|"]
    t2=[];t3=[]; classifications=[]; budgets=[]; reductions=[]
    for k in "ABCDEF":
        old=OLD/"timings"/k
        prev=read(old/"3/build.json")
        layer=next(l for l in prev["stages"][0]["layers"] if l["role"]=="primary")
        if k not in "CF":
            reductions.append(100*(1-layer["bytes"]/prev["stages"][0]["source"]["bytes"]))
            continue
        folder=OUT/"timings"/k
        new=read(folder/"3/size.json")
        n=next(l for l in new["layers"] if l["role"]=="primary")
        pct=100*n["bytes"]/new["source"]["bytes"]
        reductions.append(100-pct)
        nt=times(folder);ot=times(old)
        packages=[read(folder/str(i)/"size.json")["bytes"]/1e6 for i in (1,2,3)]
        oldpackages=[read(old/str(i)/"build.json")["package_bytes"]/1e6 for i in (1,2,3)]
        principal=max(read(OUT/"geometry"/(k+"_principal.json"))["max_MPa"])
        actions=read(OUT/"actions"/(k+".json"))["actions"]
        old_actions=read(OLD/"comparison"/(k+"_sim_actions_detail.json"))["actions"]
        for field,o,v in [("主表面面数",layer["cells"],n["cells"]),("主表面 MB",f"{layer['bytes']/1e6:.6f}",f"{n['bytes']/1e6:.6f}"),
                          ("外表面 / 源文件",f"{100*layer['bytes']/prev['stages'][0]['source']['bytes']:.3f}%",f"{pct:.3f}%"),
                          ("剖面数",prev["stages"][0]["sections"],new["sections"]),("完整包 MB",stats(oldpackages,3),stats(packages,3)),
                          *zip(["构建 s","完整验证 s","构建及完整验证 s","抽样验证 s"],ot,nt),("操作数",len(old_actions),len(actions)),
                          ("与重排 ParaView 最大差 MPa",f"{max(read(OLD/'comparison'/(k+'_principal.json'))['max_MPa']):.4g}",f"{principal:.4g}")]:
            lines.append(f"| {k} / {field} | {o} | {v} | r14、r16 的 timings/{k}/1–3，comparison 或 geometry、actions |")
        t2.append("| "+" | ".join(map(str,[k,*nt,len(actions),f"{principal:.4g}"]))+" |")
        t3.append("| "+" | ".join(map(str,[k,f"{new['source']['bytes']/1e6:.3f}",n["cells"],f"{n['bytes']/1e6:.3f}",f"{100-pct:.3f}%",new["sections"],stats(packages,3),nt[0]]))+" |")
        comp=read(OUT/"geometry"/(k+"_modes.json"))
        cats=read(OUT/"geometry"/(k+"_categories.json"))
        welded=read(OUT/"geometry"/(k+".json"))
        old_categories=read(OLD/"T1_contacts"/(k+"_classification.json"))["b"]
        lines.append(f"| {k} / 焊接参考 (b) 面数；实际外露 m² | {old_categories['faces']}；{old_categories['uncovered_area']:.6f} | {cats['b']['count']}；{cats['b']['exposed']:.6f} | r14 T1_contacts/{k}_classification.json，r16 geometry/{k}_categories.json |")
        old_seconds=statistics.median(read(old/str(i)/"build.json")["seconds"] for i in (1,2,3))
        new_seconds=statistics.median(read(folder/str(i)/"build.json")["seconds"] for i in (1,2,3))
        lines.append(f"| {k} / 构建加速比 | 1.00× | {old_seconds/new_seconds:.2f}× | 同机两版各 3 次构建的中位数之比 |")
        classifications+= [f"### 算例 {k}", "",
            f"full {comp['full']:,} 面，sampled {comp['sampled']:,} 面，净变化 {comp['sampled']-comp['full']:+,}。以 full 外表面积 {comp['full_area']:.6f} m² 为分母。",
            "", "| 相对 full | 面数 | 整面面积 m² | 占 full 外表面积 |","|---|---:|---:|---:|",
            *[f"| {desc} | {comp[key]} | {comp[key+'_area']:.6f} | {100*comp[key+'_area']/comp['full_area']:.6f}% |" for key,desc in [("missing","多删"),("extra","少删")]],
            "",f"焊接参考独有 {welded['missing']} 面，发布结果独有 {welded['extra']} 面（{welded['extra_area']:.6f} m²）。后者逐面距同源单元焊接面和原生面的距离见 geometry/{k}_product_only.json。","","| 参考独有面类别 | 面数 | 整面面积 m² | 未覆盖面积 m² |","|---|---:|---:|---:|",
            *[f"| {g} {desc} | {cats[g]['count']} | {cats[g]['area']:.6f} | {cats[g]['exposed']:.6f} |" for g,desc in [("a","不协调接触"),("b","含真实外露部分，误删"),("c","其他，见同源顶点复核")]],""]
        audit=read(OUT/"geometry"/(k+"_native_independent.json"))
        classifications.extend(["独立核对原始未焊接源面（源坐标下的投影面积）。同一面内可同时存在接触与外露部分。","","| 比较方向 | 完全覆盖面数 / 整面面积 m² | 含外露部分面数 / 整面面积 m² | 其中实际外露面积 m² |","|---|---:|---:|---:|"])
        for key,label in [("removed_vs_full","sampled 比 full 多删"),("published_only_vs_welded","sampled 发布独有，相对于焊接参考")]:
            a,b=audit[key]["contact"],audit[key]["exposed"]
            classifications.append(f"| {label} | {a['count']} / {a['area']:.6f} | {b['count']} / {b['area']:.6f} | {b['exposed']:.6f} |")
        classifications.append("")
        peak={}
        for trial in (1,2,3):
            result=read(folder/str(trial)/"validate/validation_summary.json")
            assert not result["failures"]
            for st in result["stages"].values():
                for group,fields in st["relative_error_budget"]["fields"].items():
                    for field,metrics in fields.items():
                        val=metrics["relative_error"]
                        peak[(group,field)]=max(peak.get((group,field),0),val)
        for (group,name),v in sorted(peak.items()):
            budgets.append(f"| {k} | {group} | {name} | {v:.8g} |")
        assert max(peak.values())<=5e-5
    lines+= [f"| 表 3 / A–F 主表面缩减范围 | 87.64–97.82% | {min(reductions):.2f}–{max(reductions):.2f}% | r14 的 A/B/D/E 和 r16 的 C/F 原始字节 |","",
        "## Release", "","候选版本 **0.2.2**。作者要求先审阅本报告，main、v0.2.2 标签、GitHub Release 和 Zenodo 版本 DOI 均待发布决定。当前公开版本为 [v0.2.1](https://github.com/kuonijiwa/Sim2Web/releases/tag/v0.2.1)，其 DOI 为 [10.5281/zenodo.24939556](https://doi.org/10.5281/zenodo.24939556)。本报告中 r16 的测量绑定到候选 wheel SHA-256：" + read(OUT/"package/wheel_hash.json")["sha256"],"",
        "## Table 2. Sim2Web on Windows","",
        "| Case | Build (s) | Full validation (s) | Build + full validation (s) | Sampled validation (s) | Actions | Max. principal stress difference vs reordered ParaView (MPa) |",
        "|---|---:|---:|---:|---:|---:|---:|",*t2,"","Three sequential trials. Brackets give the observed range. The combined time is calculated within each trial. Sampled validation checks interpolation on every tenth section as in r14 (see CLI arguments).","",
        "## Table 3. Size and build time","","| Case | Source (MB) | Exterior faces | Exterior (MB) | Reduction | Sections | Package (MB) | Windows build (s) |","|---|---:|---:|---:|---:|---:|---:|---:|",*t3,"","Decimal MB. A, B, D and E retain the r14 timing estimates.","",
        "## 几何差异","",*classifications,"## 完整验证的字段误差预算","","| Case | Group | Field | Max. relative error (3 trials) |","|---|---|---|---:|",*budgets,""]
    lines+=["## 版本、复现与兼容性","","检查 v0.2.1 的 config.py、geometry.py 和 CONFIGURATION.md 后确认，这一版本的 geometric 路径在采样命中后总会运行投影覆盖核验。coincident 只剔除顶点完全一致且方向相反的面。v0.2.2 新增 geometry.contact_coverage，默认 full，只有 C、F 的示例显式选择 sampled。距离上限仍严格排除等于容差的边界；各施工步的实际模式与容差见 build_report.json。","",
        "候选 wheel 的 SHA-256 见 package/wheel_hash.json。Windows 工作站配置见 workstation.json；三轮按 C、F 顺序串行，保持 ChatGPT 会话，记录每个独立进程前的 CPU 使用率、可用内存、命令、耗时和退出码。计时包含 CLI 启动，保留操作系统文件缓存。操作数相对 inspect 草稿按独立设置逐项计数，两例各增加一次覆盖模式选择（actions/）。ParaView 使用 r13 归档的重排源单元原生结果，按 Source_Cell_ID 比较当前所有表面及剖面。","",
        "| 默认 full 的算例 | 完全相同的 VTP / 比较数 | 其他发生变化的文件 |","|---|---:|---|"]
    for k in "ABDE":
        rows=read(OUT/"compatibility"/k/"1/comparison.json")
        data=[r for r in rows if r["file"].endswith(".vtp")]
        other=[r["file"] for r in rows if not r["identical"] and not r["file"].endswith(".vtp")]
        lines.append(f"| {k} | {sum(r['identical'] for r in data)} / {len(data)} | {', '.join(other)} |")
    lines+=["","逐文件哈希、索引与构建报告的逐字段差异见 compatibility/。索引携带生成器版本；config_sha256 也包含本次独立输出目录覆盖项。报告记录本次运行时间及选用的覆盖模式。D 旧目录中的 validation/validation_summary.json 是 r14 图件脚本另行复制的验证摘要（figure_check/capture.py），新建站点只执行了构建。","",
        "## 回归与使用边界","","Python 常规 73 项、查看器 8 项、工作台 7 项、真实数据 8 项分别通过。Python 常规命令跳过的 8 项在真实数据命令中单独执行。见 tests/ 中的命令、退出码和日志。","",
        "25 个 T1 合成模型逐面计数均为多删 0、少删 0。逐模型面积、边共享计数见 T1/synthetic.csv，逐面对应见 T1/face_pairs.csv。另设精确可表示的 0.125 容差，分别测试缝宽 0、0.0625、0.125、0.25，后两种缝宽的两张缝面均保留。单独构造的局部接触案例有完整外露窄边，full 删除 1 面、sampled 删除 2 面。","",
        "两种模式共用中心及中心至各顶点中点的邻接测试，三角形共 4 点、四边形共 5 点，均排除同一单元。sampled 省略后续投影覆盖，未采到的外露部分可能与其余面一起被整面删除。分类中区分被删整面面积与真正未被对面覆盖的面积。焊接参考容差为 1e-7，比较多边形顶点集合及重数；几何焊接可移动顶点，另用原生单元和顶点核对。","",
        "## 图件","","Fig. 4 与 Fig. 6 沿用 r14 机位、Turbo 色谱及版面。复核图 4 的 C/F 分图、图 6 的整体与细部图，像素差见 figures/pixels.json。图 4 沿用 r14 的可见差异判据（RGB 任一通道差值大于 16 的像素比例大于 0.01%）。图 6 标题直接标注面数，随实际面数更新。",""]
    px=read(OUT/"figures/pixels.json")
    for k in "CF":
        diff=px["captures/case_"+k+".png"]
        lines.append(f"- 图 4 算例 {k}，{diff['delta_gt16']:,} / {diff['pixels']:,} 个像素超过 16 级阈值（{100*diff['fraction']:.5f}%），保留原图。")
    fig6=read(OUT/"figures/fig6_render.json")["panels"]
    lines.append(f"- 图 6 顶部图注，通用表面 {fig6['a']['faces']:,} 面 / {fig6['a']['bytes']/1e6:.1f} MB；快速模式 {fig6['b']['faces']:,} 面 / {fig6['b']['bytes']/1e6:.1f} MB（精确值 {fig6['b']['bytes']:,} 字节）。")
    for n,proof in read(OUT/"figures/print_check.json").items():
        lines.append(f"- 图 {n}，{proof['pixels'][0]} × {proof['pixels'][1]} px，{proof['dpi']} dpi，{proof['width_cm']} cm。")
    lines+=["","## 原始记录索引",""]
    for k in "CF":
        old="https://github.com/kuonijiwa/Sim2Web/tree/evidence/r14/paper_evidence/r14/"
        new="https://github.com/kuonijiwa/Sim2Web/tree/evidence/r16/paper_evidence/r16/"
        lines.append(f"- {k}：[r14 三轮原始数据]({old}timings/{k})，[r16 三轮数据与每字段误差]({new}timings/{k})，[逐面差异及主应力]({new}geometry)，[操作逐项清单]({new}actions/{k}.json)。")
    lines+=["","## 复现顺序","","在单独的 evidence/r14 检出中保留 r14 实测目录。设置 R14_REPO 指向该检出，R14_SCRATCH 指向其已归档的站点，R16_SCRATCH 指向新的临时目录。Python 环境使用当前候选 wheel，三个根目录及 Python 的实际路径见各命令原始记录。","",
        "1. 在仓库根目录运行 python paper_evidence/r16/run.py suites。该命令分别运行常规、查看器、工作台、25 个 T1 合成模型及真实数据测试。",
        "2. 运行 python paper_evidence/r16/run.py compare，核对 A、B、D、E 的整包文件清单与 VTP 哈希。",
        "3. 运行 python paper_evidence/r16/run.py timings，交替串行运行 C、F 三轮。",
        "4. 运行 python paper_evidence/r16/analysis.py compare 和 python paper_evidence/r16/actions.py，生成逐面、字段及操作清单。独立的 ParaView 原始数组沿用 r13 的归档。",
        "5. 运行 python paper_evidence/r16/figures.py 核对图件，随后运行 python paper_evidence/r16/report.py 汇总。",""]
    (OUT/"r16_REPORT.md").write_text("\n".join(lines),encoding="utf8")
if __name__=="__main__":
    generate()
