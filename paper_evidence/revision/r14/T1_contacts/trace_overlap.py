"""Compare opposing projected coverage with and without faces of the source cell."""
import sys
import numpy as np
import pyvista as pv
from shapely.geometry import Polygon
from shapely import union_all
from classify import clip
from measure import case, identify_void, out, save
import json


def trace(k):
    cfg,path=case(k)
    m=pv.read(path);m.cell_data["owner"]=np.arange(m.n_cells)
    shell=m.extract_cells(~identify_void(m,cfg).mask).extract_surface().triangulate()
    tri=np.asarray(shell.points)[shell.faces.reshape(-1,4)[:,1:]]
    owners=np.asarray(shell.cell_data["owner"])
    lo=tri.min(axis=1);hi=tri.max(axis=1)
    rows=[]
    for item in json.loads((out/f"{k}_exposed_details.json").read_text(encoding="utf8")):
        p=np.array(item["reference_vertices"]);gap=item["gap"]
        u=p[1]-p[0];u/=np.linalg.norm(u);n=np.cross(u,p[2]-p[0]);n/=np.linalg.norm(n);basis=np.column_stack((u,np.cross(n,u),n))
        target=Polygon(((p-p[0])@basis)[:,:2]);patch=[];foreign=[];parts=[];invalid=[]
        which=np.flatnonzero((lo<=p.max(axis=0)+gap).all(axis=1)&(hi>=p.min(axis=0)-gap).all(axis=1))
        for i in which:
            pts=tri[i];normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
            if normal@n>=0:continue
            q=(pts-p[0])@basis
            q=clip(clip(q,-gap,True),np.nextafter(gap,0),False)
            if len(q)<3:continue
            shape=Polygon(np.asarray(q)[:,:2])
            if not shape.is_valid:
                invalid.append(dict(cell=int(owners[i]),triangle=int(i),area=float(shape.area)));continue
            inside=target.intersection(shape)
            if inside.area:
                parts.append(dict(cell=int(owners[i]),triangle=int(i),area=inside.area))
                patch.append(inside)
                if owners[i]!=item["source_cell"]:foreign.append(inside)
        rows.append(dict(face=item["reference_face"],source_cell=item["source_cell"],face_area=target.area,
                         missing_excluding_self=target.difference(union_all(foreign)).area,
                         missing_including_self=target.difference(union_all(patch)).area,patches=parts,invalid=invalid))
    save(out/f"{k}_coverage_trace.json",rows)
if __name__=="__main__":
    for k in sys.argv[1:]:trace(k)
