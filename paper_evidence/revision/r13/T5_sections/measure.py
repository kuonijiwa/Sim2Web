"""Compare at actual cut vertices. Count invalid probes separately. Double precision before publication."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
import vtk
from sim2web.config import config_from_dict
from sim2web.pipeline import build
out=Path(__file__).parent
def probe(source,points):
    target=pv.PolyData(np.asarray(points,dtype="d"))
    p=vtk.vtkProbeFilter();p.SetSourceData(source);p.SetInputData(target);p.Update()
    d=pv.wrap(p.GetOutput())
    return d,d["vtkValidPointMask"].astype(bool)
def grid(n,kind,aspect,angle):
    ticks=np.linspace(0,1,n+1)
    m=pv.RectilinearGrid(ticks,ticks,ticks).cast_to_unstructured_grid()
    # RectilinearGrid may yield axis-aligned VTK_VOXEL (11). Convert its local
    # node order to VTK_HEXAHEDRON (12) before twisting or splitting wedges.
    if np.all(m.celltypes==11):
        h=m.cells.reshape(-1,9)[:,1:][:,[0,1,3,2,4,5,7,6]]
        m=pv.UnstructuredGrid(np.column_stack([np.full(len(h),8),h]).ravel(),np.full(len(h),12,np.uint8),m.points)
    assert np.all(m.celltypes==12)
    if kind=="tet4": m=m.triangulate()
    if kind=="wedge":
        h=m.cells.reshape(-1,9)[:,1:]
        wedges=np.vstack([h[:,[0,1,2,4,5,6]],h[:,[0,2,3,4,6,7]]])
        m=pv.UnstructuredGrid(np.column_stack([np.full(len(wedges),6),wedges]).ravel(),np.full(len(wedges),13,np.uint8),m.points)
    x,y,z=m.points.copy().T
    theta=np.deg2rad(angle)*z
    m.points=np.column_stack([aspect*((x-.5)*np.cos(theta)-(y-.5)*np.sin(theta)),(x-.5)*np.sin(theta)+(y-.5)*np.cos(theta),z])
    return m
def published(mesh,label,fields,axis,value,discontinuous=False):
    folder=TEMP/"section_fixtures"/label
    folder.mkdir(parents=True,exist_ok=True)
    mesh.save(folder/"source.vtu")
    cfg=config_from_dict({"schema":"sim2web-config/1","title":label,"input":{"stages":[{"file":"source.vtu","name":"test"}]},"fields":{"extra":[{"name":f,"association":"point"} for f in fields]},"geometry":{"primary":"exterior","exterior":{"enabled":True,"split_by_group":False,"internal_faces":"keep"}},"sections":{"axes":[axis],"placement":"explicit","positions":{axis:[value]},"min_points":0,"preserve_discontinuities":discontinuous}},base_dir=folder)
    build(cfg,copy_viewer=False,quality=False,log=lambda msg:None)
    paths=list(cfg.cache_dir.rglob("slice_*.vtp"))
    assert len(paths)==1
    return pv.read(paths[0])
def funcs(p,aspect):
    x,y,z=p.T
    return {"x2":x*x,"xy":x*y,"sin":np.sin(x/aspect+.3)*np.cos(2*y+z)}
rows=[]
for kind in ("hex8","tet4","wedge"):
    for aspect,angle in [(1,0),(10,0),(50,0),(1,30),(1,60)]:
        prev={}
        for n in (4,8,16):
            m=grid(n,kind,aspect,angle)
            for k,a in funcs(m.points,aspect).items(): m.point_data[k]=a
            cut=published(m,f"{kind}_{aspect}_{angle}_{n}",["x2","xy","sin"],"x",aspect/12)
            # Match the package's coordinates/values. Probe both at stored and native coordinates.
            pts=cut.points.astype("float32")
            p,valid=probe(m,pts)
            for k,exact in funcs(pts.astype("d"),aspect).items():
                obs=np.asarray(cut[k],dtype="float32").astype("d")
                diff=abs(obs[valid]-p[k][valid])
                ae=abs(obs-exact); pe=abs(p[k][valid]-exact[valid])
                e=float(ae.max()); old=prev.get(k)
                rows.append(dict(kind=kind,aspect=aspect,twist_degrees=angle,n=n,field=k,vtk_type=int(m.celltypes[0]),analytic_max_abs=float(abs(exact).max()),vertices=len(obs),invalid=int((~valid).sum()),max_probe=float(diff.max()),max_probe_relative_source_scale=float(diff.max()/max(float(np.max(abs(m[k]))),1e-300)),rms_probe=float(np.sqrt(np.mean(diff**2))),max_analytic=e,probe_max_analytic=float(pe.max()),order=np.log2(old/e) if old and e>1e-13 and old>1e-13 else None))
                prev[k]=e
table(out/"refinement.csv",rows)
left=grid(2,"hex8",1,0);right=left.copy();right.points[:,0]+=1
left.point_data["jump"]=np.ones(left.n_points);right.point_data["jump"]=np.full(right.n_points,7.)
m=pv.merge([left,right],merge_points=False)
cut=published(m,"jump",["jump"],"z",.375,True)
faces=cut.points[:,0]==.5
pairs={}
for pt,val in zip(cut.points[faces],cut["jump"][faces]): pairs.setdefault(str(pt.tolist()),[]).append(float(val))
save(out/"jump.json",dict(expected=[1,7],values=pairs,all_both=all(sorted(set(v))==[1,7] for v in pairs.values()) and bool(pairs)))
