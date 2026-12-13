"""Independently test the two rounding paths on actual published surface values in the small fixture."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
site=TEMP/"scale/smoke";m=pv.read(site/"grid.vtu");u=np.asarray(m.point_data["u"])
as32=np.linalg.norm(u,axis=1)
ref=np.sqrt(np.sum(np.asarray(u,dtype="d")**2,axis=1)).astype("f4")
rows=[]
for path in sorted((site/"site/model_cache").rglob("*surface.vtp")):
    s=pv.read(path);ids=s.point_data["Source_Point_ID"];obs=np.asarray(s.point_data["TotalDisplacement"])
    a=as32[ids];b=ref[ids]
    different=np.flatnonzero(obs.view("u4")!=b.view("u4"))
    ulps=abs(obs.view("u4").astype("i8")-b.view("u4").astype("i8"))
    row=dict(layer=path.name,points=len(ids),mismatches_vs_native_f32_norm=int(np.count_nonzero(obs.view("u4")!=a.view("u4"))),mismatches_vs_f64_norm_rounded=len(different),max_abs=float(np.max(np.abs(obs.astype("d")-b))),max_ulp=int(ulps.max()))
    if len(different):
        i=different[0];j=ids[i]
        row["example"]=dict(node=int(j),u=u[j].tolist(),published=float(obs[i]),f32_norm=float(as32[j]),f64_norm_rounded=float(ref[j]))
    rows.append(row)
save(Path(__file__).with_name("float32_norm.json"),rows)


# The generator provides an exact independent formula for the nodal input,
# so the large VTU files need not be loaded just to check surface tuples.
import shutil
out=Path(__file__).parent
for case_name in ("5M","10M"):
    directory=TEMP/"scale"/case_name/"site"
    source=json.loads((out/(case_name+"_source.json")).read_text())
    nx,ny,nz=source["shape"]
    results=[]
    successful=[p for p in (out/f"{case_name}_{i}_build.json" for i in (1,2,3)) if p.exists() and json.loads(p.read_text())["exit_code"]==0]
    if not successful:continue
    for path in sorted((directory/"model_cache").rglob("*surface.vtp")):
        surface=pv.read(path);ids=surface.point_data["Source_Point_ID"]
        x=ids%(nx+1);y=(ids//(nx+1))%(ny+1);z=ids//((nx+1)*(ny+1))
        vector=np.column_stack([1e-4*x,2e-4*y,-3e-4*(nz-z+x/nx)]).astype("f4")
        native=np.linalg.norm(vector,axis=1);reference=np.linalg.norm(vector.astype("d"),axis=1).astype("f4")
        data=surface.point_data["TotalDisplacement"]
        results.append(dict(layer=path.name,points=len(ids),mismatches_vs_native_f32_norm=int(np.count_nonzero(data.view("u4")!=native.view("u4"))),mismatches_vs_f64_norm_rounded=int(np.count_nonzero(data.view("u4")!=reference.view("u4"))),max_abs=float(abs(data.astype("d")-reference).max()),max_ulp=int(abs(data.view("u4").astype("i8")-reference.view("u4").astype("i8")).max())))
    save(out/(case_name+"_norm.json"),results)
    for f in (directory/"validation").glob("validation_*"):
        if f.is_file():shutil.copyfile(f,out/(case_name+"_last_sample_"+f.name))
