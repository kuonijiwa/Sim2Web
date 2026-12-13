"""Compare polygon multisets including multiplicity. No triangulation or nearest-centroid matching."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from sim2web.geometry import polygons
from sim2web.config import config_from_dict
from sim2web.pipeline import build
from sim2web.regions import identify_void

out=Path(__file__).parent
def block(xs,ys=(0.,1.),zs=(0.,1.)):
    box=pv.RectilinearGrid(*[np.asarray(a,dtype="d") for a in (xs,ys,zs)]).cast_to_unstructured_grid()
    if np.all(box.celltypes==11):
        h=box.cells.reshape(-1,9)[:,1:][:,[0,1,3,2,4,5,7,6]]
        return pv.UnstructuredGrid(np.column_stack([np.full(len(h),8),h]).ravel(),np.full(len(h),12,np.uint8),box.points)
    return box
def keys(surface, quantum):
    offsets,conn=polygons(surface)
    points=np.rint(surface.points.astype("d")/quantum).astype("int64")
    sizes=np.diff(offsets)
    result=[]
    for size in np.unique(sizes):
        which=np.flatnonzero(sizes==size)
        vertices=points[conn[offsets[which,None]+np.arange(size)]]
        sort=np.lexsort((vertices[:,:,2],vertices[:,:,1],vertices[:,:,0]),axis=1)
        ordered=np.take_along_axis(vertices,sort[:,:,None],axis=1)
        result.append((size,which,ordered.reshape(len(which),-1)))
    return result
def compare(ref,test,q):
    import collections
    def records(s):
        counts=collections.Counter()
        areas={}
        area=s.compute_cell_sizes(length=False,volume=False)["Area"]
        for size,indices,rows in keys(s,q):
            for idx,key in zip(indices,map(bytes,rows)):
                counts[key]+=1
                areas[key]=float(area[idx])
        return counts,areas
    a,ar=records(ref); b,br=records(test)
    missing=a-b; extra=b-a
    return dict(missing=sum(missing.values()),extra=sum(extra.values()),missing_area=sum(v*ar[k] for k,v in missing.items()),extra_area=sum(v*br[k] for k,v in extra.items()))
def inspect_edges(mesh,q):
    offsets,conn=polygons(mesh)
    _,ids=np.unique(np.rint(mesh.points.astype("d")/q).astype("int64"),axis=0,return_inverse=True)
    ids=ids.ravel()[conn]
    follow=np.roll(ids,-1)
    follow[offsets[1:]-1]=ids[offsets[:-1]]
    e=np.sort(np.column_stack((ids,follow)),axis=1)
    _,counts=np.unique(e,axis=0,return_counts=True)
    return dict(open_edges=int((counts==1).sum()),nonmanifold_edges=int((counts>2).sum()))
def synthetic():
    rows=[]
    def run(label,blocks,interface,expected_area=None):
        mesh=pv.merge(blocks,merge_points=False) if len(blocks)>1 else blocks[0]
        surf=mesh.extract_surface()
        # Independent reference: exclude input faces located wholly on designed interior interfaces.
        offsets,conn=polygons(surf)
        hidden=np.zeros(surf.n_cells,bool)
        for axis,value in interface:
            same=np.isclose(surf.points[conn,axis],value,rtol=0,atol=1e-12)
            hidden |= np.logical_and.reduceat(same,offsets[:-1])
        ref=surf.extract_cells(~hidden).extract_surface()
        target=TEMP/"contacts"/label
        target.mkdir(parents=True,exist_ok=True)
        mesh.save(target/"blocks.vtu")
        cfg=config_from_dict({"schema":"sim2web-config/1","title":label,"input":{"stages":[{"file":"blocks.vtu","name":"test"}]},"geometry":{"primary":"exterior","exterior":{"enabled":True,"split_by_group":False,"internal_faces":"drop","internal_faces_method":"geometric"}},"sections":{"enabled":False}},base_dir=target)
        built=build(cfg,copy_viewer=False)
        got=pv.read(cfg.cache_dir/"test/exterior_surface.vtp")
        n=built.stages[0].report["excavation_boundary"]["internal_contact_faces"]
        ref.points=ref.points.astype("float32")
        r=dict(test=label,input_faces=surf.n_cells,removed=n,reference_faces=ref.n_cells,published_faces=got.n_cells,ref_area=float(ref.area),published_area=float(got.area),analytic_area=expected_area,area_relative=(got.area-ref.area)/ref.area,**compare(ref,got,1e-10),**inspect_edges(got,1e-10))
        r["reference_open_edges"]=inspect_edges(ref,1e-10)["open_edges"]
        rows.append(r)
    for g in [0,1e-5,1e-4,1e-3,.01,.01999,.02,.02001,.1]:
        run("gap_"+str(g),[block([0,1]),block([1+g,2+g])],[(0,1)] if g==0 else [],10 if g==0 else 12)
    for t in [.01,.05,.1,.5,1]:
        run("thin_"+str(t),[block([0,1]),block([1,1+t]),block([1+t,2+t])],[(0,1),(0,1+t)],10+4*t)
    for n in (2,3):
        y=np.linspace(0,1,n+1)
        run("nonconforming_"+str(n),[block([0,1]),block([1,2],y,y)],[(0,1)],10)
        coarse=np.array([0,1,2.])
        fine=np.r_[0.,np.arange(.5/n,2.,1/n),2.]
        run("shifted_"+str(n),[block([0,1],coarse,coarse),block([1,2],fine,fine)],[(0,1)],24)
    for spacing in (1,2,5):
        run("parallel_"+str(spacing),[block(np.arange(i*spacing,(i+1)*spacing+1)) for i in range(4)],[(0,i*spacing) for i in (1,2,3)],2+16*spacing)
    run("crossing",[block([x,x+1],[y,y+1]) for x in (0,1) for y in (0,1)],[(0,1),(1,1)],16)
    boxes=[block(np.linspace(x,x+1,5),np.linspace(0,1,5),np.linspace(0,1,4)) for x in (0,1)]
    for m in boxes:
        x,y,z=m.points.T
        m.points[:,2]=z*(1+.2*np.sin(2*x)*np.cos(3*y))
    run("sine",boxes,[(0,1)])
    # A stair step shares only the lowest interface face.
    mesh=block([0,1,2],[0,1],[0,1,2])
    m=mesh.extract_cells(~((mesh.cell_centers().points[:,0]>1)&(mesh.cell_centers().points[:,2]>1)))
    run("step",[m],[],14)
    steps=[]
    for y in (0.,.5):
        stair=block([0,1,2],[y,y+.5],[0,1,2])
        centers=stair.cell_centers().points
        steps.append(stair.extract_cells(~((centers[:,0]>1)&(centers[:,2]>1))))
    run("step_with_contact",steps,[(1,.5)],14)
    table(out/"synthetic.csv",rows)
def real(k):
    cfg,src=case(k)
    m=pv.read(src)
    mask=identify_void(m,cfg).mask
    solid=m.extract_cells(~mask)
    # Absolute merge tolerance. Match polygon keys on a separate finer numerical grid
    # after bringing reference coordinates to the same Float32 precision as the product.
    tol=1e-7
    ref=solid.clean(tolerance=tol,produce_merge_map=False,average_point_data=False).extract_surface()
    ref.points=ref.points.astype("float32")
    prod=pv.read(next(cfg.cache_dir.rglob("exterior_surface.vtp")))
    q=1e-8
    save(out/(k+".json"),dict(merge_tolerance=tol,key_quantum=q,reference_faces=ref.n_cells,published_faces=prod.n_cells,reference_area=ref.area,published_area=prod.area,relative_area=(prod.area-ref.area)/ref.area,**compare(ref,prod,q),reference_edges=inspect_edges(ref,q),product_edges=inspect_edges(prod,q)))
if __name__=="__main__":
    synthetic()
    for k in sys.argv[1] if len(sys.argv)>1 else "CFD": real(k)
