"""Compare both ODB representations against high-order interpolation at identical physical positions."""
from bench import *
import numpy as np, pyvista as pv, vtk
from collections import Counter
base=Path("F:/sim2web_r13_measurements")
cache=base/"G/site/model_cache"
raw=np.load(base/"crankshaft_odb.npz")
pt=raw["points"]
modes=["corner","subdivide"]
meshes=[pv.read(TEMP/("crankshaft_"+m)/"crankshaft.vtu") for m in modes]
a,b=meshes
assert np.array_equal(a.points,b.points[:len(pt)]) and np.allclose(pt,a.points,atol=1e-7,rtol=1e-8)
for name in ("U","S"):assert np.array_equal(a.point_data[name],b.point_data[name][:len(pt)])
idx,offs=raw["connectivity"],raw["offsets"]
lengths=np.diff(offs)
vt={4:10,6:13,8:12,10:24,15:26,20:25}
packed=np.insert(idx,offs[:-1],lengths)
high=pv.UnstructuredGrid(packed,np.array([vt[n] for n in lengths],np.uint8),pt)
assert high.n_cells==a.n_cells
for n in ["U","S"]:high.point_data[n]=a.point_data[n]
res={'elements':dict(Counter(x.decode() for x in raw["types"])),'geometry':{},'original_nodes':len(pt),'extra_nodes':b.n_points-len(pt)}
for n,nc in [(10,4),(15,6),(20,8)]:
    ii=np.flatnonzero(lengths==n)
    if not ii.size:continue
    ids=idx[offs[ii,None]+np.arange(n)]
    assert np.array_equal(ids[:,:nc],a.cell_connectivity[a.offset[ii,None]+np.arange(nc)])
    cell=vtk.vtkGenericCell()
    cell.SetCellType(vt[n])
    for j in range(n):cell.GetPointIds().SetId(j,j)
    p=pt[ids].astype(float)
    diameter=np.maximum.reduce([np.linalg.norm(p[:,i]-p[:,j],axis=1) for i in range(nc) for j in range(i)])
    maxima=np.zeros((2,len(p)))
    def distance(x,l,r):
        v=r-l
        t=np.clip(((x-l)*v).sum(1)/(v*v).sum(1),0,1)
        return np.linalg.norm(x-l-v*t[:,None],axis=1)
    for j in range(cell.GetNumberOfEdges()):
        edge=cell.GetEdge(j)
        l,r,c=[p[:,edge.GetPointId(k)] for k in range(3)]
        maxima[0]=np.maximum(maxima[0],distance(c,l,r))
        for start,end,opp in [(l,c,r),(r,c,l)]:
            quarter=.375*start+.75*end-.125*opp
            maxima[1]=np.maximum(maxima[1],distance(quarter,start,end))
    res["geometry"][n]={m:dict(d=float(x.max()),fraction=float((x/diameter).max())) for m,x in zip(modes,maxima)}
ranges=json.loads((cache/"index.json").read_text())["stages"][0]["fields"]
def values(model,dst):
    probe=vtk.vtkProbeFilter()
    probe.SetInputData(dst)
    probe.SetSourceData(model)
    probe.SetFindCellStrategy(vtk.vtkCellLocatorStrategy())
    probe.Update()
    out=pv.wrap(probe.GetOutput())
    valid=out["vtkValidPointMask"].astype(bool)
    u=out.point_data['U']
    s=out.point_data['S']
    eig=np.linalg.eigvalsh(s[:,[0,3,4,3,1,5,4,5,2]].reshape(-1,3,3))
    return valid,dict(TotalDisplacement=np.linalg.norm(u,axis=1),X_Disp=u[:,0],Y_Disp=u[:,1],Z_Disp=u[:,2],Stress_Min_Principal=eig[:,0],Stress_Mid_Principal=eig[:,1],Stress_Max_Principal=eig[:,2])
for group,glob in [('surface','exterior_surface.vtp'),('sections','slice_*.vtp')]:
    dst=pv.PolyData(np.concatenate([pv.read(f).cell_centers().points for f in sorted(cache.rglob(glob))]))
    results=[values(x,dst) for x in [a,b,high]]
    common=np.logical_and.reduce([v for v,_ in results])
    rec={'locations':len(common),'valid_per_grid':[int(v.sum()) for v,_ in results],'valid_all':int(common.sum())}
    ref=results[-1][1]
    for m,(_,fields) in zip(modes,results):
        rec[m]={}
        for k,v in fields.items():
            diff=(v-ref[k])[common]
            span=ranges[k]['max']-ranges[k]['min']
            mx=float(np.max(np.abs(diff)))
            rec[m][k]=dict(max=mx,span=span,max_pct=100*mx/span,rms=float(np.sqrt(np.mean(diff**2))))
    res[group]=rec
save(OUT/'G.json',res)
