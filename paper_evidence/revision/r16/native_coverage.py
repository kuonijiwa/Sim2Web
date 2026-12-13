"""Audit the exposed part of changed native faces with the independent r14 projection."""
import csv
import numpy as np
import vtk
from shapely import set_precision, union_all
from shapely.geometry import Polygon
from classify import clip
from run import OUT, save

def audit(k, native, owner_ids, gap, queries):
    triangles=native.triangulate()
    coords=np.asarray(triangles.points,dtype=float)
    ids=triangles.faces.reshape(-1,4)[:,1:]
    lo=coords[ids].min(axis=1)
    hi=coords[ids].max(axis=1)
    vectors=np.cross(coords[ids[:,1]]-coords[ids[:,0]],coords[ids[:,2]]-coords[ids[:,0]])
    owners=np.asarray(triangles.cell_data["owner"])
    locator=vtk.vtkStaticCellLocator()
    locator.SetDataSet(triangles)
    locator.BuildLocator()
    nearby=vtk.vtkIdList()
    rows=[]
    for label,face_id,j in queries:
        assert j is not None
        points=np.asarray(native.get_cell(j).points,dtype=float)
        p=points-points[0]
        normal=np.cross(p,np.roll(p,-1,axis=0)).sum(axis=0)
        length=np.linalg.norm(normal)
        if length==0:
            rows.append(dict(set=label,face=face_id,native_face=j,owner=int(owner_ids[j]),area=0.,covered_fraction=0.,exposed_area=0.,classification="degenerate"))
            continue
        normal/=length
        x=p[1]/np.linalg.norm(p[1])
        basis=np.column_stack([x,np.cross(normal,x),normal])
        poly=Polygon((p@basis)[:,:2])
        low=points.min(axis=0)-gap
        high=points.max(axis=0)+gap
        nearby.Reset()
        locator.FindCellsWithinBounds(np.column_stack([low,high]).ravel(),nearby)
        candidates=np.fromiter((nearby.GetId(i) for i in range(nearby.GetNumberOfIds())),int)
        mask=((lo[candidates]<=high).all(axis=1)&(hi[candidates]>=low).all(axis=1)
              &(owners[candidates]!=owner_ids[j])&((vectors[candidates]@normal)<0))
        patches=[]
        for i in candidates[mask]:
            local=(coords[ids[i]]-points[0])@basis
            vertices=clip(clip(local,-gap,True),np.nextafter(gap,0.),False)
            if len(vertices)>=3:
                patch=Polygon(np.asarray(vertices)[:,:2])
                if patch.is_valid and patch.area:
                    patches.append(patch)
        quantum=max(1e-12,np.sqrt(poly.area)*1e-10)
        shape=set_precision(poly,quantum)
        covered=shape.intersection(union_all(patches,grid_size=quantum)).area/shape.area if patches and shape.area else 0.
        state="contact" if covered>=1-1e-7 else "exposed"
        rows.append(dict(set=label,face=face_id,native_face=j,owner=int(owner_ids[j]),area=poly.area,
                         covered_fraction=covered,exposed_area=max(0.,1-covered)*poly.area,classification=state))
    path=OUT/"geometry"/(k+"_native_independent.csv")
    with path.open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    summary={}
    for label in sorted({r["set"] for r in rows}):
        summary[label]={}
        for state in ("contact","exposed","degenerate"):
            group=[r for r in rows if r["set"]==label and r["classification"]==state]
            summary[label][state]=dict(count=len(group),area=sum(r["area"] for r in group),exposed=sum(r["exposed_area"] for r in group))
    save(OUT/"geometry"/(k+"_native_independent.json"),summary)
