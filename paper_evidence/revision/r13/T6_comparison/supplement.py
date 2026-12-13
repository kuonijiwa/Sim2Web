"""Supplemental r4 native trace counts and source YAML/draft line edits. Excludes blank/comment lines."""
import sys,difflib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from sim2web.inspect import draft_config,inspect_vtu
from sim2web.config import config_from_dict
import yaml
def leaves(value, path=""):
    if isinstance(value,dict):
        return {key:item for k,v in value.items() for key,item in leaves(v,(path+"."+k).strip(".")).items()}
    if isinstance(value,list) and any(isinstance(v,dict) for v in value):
        return {key:item for i,v in enumerate(value) for key,item in leaves(v,f"{path}[{i}]").items()}
    return {path:value}
out=Path(__file__).parent;rows=[]
for k in "ACDBF":
    cfg,src=case(k)
    draft=draft_config(inspect_vtu(src),cfg.input.stages[0].file)
    before=leaves(config_from_dict(yaml.safe_load(draft),cfg.base_dir).to_dict())
    after=leaves(cfg.to_dict())
    edits=[dict(setting=p,before=before.get(p),after=after.get(p)) for p in sorted(before.keys()|after.keys()) if p!="output.dir" and before.get(p)!=after.get(p) and not (before.get(p) in (None,[],{}) and after.get(p) in (None,[],{}))]
    save(out/(k+"_sim_actions_detail.json"),dict(settings=edits,actions=["Open VTU in inspect","Save draft",*["Set "+e["setting"] for e in edits],"Run build","Run full validate"]))
    lines=lambda s:[l for l in s.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    a,b=lines(draft),lines(cfg.source_text)
    change=difflib.SequenceMatcher(None,a,b,autojunk=False)
    edits=sum(max(i2-i1,j2-j1) for op,i1,i2,j1,j2 in change.get_opcodes() if op!="equal")
    native=ROOT.parent/"codex_run_2026-11-21_r4"/"cases"/k/"paraview_gui_native_trace.py"
    rows.append(dict(case=k,r13_draft_noncomment_lines=len(a),r13_final_noncomment_lines=len(b),changed_lines_including_inline_comments=edits,archived_r4_native_gui_trace_lines=len(lines(native.read_text(encoding="utf-8-sig"))) if native.exists() else None))
table(out/"supplement.csv",rows)


import subprocess
subprocess.run([sys.executable,str(out/"table2.py")],check=True)
