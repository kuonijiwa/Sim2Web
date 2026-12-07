"""Produce English tables and line-addressable numeric records from completed trials."""
import json,csv,statistics
from pathlib import Path
from common import HERE,ROOT,TEMP
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def med(vals,d=2):
    a=list(vals)
    return f"{statistics.median(a):.{d}f} [{min(a):.{d}f}–{max(a):.{d}f}]" if a else "unmeasured"
def switch_times(values):
    samples=list(values)
    if len(samples)<2:
        return med(samples)
    p95=statistics.quantiles(samples,n=100,method="inclusive")[94]
    return f"{med(samples)} (p95 {p95:.2f})"
def table(header,rows):
    return ["| "+" | ".join(header)+" |","|"+"---|"*len(header),*["| "+" | ".join(map(str,row))+" |" for row in rows]]
def write(k,lines):
    (HERE/f"r14_TABLE_{k}.md").write_text("\n".join(lines)+"\n",encoding="utf8")
def trials(k,action):
    result=[read(p) for p in sorted((HERE/"timings"/k).glob("*/"+action+".json"))]
    assert len(result)==3 and all(r["exit_code"]==0 for r in result),(k,action,"incomplete successful triplicates")
    return result
def summaries(k):
    b=trials(k,"build");v=trials(k,"validate")
    f=b[0]["stages"][0];primary=next(l for l in f["layers"] if l["role"]=="primary")
    return f,primary,b,v
def generate():
    names={"A":("FLAC3D","Underground caverns","Cell, MPa"),"B":("FLAC3D","Excavated slope","Cell, Pa"),"C":("3DEC","Discontinuous slope","Cell, MPa"),"D":("FLAC3D","Deep foundation pit","Cell, MPa"),"E":("OpenGeoSys","Two-layer slope","Nodal, Pa"),"F":("3DEC","Blocky slope","Cell, MPa"),"G":("Abaqus","Crankshaft","Nodal, model units"),"G_plate":("Abaqus","Plate","Nodal, model units"),"H":("MOOSE","Elastic patch","Cell, model units")}
    numbers=[];t1=[];t3=[];t2=[];ops=[];eigen=[];size_frame=[]
    for k,(solver,model,assoc) in names.items():
        f,primary,b,v=summaries(k)
        src=f["source"]; mb=src["bytes"]/1e6
        prior=read(HERE/"r13_baseline/source_inventory.json")[k]["source"]
        assert all(src[item]==prior[item] for item in ("cells","bytes","sha256")),(k,src,prior)
        t1.append([k,solver,model,f"{src['cells']:,}",f"{mb:.4f}",assoc])
        pack=[q["package_bytes"]/1e6 for q in b];bt=[q["seconds"] for q in b];vt=[q["seconds"] for q in v]
        frac=100*(1-primary["bytes"]/src["bytes"])
        numbers.append(dict(case=k,cells=src["cells"],source_bytes=src["bytes"],source_sha256=src["sha256"],
                     main_faces=primary["cells"],main_bytes=primary["bytes"],primary_reduction_percent=frac,sections=f["sections"],package_MB=pack,build_s=bt,validate_s=vt))
        if k in "ABCDEF":
            t3.append([k,f"{mb:.3f}",f"{primary['kind']}, {primary['cells']:,}",f"{primary['bytes']/1e6:.3f}",f"{frac:.2f}%",f["sections"],med(pack,3),med(bt),"—"])
        if k in "ABCDF":
            old=(HERE/"r13_baseline/T6_comparison/TABLE_2_DETAIL.md").read_text(encoding="utf8").splitlines()
            line=next(l for l in old if l.startswith(f"| {k} | VTU to standalone")).split("|")
            st=[q["seconds"] for q in trials(k,"sample")]
            t2.append([k,line[3].strip(),line[4].strip(),med(bt),med(vt),med(x+y for x,y in zip(bt,vt)),med(st)])
            act=read(HERE/f"r13_baseline/T6_comparison/{k}_pv_actions.json"); new=read(HERE/f"comparison/{k}_sim_actions_detail.json")
            ops.append([k,len(act["default"]),len(act["corrected"]),len(new["actions"])])
            html=next(l for l in old if l.startswith(f"| {k} | Glance HTML /")).split("|")
            first=[q["navigationToFirstImageMs"] for q in read(HERE/f"web/{k}_browser.json")["runs"]]
            archived=read(ROOT/"paper_evidence/comparison_paraview_glance/windows_r4/comparison_results.json")["cases"].get(k,{})
            glance=archived.get("M4",{}).get("ParaView_Glance",{})
            size_frame.append([k,html[3].strip(),html[4].strip(),med(pack,3),
                               med(glance.get("first_image_ms",[]),1),med(first,1)])
            pv=read(HERE/f"r13_baseline/T6_comparison/{k}_published_principal.json");res=read(HERE/f"comparison/{k}_principal.json")
            eigen.append([k,f"{max(pv['check_default']['max_abs_mpa']):.3g}",f"{max(pv['check']['max_abs_mpa']):.3g}",f"{max(res['max_MPa']):.3g}",pv["check_default"]["false_tensile_cells"],pv["check"]["false_tensile_cells"]])
    (HERE/"case_numbers.jsonl").write_text("".join(json.dumps(n)+"\n" for n in numbers),encoding="utf8")
    write(1,["**Table 1. Source models used for verification.**","","Case A reports the final stage. G includes two independent vendor examples. MB denotes 1,000,000 bytes.","",*table(["Case","Solver","Model","Source cells","Source MB","Stress association and unit"],t1)])
    write(2,["**Table 2. Same-workstation ParaView-to-Glance and Sim2Web comparison.**","","Seconds are median [minimum–maximum] across three independent processes. ParaView 5.13.3 results are retained from r13. Sim2Web uses v0.2.1. A sampled check examines every tenth section on each axis.","",*table(["Case","Default ParaView → HTML","Reordered ParaView → HTML","Build","Full validation","Build + validation","Sampled validation"],t2),"","Setup and execution, counted by individual setting, filter or command.","",*table(["Case","Default ParaView","Reordered ParaView","Sim2Web from draft"],ops),"","Maximum principal stress differences are in MPa. Source comparisons and false-tension counts cover all source cells. The VTP column uses source-cell IDs represented in published surfaces and sections.","",*table(["Case","Default vs source","Reordered vs source","Reordered vs published VTP","False tensile, default","False tensile, reordered"],eigen),"","Package sizes use decimal MB. Browser first-frame time is the navigation-to-first-render interval in three fresh Chromium sessions.","",*table(["Case","Default Glance HTML (MB)","Reordered Glance HTML (MB)","Sim2Web site (MB)","Archived Glance first image (ms)","Sim2Web first frame (ms)"],size_frame),"","The timing comparison above ends at Glance HTML export. Glance startup values use the r4 split viewer/scene protocol, Chrome 160, and a model-draw marker followed by two animation frames. The r14 Sim2Web startup uses its first-render event in Chrome 161. Startup values from these two protocols are descriptive. Sim2Web constructs a static site with declared sections and provenance; validation is timed separately."])
    write(3,["**Table 3. Publication size and build time on the Windows workstation.**","","Sizes use decimal MB. The package includes the viewer, index, build report and geometry. Timing excludes validation. Linux build times were not measured for v0.2.1.","",*table(["Case","Input MB","Primary surface, faces","Primary MB","Reduction","Sections","Package MB","Build s (Windows)","Build s (Linux)"],t3)])
def web_table():
    src=(ROOT/"paper_evidence/web_slicing_figures_stages/web_slicing/table6.md").read_text(encoding="utf8").splitlines()
    lines=["**Table 4. Browser-side, trame server-side and build-time sections on the same workstation.**","","A / C denotes the two cases. The browser and trame columns retain r6 values. For Sim2Web, first view, first visits and revisits are reported as median [minimum–maximum]. Switch rows add p95 by linear interpolation, as in r6. The retained r6 switch columns give median / p95. Memory values are peak JS heap / summed process working set in MB."]
    for net in ("LAN","4G"):
        lines+=["",f"**{net}**",""]
        entries={}
        for k in "AC":
            raw=read(HERE/f"web/{k}_W_{net}.json")
            assert len(raw["cold"])>=3 and all(q["status"]=="ok" for q in raw["cold"])
            cold=raw["cold"]; sw=raw["switches"]
            entries[k]={"Transfer":med((sum(q["transferAtFirst"].values())/1e6 for q in cold)),
                "Time":med((q["first"]["ms"]/1000 for q in cold),3),
                "Browser":f"{max(q['jsHeapPeak'] for q in cold)/1e6:.2f} / {max(q['memory']['chrome_rss'] for q in cold)/1e6:.2f}",
                "Per-section":switch_times(q["timing"]["ms"] for q in sw),"First-visit":switch_times(q["timing"]["ms"] for q in raw["warmup"] if not q["timing"].get("cached"))}
        i=src.index("## LAN" if net=="LAN" else "## Site 4G")
        idx=next(j for j in range(i,len(src)) if src[j].startswith("| Item"))
        rows=[]
        for line in src[idx+2:]:
            if not line.startswith("|"):break
            cols=[v.strip() for v in line.strip("|").split("|")];name=cols[0].split(" ")[0]
            if name in entries["A"]:
                cols[-1]=" / ".join(k+" "+entries[k][name] for k in "AC")
            rows.append(cols)
        rows.append(["First-visit section switch (ms)","See r6 protocol","See r6 protocol"," / ".join(k+" "+entries[k]["First-visit"] for k in "AC")])
        lines+=table(["Item","Browser-side","Server-side (trame)","Sim2Web 0.2.1"],rows)
    write(4,lines)
if __name__=="__main__":
    generate();web_table()
