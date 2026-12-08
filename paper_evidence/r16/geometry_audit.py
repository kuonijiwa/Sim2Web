"""Track welded polygons back to original owners and report published-only keys."""
import csv
from collections import defaultdict,deque
import numpy as np
import pyvista as pv
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from run import OUT, save
from sim2web.regions import identify_void

def balances(ref,prod,keys):
    available=defaultdict(deque)
    for i,key in enumerate(keys(ref)):
        available[key].append(i)
    extra=[]
    for i,key in enumerate(keys(prod)):
        if available[key]:
            available[key].popleft()
        else:
            extra.append(i)
    return extra

def owned_face(mesh, i):
    return np.asarray(mesh.get_cell(int(i)).points,dtype=np.float64)

def nearest(poly,ids,p):
    best=float("inf")
    hit=None
    for j in ids:
        q=owned_face(poly,j)
        if p.shape!=q.shape:
            continue
        d=cdist(p,q)
        a,b=linear_sum_assignment(d)
        dist=float(d[a,b].max())
        if dist<best:
            best,hit=dist,int(j)
    return hit,best

def reconcile(k, cfg, source, product, face_keys):
    out=OUT/"geometry"
    mesh=pv.read(source)
    mesh.cell_data["owner"]=np.arange(mesh.n_cells)
    solid=mesh.extract_cells(~identify_void(mesh,cfg).mask)
    native=solid.extract_surface()
    ref=solid.clean(tolerance=1e-7,produce_merge_map=False,average_point_data=False).extract_surface()
    native_owners=np.asarray(native.cell_data["owner"])
    prod_owners=np.asarray(product.cell_data["Source_Cell_ID"])
    ref_owners=np.asarray(ref.cell_data["owner"])
    class_path=out/(k+"_classification.csv")
    originals=list(csv.DictReader(class_path.open(encoding="utf8")))
    recovered=[]
    for row in originals:
        if row["class"]!="b":
            continue
        owner=int(row["source_cell"])
        coords=owned_face(ref,int(row["reference_face"]))
        j,d=nearest(native,np.flatnonzero(native_owners==owner),coords)
        if j is None:
            continue
        points=owned_face(native,j).astype("float32").astype("float64")
        m,delta=nearest(product,np.flatnonzero(prod_owners==owner),points)
        if delta==0:
            row["class"]="c"
            recovered.append(dict(reference=int(row["reference_face"]),owner=owner,native=j,product=m,max_weld_shift=d))
    save(out/(k+"_recovered.json"),recovered)
    with (out/(k+"_reconciled.csv")).open("w",newline="",encoding="utf8") as stream:
        w=csv.DictWriter(stream,fieldnames=originals[0].keys())
        w.writeheader()
        w.writerows(originals)
    groups={}
    for group in "abc":
        rows=[r for r in originals if r["class"]==group]
        groups[group]=dict(count=len(rows),area=sum(float(r["face_area"]) for r in rows),
                           exposed=sum(float(r["exposed_area"]) for r in rows))
    save(out/(k+"_categories.json"),groups)
    ref.points=ref.points.astype("float32")
    areas=product.compute_cell_sizes(length=False,volume=False)["Area"]
    extra=[]
    for i in balances(ref,product,face_keys):
        owner=int(prod_owners[i])
        coords=owned_face(product,i)
        r,d=nearest(ref,np.flatnonzero(ref_owners==owner),coords)
        n,native_d=nearest(native,np.flatnonzero(native_owners==owner),coords)
        extra.append(dict(product=i,owner=owner,area=float(areas[i]),nearest_welded_face=r,
                          distance_to_welded=None if r is None else d,nearest_native_face=n,
                          distance_to_native=None if n is None else native_d))
    save(out/(k+"_product_only.json"),extra)
    from native_coverage import audit
    from run import SCRATCH
    queries=[("published_only_vs_welded",r["product"],r["nearest_native_face"]) for r in extra]
    full=pv.read(next((SCRATCH/k/"full").rglob("exterior_surface.vtp")))
    for i in balances(product,full,face_keys):
        owner=int(full.cell_data["Source_Cell_ID"][i])
        j,_=nearest(native,np.flatnonzero(native_owners==owner),owned_face(full,i))
        queries.append(("removed_vs_full",i,j))
    audit(k,native,native_owners,cfg.geometry.contact_gap_tolerance or mesh.length*1e-6,queries)
