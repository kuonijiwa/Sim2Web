"""Generate manuscript-ready comparison from completed trials; fails on incomplete triplicates."""
import sys,statistics,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
out=Path(__file__).parent
def read(file):return json.loads((out/file).read_text(encoding="utf-8-sig"))
def med(values):
    return f"{statistics.median(values):.2f} [{min(values):.2f}–{max(values):.2f}]"
text=["**Table 2. Same-workstation comparison of two ParaView-to-Glance pipelines and Sim2Web.** Timings are seconds, reported as median [minimum–maximum] across three serial runs per case.","","| Case | Measure | ParaView → Glance, native input order | ParaView → Glance, reordered tensor | Sim2Web |","|---|---|---:|---:|---:|"]
short_time=[];short_ops=[];short_error=[]
for k in "ACDBF":
    cfg,_=case(k)
    index=json.loads((cfg.cache_dir/"index.json").read_text(encoding="utf8"))
    layer=next(l for l in index["stages"][0]["layers"] if l["role"]=="primary")
    actions=read(k+"_pv_actions.json");sa=read(k+"_sim_actions_detail.json")
    native=read(k+"_published_principal.json")
    runs={name:[read(f"{k}_{name}_{i}.json") for i in range(1,4)] for name in ("default","corrected","build","validate","sample")}
    assert all(r["exit_code"]==0 for group in runs.values() for r in group),(k,"incomplete timings")
    def times(name,key="wall_seconds"):return [r[key] for r in runs[name]]
    total=[a+b for a,b in zip(times("build"),times("validate"))]
    pmed=lambda group,key="wall_seconds":f"{statistics.median(times(group,key)):.2f}"
    short_time.append([k,pmed("default","seconds_open_to_html"),pmed("corrected","seconds_open_to_html"),pmed("build"),pmed("validate"),f"{statistics.median(total):.2f}",pmed("sample")])
    short_ops.append([k,len(actions["default"]),len(actions["corrected"]),len(sa["actions"]),pmed("corrected","reorder_seconds")])
    short_error.append([k,f"{max(native['check_default']['max_abs_mpa']):.3g}",f"{max(native['check']['max_abs_mpa']):.3g}",f"{max(native['check']['max_vs_published_mpa']):.3g}",native["check_default"]["false_tensile_cells"],native["check"]["false_tensile_cells"]])
    def row(label,a,b,c):text.append(f"| {k} | {label} | {a} | {b} | {c} |")
    row("Workflow actions, initial setup and execution",len(actions["default"]),len(actions["corrected"]),len(sa["actions"]))
    row("VTU to standalone HTML / static package (s)",med(times("default","seconds_open_to_html")),med(times("corrected","seconds_open_to_html")),med(times("build")))
    row("Additional tensor reorder (s, included above)","—",med(times("corrected","reorder_seconds")),"—")
    row("Full independent validation (s)","—","—",med(times("validate")))
    row("Build + full validation (s)","—","—",med([a+b for a,b in zip(times("build"),times("validate"))]))
    row("Validation with every tenth section (s)","—","—",med(times("sample")))
    row("Maximum principal error against source-derived Float64 values (MPa)",f"{max(native['check_default']['max_abs_mpa']):.3g}",f"{max(native['check']['max_abs_mpa']):.3g}","See Float32 rounding audit")
    row("Source cells in tension only in the native filter output (strict sign test)",native["check_default"]["false_tensile_cells"],native["check"]["false_tensile_cells"],"Reference sign")
    row("Maximum difference from published Sim2Web VTP values (MPa)",f"{max(native['check_default']['max_vs_published_mpa']):.3g}",f"{max(native['check']['max_vs_published_mpa']):.3g}","Reference VTP")
    row("Published primary faces",actions["surface_faces"],actions["surface_faces"],f"{layer['cells']} ({layer['id']})")
    size=sum(f.stat().st_size for f in cfg.output_dir.rglob("*") if f.is_file() and "validation" not in f.parts)
    row("Glance HTML / complete static package (decimal MB)",f"{statistics.median(times('default','html_bytes'))/1e6:.3f}",f"{statistics.median(times('corrected','html_bytes'))/1e6:.3f}",f"{size/1e6:.3f}")
text+=["","The corrected workflow adds one Programmable Filter and sets one script parameter. All source cells are checked against eigenvalues of a named-component symmetric tensor before Float32 publication. The VTP comparison instead uses Source_Cell_ID for each published cell occurrence. The strict sign test has no numerical dead band.","","Operations refer to independently displayed sections from a fresh project. Native default properties already equal to the requested values are excluded. Sim2Web operations reproduce the shipped configuration from the inspect draft, including presentation metadata. An existing ParaView state or a shipped Sim2Web configuration can be reused on subsequent runs. Calculation time does not measure human interaction time.","","Both ParaView columns include the final standalone HTML write. Sim2Web includes process startup and reports validation separately. Generic Extract Surface retains contacts and may combine excavation and exterior surfaces. Output geometries differ across tools. The existing GUI Trace and line-edit counts are supplemental workload indicators (supplement.csv). Previously published Glance first-frame times concern the earlier browser experiment and were not remeasured by this packaging test."]
(out/"TABLE_2_DETAIL.md").write_text("\n".join(text)+"\n",encoding="utf8")
def panel(header,rows):
    return ["| "+" | ".join(header)+" |","|"+"---|"*len(header),*["| "+" | ".join(map(str,row))+" |" for row in rows]]
compact=["**Table 2. Same-workstation comparison of native ParaView-to-Glance processing, component-reordered ParaView-to-Glance processing, and Sim2Web.**","","**(a) Median elapsed time (s), three independent process runs.**",""]
compact+=panel(["Case","ParaView default to HTML","ParaView reordered to HTML","Sim2Web build","Full validation","Build + full validation","Every tenth section"],short_time)
compact+=["","**(b) Actions to set up and execute the workflow.**",""]
compact+=panel(["Case","ParaView default","ParaView reordered","Sim2Web from draft","Reorder compute time (s)"],short_ops)
compact+=["","**(c) Principal stress agreement. Errors are maxima over the three principal stresses, in MPa.**",""]
compact+=panel(["Case","Default vs source","Reordered vs source","Reordered vs published VTP","False tensile cells, default","False tensile cells, reordered"],short_error)
compact+=["","Source comparisons cover all cells and use named-component Float64 eigenvalues. VTP comparisons cover cells actually published on surfaces and sections, using source identifiers. Sim2Web stores quantitative products as Float32. A strict positive sign defines tension.","","ParaView uses one actor per independently displayed section. The native and reordered pipelines differ by one filter and its script parameter. The operation count excludes unchanged default filter properties. Sim2Web counts separately changed settings, including presentation metadata, plus inspection, draft saving, build and validation. Published geometries differ, particularly for excavation and block contacts. Ranges across runs, package sizes, face counts and the timing boundaries are given in [the detailed table](TABLE_2_DETAIL.md)."]
(out/"TABLE_2.md").write_text("\n".join(compact)+"\n",encoding="utf8")
