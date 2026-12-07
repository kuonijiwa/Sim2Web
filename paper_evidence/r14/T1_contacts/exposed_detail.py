"""Trace reference faces with an uncovered patch back to the original source shell."""
import csv
import sys
from pathlib import Path
import numpy as np
import pyvista as pv
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from measure import case, out, identify_void, save
from sim2web.geometry import coincident_faces, enclosed_faces


def detail(k):
    with (out/f"{k}_classification.csv").open(encoding="utf8") as f:
        marked=[r for r in csv.DictReader(f) if r["class"]=="b"]
    if not marked:
        return
    cfg,path=case(k)
    mesh=pv.read(path)
    mesh.cell_data["owner"]=np.arange(mesh.n_cells)
    solid=mesh.extract_cells(~identify_void(mesh,cfg).mask)
    ref=solid.clean(tolerance=1e-7,produce_merge_map=False,average_point_data=False).extract_surface()
    shell=solid.extract_surface()
    owners=np.asarray(shell.cell_data["owner"])
    gap=cfg.geometry.contact_gap_tolerance or mesh.length*1e-6
    exact=coincident_faces(shell)
    results=[]
    for r in marked:
        face=int(r["reference_face"]);owner=int(r["source_cell"])
        points=np.asarray(ref.get_cell(face).points,dtype=float)
        options=[]
        for j in np.flatnonzero(owners==owner):
            raw=np.asarray(shell.get_cell(j).points,dtype=float)
            if len(raw)!=len(points):
                continue
            dist=cdist(points,raw);a,b=linear_sum_assignment(dist)
            options.append((dist[a,b].max(),int(j),raw[b]))
        if not options:
            results.append(dict(reference_face=face,owner=owner,reason="No original shell face on this parent cell"))
            continue
        deviation,j,raw=min(options,key=lambda t:t[0])
        destination=Path(cfg.output_dir).parent/"geometry_release/model_cache"
        published=pv.read(next(destination.rglob("exterior_surface.vtp")))
        local=published.extract_cells(np.asarray(published.cell_data["Source_Cell_ID"])==owner)
        nearest=None
        for i in range(local.n_cells):
            p=np.asarray(local.get_cell(i).points)
            if len(p)==len(points):
                dist=cdist(points,p);a,b=linear_sum_assignment(dist);d=dist[a,b].max()
                nearest=d if nearest is None else min(nearest,d)
        mask=np.zeros(shell.n_cells,dtype=bool);mask[j]=True
        covered=bool(enclosed_faces(shell,solid,gap,mask)[j])
        results.append(dict(reference_face=face,source_cell=owner,source_shell_face=j,source_point_dtype=str(mesh.points.dtype),
            centroid=points.mean(axis=0).tolist(),reference_vertices=points.tolist(),source_vertices=raw.tolist(),
            max_weld_displacement=float(deviation),closest_retained_face_from_same_cell=nearest,
            exact_opposing_duplicate=bool(exact[j]),normal_coverage=covered,
            uncovered_area=float(r["exposed_area"]),gap=gap))
        bad=ref.extract_cells([face]);pl=pv.Plotter(off_screen=True,window_size=(1100,760))
        pl.set_background("white")
        lo=points.min(axis=0);hi=points.max(axis=0);pad=max(np.ptp(points,axis=0).max()*.45,gap)
        clip=published.clip_box(np.column_stack((lo-pad,hi+pad)).ravel(),invert=False)
        if clip.n_cells:pl.add_mesh(clip,color="gray",opacity=.23,show_edges=True)
        pl.add_mesh(bad,color="tomato",show_edges=True,line_width=3)
        pl.camera_position="iso";pl.reset_camera();pl.show(screenshot=str(out/f"{k}_exposed_{face}.png"))
    save(out/f"{k}_exposed_details.json",results)
if __name__=="__main__":
    for key in sys.argv[1:]:detail(key)
