"""Compare independently labelled excavation with the implemented infinity-norm rule."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from sim2web.regions import identify_void,label_void_mask,stress_void_mask
from sim2web.config import config_from_dict
from sim2web.pipeline import build
from sim2web.geometry import excavation_boundary
from sim2web.fields import attach_source_ids
from collections import Counter
out=Path(__file__).parent
def face_ids(mesh,mask,tol):
    if not mask.any() or mask.all(): return Counter()
    data=excavation_boundary(mesh.extract_cells(~mask),mesh.extract_cells(mask),tol)
    pids=data.point_data["Source_Point_ID"]
    off=data.GetPolys().GetOffsetsArray()
    from vtk.util.numpy_support import vtk_to_numpy
    ofs=vtk_to_numpy(off); pts=vtk_to_numpy(data.GetPolys().GetConnectivityArray())
    return Counter((int(cid),*sorted(map(int,pids[pts[ofs[i]:ofs[i+1]]]))) for i,cid in enumerate(data.cell_data["Source_Cell_ID"]))
def real(key):
    cfg,src=case(key)
    m=pv.read(src); exc=cfg.geometry.excavation; stress=cfg.fields.stress.name
    declared=exc.label_fields or cfg.category_names
    text_arrays=[name for name in m.cell_data if np.asarray(m.cell_data[name]).dtype.kind in "USO"]
    fields=list(dict.fromkeys([*declared,*text_arrays]))
    labels,used=label_void_mask(m,fields,exc.label_tokens)
    r=dict(case=key,fields=fields,tokens=exc.label_tokens,matched=used,cells=m.n_cells,label_count=int(labels.sum()),group_values={n:np.unique(m.cell_data[n]).astype(str).tolist()[:50] for n in fields if n in m.cell_data})
    if stress in m.cell_data:
        sm=stress_void_mask(m,stress,exc.null_threshold)
        r["stress_count"]=int(sm.sum())
        if used:
            attach_source_ids(m)
            a=face_ids(m,labels,exc.contact_tolerance); b=face_ids(m,sm,exc.contact_tolerance)
            r.update(label_faces=sum(a.values()),stress_faces=sum(b.values()),face_jaccard=sum((a&b).values())/max(1,sum((a|b).values())),only_label_faces=list((a-b).elements()),only_stress_faces=list((b-a).elements()))
        if key in ("A","B","D") or key in STAGED_A:
            retained=~labels if used else ~identify_void(m,cfg).mask
            s=m.cell_data[stress].astype("d")*{"MPa":1,"Pa":1e-6,"kPa":1e-3}[cfg.fields.stress.unit]
            r["retained_basis"]="labels" if used else identify_void(m,cfg).method
            r["thresholds_MPa"]=[1e-6,1e-4,.01,1]
            order=cfg.resolve_stress_order(src)[0]
            frob=np.sqrt(sum((1 if k[0]==k[1] else 2)*s[:,j]**2 for j,k in enumerate(order)))
            for name,values in [("max_abs",np.max(abs(s),axis=1)),("tensor_frobenius",frob)]:
                r[name]={population:[int(np.sum(values[sel]<x)) for x in r["thresholds_MPa"]] for population,sel in [("retained",retained),("all_exported",np.ones(len(s),bool))]}
    save(out/(key+".json"),r)
def synthetic():
    cfg,_=case("A"); exc=cfg.geometry.excavation
    exc.enabled=True; exc.strategy="stress";exc.label_fields=["label"];exc.label_tokens=["excavated"];exc.required=False
    main=pv.ImageData(dimensions=(5,3,3)).cast_to_unstructured_grid()
    isolated=pv.ImageData(dimensions=(2,2,2),origin=(8.,0,0)).cast_to_unstructured_grid()
    m=pv.merge([main,isolated],merge_points=False)
    c=m.cell_centers().points
    loose=int(np.argmax(c[:,0])); others=np.flatnonzero(c[:,0]<5)[:3]
    void,unloaded,residual=map(int,others)
    tags=np.full(m.n_cells,"solid",dtype="U12");tags[void]="excavated";m.cell_data["label"]=tags
    s=np.ones((m.n_cells,6));s[[void,unloaded,loose]]=0;s[residual]=[1e-3,0,0,0,0,0];m.cell_data[cfg.fields.stress.name]=s
    rows=[]
    for threshold in [1e-8,1e-6,1e-4,1e-3,.002,.01]:
        exc.null_threshold=threshold
        v=identify_void(m,cfg)
        dest=TEMP/"zero_fixture"/str(threshold)
        dest.mkdir(parents=True,exist_ok=True);m.save(dest/"fixture.vtu")
        c=config_from_dict({"schema":"sim2web-config/1","title":"Zero-stress ambiguity","input":{"stages":[{"file":"fixture.vtu","name":"fixture"}]},"fields":{"stress":{"name":cfg.fields.stress.name,"order":"XX,YY,ZZ,XY,XZ,YZ","unit":"MPa","unit_check":False},"categories":[{"name":"label"}]},"geometry":{"primary":"exterior","exterior":{"enabled":True,"internal_faces":"keep","split_by_group":False},"excavation":{"enabled":True,"strategy":"stress","label_fields":["label"],"label_tokens":["excavated"],"null_threshold":threshold}},"sections":{"enabled":False}},base_dir=dest)
        built=build(c,copy_viewer=False)
        diag=built.stages[0].report["void_diagnostics"]
        assert diag["near_null_retained_cells"]==v.diagnostics["near_null_retained_cells"] and diag["label_agreement"]==v.diagnostics["label_agreement"]
        rows.append(dict(threshold_MPa=threshold,actual_void=void,unloaded=unloaded,detached=loose,residual=residual,classified_void=np.flatnonzero(v.mask).tolist(),diagnostics=diag))
    save(out/"synthetic.json",rows)
if __name__=="__main__":
    synthetic()
    for key in [*list("ABCDEFGH"),"G_plate",*STAGED_A]: real(key)
