import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import pyvista as pv
import vtk
import numpy as np
from collections import Counter
out=Path(__file__).parent
cfg,src=case("G"); linear=pv.read(src);raw=np.load(TEMP/"crankshaft_odb.npz")
types=[k.decode() for k in raw["types"]];pt=raw["points"]
assert pt.shape==linear.points.shape and np.allclose(pt,linear.points,rtol=1e-8,atol=1e-7)
vtktypes={4:10,6:13,8:12,10:24,15:26,20:25}
corners={10:4,15:6,20:8}
cells=[];vt=[];dev=[];frac=[];idx=raw["connectivity"];offs=raw["offsets"]
corner_ids=linear.cell_connectivity;corner_offsets=linear.offset
for i,t in enumerate(types):
    ids=idx[offs[i]:offs[i+1]];n=len(ids)
    assert t.startswith("C3D") and n in vtktypes
    nc=corners.get(n,n);assert np.array_equal(ids[:nc],corner_ids[corner_offsets[i]:corner_offsets[i+1]])
    cells.extend([n,*ids]);vt.append(vtktypes[n])
    if n not in corners: continue
    # VTK and Abaqus use corner/edge-midpoint order for C3D10,15,20.
    cell={10:vtk.vtkQuadraticTetra,15:vtk.vtkQuadraticWedge,20:vtk.vtkQuadraticHexahedron}[n]()
    for j in range(n): cell.GetPointIds().SetId(j,j)
    p=pt[ids];h=np.max(np.linalg.norm(p[:corners[n],None]-p[None,:corners[n]],axis=2))
    for j in range(cell.GetNumberOfEdges()):
        edge=cell.GetEdge(j); a,b,c=[p[edge.GetPointId(l)] for l in range(3)]
        v=b-a;near=a+np.clip(np.dot(c-a,v)/np.dot(v,v),0,1)*v
        d=float(np.linalg.norm(c-near));dev.append(d);frac.append(d/h)
high=pv.UnstructuredGrid(np.asarray(cells),np.asarray(vt,dtype=np.uint8),pt)
assert high.n_cells==linear.n_cells
for n in ["U","S"]:high.point_data[n]=linear.point_data[n]
for m in (linear,high):m.cell_data["r13_owner"]=np.arange(m.n_cells)
same_owner_deltas={};coverage={"valid_linear":0,"valid_quadratic":0,"same_element":0}
measures={}
for product in sorted(cfg.cache_dir.rglob("slice_*.vtp")):
    s=pv.read(product)
    dst=s.cell_centers()
    sides=[]
    for model in [linear,high]:
        p=vtk.vtkProbeFilter();p.SetInputData(dst);p.SetSourceData(model);p.SetFindCellStrategy(vtk.vtkCellLocatorStrategy());p.Update()
        sides.append(pv.wrap(p.GetOutput()))
    valid=sides[0]["vtkValidPointMask"].astype(bool)&sides[1]["vtkValidPointMask"].astype(bool)
    coverage["valid_linear"]+=int(np.count_nonzero(sides[0]["vtkValidPointMask"]))
    coverage["valid_quadratic"]+=int(np.count_nonzero(sides[1]["vtkValidPointMask"]))
    same=sides[0].point_data["r13_owner"][valid]==sides[1].point_data["r13_owner"][valid]
    coverage["same_element"]+=int(same.sum())
    measures.setdefault("locations",[]).append([s.n_cells,int(valid.sum())])
    if not valid.any():continue
    def values(m):
        d=m.point_data["U"][valid];ss=m.point_data["S"][valid]
        from sim2web.fields import principal_values
        eig=principal_values(ss,cfg.resolve_stress_order(src)[0])
        return dict(TotalDisplacement=np.linalg.norm(d,axis=1),X_Disp=d[:,0],Y_Disp=d[:,1],Z_Disp=d[:,2],Stress_Min_Principal=eig[:,0],Stress_Mid_Principal=eig[:,1],Stress_Max_Principal=eig[:,2])
    a,b=map(values,sides)
    for k in a:
        delta=a[k]-b[k]
        measures.setdefault(k,[]).append(delta)
        if same.any():same_owner_deltas.setdefault(k,[]).append(delta[same])
ranges=json.loads((cfg.cache_dir/"index.json").read_text())["stages"][0]["fields"]
loc=np.sum(measures.pop("locations"),axis=0)
result={}
for k,arr in measures.items():
    v=np.concatenate(arr);span=ranges[k]["max"]-ranges[k]["min"];mx=float(abs(v).max());rms=float(np.sqrt(np.mean(v*v)))
    result[k]=dict(max=mx,rms=rms,full_color_span=span,max_fraction=mx/span,rms_fraction=rms/span)
for k,ds in same_owner_deltas.items():
    v=np.concatenate(ds);result[k]["same_element_max"]=float(abs(v).max());result[k]["same_element_rms"]=float(np.sqrt(np.mean(v*v)))
save(out/"abaqus.json",dict(coverage=coverage,locator="vtkCellLocatorStrategy",types=dict(Counter(types)),max_edge_deviation=max(dev),max_fraction_element_diameter=max(frac),locations=int(loc[0]),valid_both=int(loc[1]),fields=result))
