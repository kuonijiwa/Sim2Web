"""Count draft-to-example edits with the r14 independent-setting definition."""
import sys
import yaml
from run import ROOT,NAMES,OUT,save
from sim2web.config import load_config,config_from_dict
from sim2web.inspect import inspect_vtu,draft_config

def leaves(value,path=""):
    if isinstance(value,dict):
        return {k:v for name,item in value.items() for k,v in leaves(item,(path+"."+name).strip(".")).items()}
    if isinstance(value,list) and any(isinstance(v,dict) for v in value):
        return {k:v for i,item in enumerate(value) for k,v in leaves(item,f"{path}[{i}]").items()}
    return {path:value}

for k in "CF":
    cfg=load_config(ROOT/"examples"/NAMES[k]/"sim2web.yaml")
    source=cfg.resolved_stages()[0].file
    raw=draft_config(inspect_vtu(source),cfg.input.stages[0].file)
    a=leaves(config_from_dict(yaml.safe_load(raw),cfg.base_dir).to_dict())
    b=leaves(cfg.to_dict())
    edits=[dict(setting=s,before=a.get(s),after=b.get(s)) for s in sorted(a.keys()|b.keys())
           if s!="output.dir" and a.get(s)!=b.get(s) and not(a.get(s) in (None,[],{}) and b.get(s) in (None,[],{}))]
    save(OUT/"actions"/(k+".json"),dict(settings=edits,actions=["Open VTU in inspect","Save draft",
        *["Set "+r["setting"] for r in edits],"Run build","Run full validate"]))
