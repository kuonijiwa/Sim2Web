"""Build one asymmetric tensor eight ways through the public CLI."""
import sys,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
import yaml
from sim2web.inspect import inspect_vtu,draft_config
from sim2web.fields import PRINCIPAL_FIELDS
out=Path(__file__).parent
folder=TEMP/"order"
folder.mkdir(parents=True,exist_ok=True)
base="XX YY ZZ XY XZ YZ".split()
other="XX YY ZZ XY YZ XZ".split()
rows=[]
for label,physical,names,declared,check in [
    ("original",base,base,None,True),("swap",other,other,None,True),
    ("arbitrary",base[::-1],base[::-1],None,True),("missing",base,None,None,True),
    ("contradiction",base,base,",".join(other),True),("explicit_override",base,base,",".join(other),False),
    ("abaqus_alias",base,"S11 S22 S33 S12 S13 S23".split(),None,True),
    ("alias_declared",base,"S11 S22 S33 S12 S13 S23".split(),",".join(base),True),
    ("alias_override",base,"S11 S22 S33 S12 S13 S23".split(),",".join(base),False),
    ("lowercase",other,[s.lower() for s in other],None,True),
    ("unnamed_declared",base,None,",".join(base),True)]:
    m=pv.ImageData(dimensions=(2,2,2)).cast_to_unstructured_grid()
    values=dict(zip(base,[-19.,-12.,-2.,3.,7.,1.]))
    m.cell_data["Stress"]=np.array([[values[x] for x in physical]])
    a=m.GetCellData().GetArray("Stress")
    for i,n in enumerate(names or []): a.SetComponentName(i,n)
    path=folder/(label+".vtu")
    m.save(path)
    f={"name":"Stress","check_file_order":check,"unit_check":False}
    if declared: f["order"]=declared
    config=dict(schema="sim2web-config/1",title=label,input={"stages":[{"file":path.name,"name":"test"}]},fields={"stress":f},geometry={"primary":"exterior","exterior":{"enabled":True},"excavation":{"enabled":False}},sections={"enabled":False},output={"dir":label})
    cfg=folder/(label+".yaml")
    cfg.write_text(yaml.safe_dump(config),encoding="utf8")
    cmd=[sys.executable,"-m","sim2web","build",str(cfg),"--no-viewer"]
    start=time.perf_counter()
    p=subprocess.run(cmd,capture_output=True,text=True)
    row=dict(test=label,command=cmd,exit=p.returncode,seconds=time.perf_counter()-start,log=p.stdout+p.stderr)
    if not p.returncode:
        v=pv.read(next((folder/label).rglob("exterior_surface.vtp")))
        row["principal"]=[float(v[n][0]) for n in PRINCIPAL_FIELDS]
        row["same_as_original"]=not rows or row["principal"]==rows[0]["principal"]
        vcmd=[sys.executable,"-m","sim2web","validate",str(cfg)]
        started=time.perf_counter()
        validation=subprocess.run(vcmd,capture_output=True,text=True)
        row["validation"]={"command":vcmd,"exit":validation.returncode,"seconds":time.perf_counter()-started,"log":validation.stdout+validation.stderr}
    if label=="missing":
        row["draft_order_line"]=[x.strip() for x in draft_config(inspect_vtu(path),path.name).splitlines() if "order:" in x]
    rows.append(row)
    save(out/"builds.json",rows)
    print(label,p.returncode,row.get("principal"),flush=True)
