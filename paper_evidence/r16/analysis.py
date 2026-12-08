"""Use the r14 independent geometry and ParaView oracles, with r16 files."""
import csv
from collections import defaultdict, deque
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from run import OUT, OLD, SCRATCH, R14, ROOT, NAMES, save, digest, run
from sim2web.config import config_from_dict, load_config

sys.path.insert(0,str(OLD/"T1_contacts"))
import measure
from classify import run as classify_case
import classify

def synthetic():
    measure.out=OUT/"T1"
    measure.out.mkdir(exist_ok=True)
    measure.TEMP=SCRATCH
    def sampled(data,base_dir):
        data["geometry"]["contact_coverage"]="sampled"
        return config_from_dict(data,base_dir)
    measure.config_from_dict=sampled
    details=[]
    original_compare=measure.compare
    def audit(ref, product, q):
        refkeys=defaultdict(deque)
        for i,key in enumerate(classify.face_keys(ref)):
            refkeys[key].append(i)
        for i,key in enumerate(classify.face_keys(product)):
            match=refkeys[key].popleft() if refkeys[key] else None
            details.append([measure.cfg_title,i,match])
        for ids in refkeys.values():
            for i in ids:
                details.append([measure.cfg_title,None,i])
        return original_compare(ref,product,q)
    measure.compare=audit
    def named_config(data,base_dir):
        measure.cfg_title=data["title"]
        return sampled(data,base_dir)
    measure.config_from_dict=named_config
    measure.synthetic()
    with (measure.out/"face_pairs.csv").open("w",newline="",encoding="utf8") as stream:
        writer=csv.writer(stream)
        writer.writerow(["model","published_polygon","reference_polygon"])
        writer.writerows(details)
    with (measure.out/"synthetic.csv").open() as f:
        rows=list(csv.DictReader(f))
    errors=[r["test"] for r in rows if int(r["missing"]) or int(r["extra"])]
    print("Models:",len(rows),"face-multiset differences:",errors)
    if len(rows)!=25 or errors:
        raise SystemExit(1)

def cases(k):
    cfg=load_config(ROOT/"examples"/NAMES[k]/"sim2web.yaml")
    cfg.output.dir=str(SCRATCH/k/"site")
    return cfg,Path(cfg.resolved_stages()[0].file)

def compare(k):
    cfg,src=cases(k)
    full_site=SCRATCH/k/"full"
    run("geometry/"+k+"_full_build",[sys.executable,"-m","sim2web","build",ROOT/"examples"/NAMES[k]/"sim2web.yaml",
        "--no-viewer","--set","sections.enabled=false","--set","geometry.contact_coverage=full",
        "--set","output.dir="+str(full_site)])
    before=next((full_site/"model_cache").rglob("exterior_surface.vtp"))
    after=next(cfg.cache_dir.rglob("exterior_surface.vtp"))
    full,fast=pv.read(before),pv.read(after)
    old_record=json.loads((OLD/"timings"/k/"3/build.json").read_text())
    assert digest(before)==old_record["stages"][0]["layers"][0]["sha256"]
    data=measure.compare(full,fast,1e-8)
    save(OUT/"geometry"/(k+"_modes.json"),dict(full=full.n_cells,sampled=fast.n_cells,
         full_area=full.area,sampled_area=fast.area,full_sha256=digest(before),sampled_sha256=digest(after),**data))
    measure.out=OUT/"geometry"
    classify.out=measure.out
    measure.case=cases
    classify.case=cases
    measure.real(k)
    from geometry_audit import balances, reconcile
    delta=[]
    for state,left,right in [("full_only", full,fast),("sampled_only", fast,full)]:
        areas=left.compute_cell_sizes(length=False,volume=False)["Area"]
        for i in balances(right,left,classify.face_keys):
            delta.append(dict(which=state,face=i,source_cell=int(left.cell_data["Source_Cell_ID"][i]),
                              area=float(areas[i]),centroid=np.asarray(left.get_cell(i).center).tolist()))
    save(OUT/"geometry"/(k+"_mode_differences.json"),delta)
    classify_case(k)
    reconcile(k,cfg,src,fast,classify.face_keys)

def principal(k):
    cfg,_=cases(k)
    base=Path("F:/sim2web_r13_measurements/t6")/k
    native=np.load(base/"published_check/native.npy",mmap_mode="r")
    factor=json.loads((base/"job.json").read_text())["to_MPa"]
    peak=np.zeros(3)
    count=0
    for p in cfg.cache_dir.rglob("*.vtp"):
        mesh=pv.read(p)
        ids=np.asarray(mesh.cell_data["Source_Cell_ID"])
        values=np.column_stack([mesh.cell_data[f"Stress_{s}_Principal"] for s in ("Min","Mid","Max")])
        peak=np.maximum(peak,np.abs(native[ids]-values).max(axis=0))
        count+=len(ids)
    save(OUT/"geometry"/(k+"_principal.json"),dict(max_MPa=(peak*factor).tolist(),cell_occurrences=count,
         reference_sha256=digest(base/"published_check/native.npy")))

if __name__=="__main__":
    if sys.argv[1]=="synthetic":
        synthetic()
    else:
        for k in sys.argv[2:] or "CF":
            compare(k)
            principal(k)
