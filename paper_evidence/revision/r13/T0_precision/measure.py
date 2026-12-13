"""Rebuild, read every VTP. Compare direct quantities via IDs and derived fields at original nodes/cells."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from sim2web.pipeline import build
from sim2web.fields import PRINCIPAL_FIELDS
from sim2web.vtkxml import component_names
from sim2web.writer import sha256_file

out = Path(__file__).parent
def measure(key, existing_cache=None):
    cfg, src = case(key)
    if existing_cache is None:
        build(cfg, copy_viewer=True)
        cache=cfg.cache_dir
    else:
        cache=existing_cache
        stage=json.loads((cache/"index.json").read_text(encoding="utf8"))["stages"][0]
        assert stage["source"]["sha256"]==sha256_file(src)
    mesh = pv.read(src)
    disp = cfg.fields.displacement.name
    stress = cfg.fields.stress.name
    u, s = np.asarray(mesh[disp]), np.asarray(mesh[stress])
    order, method = cfg.resolve_stress_order(src)
    assoc = "cell" if stress in mesh.cell_data else "point"
    summary = dict(source=src.name,sha256=sha256_file(src),coordinates=str(mesh.points.dtype),displacement=str(u.dtype),stress=str(s.dtype),order=order,names=component_names(src).get(stress),method=method,stress_association=assoc)
    save(out / (key+"_source.json"),summary)
    tensor = np.empty((len(s),3,3), dtype="float64")
    for i, a in enumerate("XYZ"):
        for j, b in enumerate("XYZ"):
            col = "".join(sorted((a,b)))
            tensor[:,i,j] = s[:,order.index(col if col in order else col[::-1])]
    eig = np.linalg.eigvalsh(tensor)
    del tensor
    refs = {"coordinates":("point",np.asarray(mesh.points)),"TotalDisplacement":("point",np.linalg.norm(u,axis=1))}
    for j,a in enumerate("XYZ"):
        refs[a+"_Disp"] = ("point",u[:,j])
        refs["Stress_"+a+a] = (assoc,s[:,order.index(a+a)])
        refs[PRINCIPAL_FIELDS[j]] = (assoc,eig[:,j])
    accum = {}
    for product in sorted(cache.rglob("*.vtp")):
        data = pv.read(product)
        for name,(association,ref) in refs.items():
            arrays = data.point_data if association == "point" else data.cell_data
            idname = "Source_Point_ID" if association == "point" else "Source_Cell_ID"
            if idname not in arrays: continue
            obs = np.asarray(data.points if name == "coordinates" else arrays[name])
            ids = np.asarray(arrays[idname])
            if ids.min()<0 or ids.max()>=len(ref): raise ValueError((product,name,"bad source ids"))
            orig = ref[ids]
            assert obs.dtype == np.float32
            err = np.abs(obs.astype("d")-orig.astype("d"))
            denom = np.abs(orig.astype("d"))
            rel = np.divide(err,denom,where=denom>0,out=np.zeros_like(err))
            r = accum.setdefault(name,dict(case=key,array=name,reference_dtype=str(ref.dtype),published_dtype=str(obs.dtype),source_max_abs=float(np.max(np.abs(ref))),max_abs=0.,max_relative_to_source_max=None,max_per_value=0.,bit_mismatches=0,values=0,files=0))
            r["max_abs"] = max(r["max_abs"],float(err.max()))
            r["max_per_value"] = max(r["max_per_value"],float(rel.max()))
            r["bit_mismatches"] += int(np.count_nonzero(obs.view("uint32")!=orig.astype("float32").view("uint32")))
            r["values"] += obs.size
            r["files"] += 1
            if r["source_max_abs"]: r["max_relative_to_source_max"] = r["max_abs"]/r["source_max_abs"]
    table(out/(key+".csv"),list(accum.values()))
    print(key,summary,flush=True)
if __name__=="__main__":
    for key in sys.argv[1:] or [*list("ABCDEFGH"), "G_plate"]: measure(key)
