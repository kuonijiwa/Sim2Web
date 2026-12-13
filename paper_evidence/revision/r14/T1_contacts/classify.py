"""Independent projected-area coverage of welded-reference-only triangles.

Find opposite boundary polygons by AABB overlap. Clip candidate triangles to
the open gap slab and take the union of projected intersections in a local
orthonormal face basis. No publication classifier or normal ray is called.
"""
import sys
from pathlib import Path
import hashlib
import json
from collections import Counter
import csv
import numpy as np
import pyvista as pv
import vtk
from shapely.geometry import Polygon
from shapely import union_all, set_precision
from measure import case, keys, identify_void, save, out
from sim2web.geometry import polygons


def face_keys(poly):
    coords = np.empty(poly.n_cells, dtype=object)
    for _, indices, rows in keys(poly, 1e-8):
        coords[indices] = [bytes(r) for r in rows]
    return coords


def clip(vertices, bound, above):
    result = []
    if not len(vertices):
        return []
    a = vertices[-1]
    for b in vertices:
        da, db = a[2] - bound, b[2] - bound
        if (da > 0) != (db > 0):
            result.append(a + da/(da-db)*(b-a))
        if (db >= 0 if above else db <= 0):
            result.append(b)
        a = b
    return result


def run(k):
    cfg, source = case(k)
    if "--release" in sys.argv:
        cfg.output.dir = str(Path(cfg.output_dir).parent/"geometry_release")
    product_file=next(cfg.cache_dir.rglob("exterior_surface.vtp"))
    with source.open("rb") as stream:
        source_hash=hashlib.file_digest(stream,"sha256").hexdigest()
    fingerprints={"product":hashlib.sha256(product_file.read_bytes()).hexdigest(),
                  "source":source_hash,
                  "script":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    receipt=out/(k+"_classification_inputs.json")
    if receipt.exists() and json.loads(receipt.read_text(encoding="utf8"))==fingerprints and (out/(k+"_classification.csv")).exists():
        print(k, "completed classification matches both source and product",flush=True)
        return
    mesh = pv.read(source)
    mesh.cell_data["owner"] = np.arange(mesh.n_cells)
    solid = mesh.extract_cells(~identify_void(mesh,cfg).mask)
    ref = solid.clean(tolerance=1e-7,produce_merge_map=False,average_point_data=False).extract_surface()
    product = pv.read(product_file)
    copy = ref.copy()
    copy.points = copy.points.astype("float32")
    multiset = Counter(face_keys(product))
    missing = []
    for i, key in enumerate(face_keys(copy)):
        if multiset[key]:
            multiset[key] -= 1
        else:
            missing.append(i)
    tri = solid.extract_surface().triangulate()
    coords = np.asarray(tri.points,dtype=float)
    ids = tri.faces.reshape(-1,4)[:,1:]
    tri_lo = coords[ids].min(axis=1)
    tri_hi = coords[ids].max(axis=1)
    owners = np.asarray(tri.cell_data["owner"])
    vectors = np.cross(coords[ids[:,1]]-coords[ids[:,0]],coords[ids[:,2]]-coords[ids[:,0]])
    locator=vtk.vtkStaticCellLocator()
    locator.SetDataSet(tri)
    locator.BuildLocator()
    neighbors=vtk.vtkIdList()
    gap=cfg.geometry.contact_gap_tolerance or mesh.length*1e-6
    offsets,conn=polygons(ref)
    all_points=np.asarray(ref.points,dtype=float)
    ref_owners=np.asarray(ref.cell_data["owner"])
    areas=ref.compute_cell_sizes()["Area"]
    records=[]
    for step, i in enumerate(missing):
        if step % 1000 == 0:
            print(k, step, "of", len(missing), flush=True)
        pts=all_points[conn[offsets[i]:offsets[i+1]]]
        normal=np.sum(np.cross(pts-pts[0],np.roll(pts,-1,axis=0)-pts[0]),axis=0)
        norm=np.linalg.norm(normal)
        if not norm:
            records.append([i,int(ref_owners[i]),"c",float(areas[i]),0.,0.])
            continue
        normal/=norm
        x=pts[1]-pts[0]; x/=np.linalg.norm(x)
        basis=np.column_stack((x,np.cross(normal,x),normal))
        polygon=Polygon(((pts-pts[0])@basis)[:,:2])
        lo=pts.min(axis=0)-gap; hi=pts.max(axis=0)+gap
        neighbors.Reset()
        locator.FindCellsWithinBounds(np.column_stack((lo,hi)).ravel(),neighbors)
        patches=[]
        hits = np.fromiter((neighbors.GetId(j) for j in range(neighbors.GetNumberOfIds())), dtype=int)
        mask = ((tri_lo[hits] <= hi).all(axis=1) & (tri_hi[hits] >= lo).all(axis=1)
                & (owners[hits] != ref_owners[i]) & ((vectors[hits] @ normal) < 0))
        for tid in hits[mask]:
            local=(coords[ids[tid]]-pts[0])@basis
            # A small negative depth may occur at overlapping interfaces.
            clipped=clip(clip(local, -gap, True), np.nextafter(gap,0.),False)
            if len(clipped)>=3:
                poly=Polygon(np.asarray(clipped)[:,:2])
                if poly.is_valid and poly.area:
                    patches.append(poly)
        quantum=max(1e-12, np.sqrt(polygon.area)*1e-10)
        shape=set_precision(polygon,quantum)
        cover=shape.intersection(union_all(patches,grid_size=quantum)).area/shape.area if patches and shape.area else 0.
        label="a" if cover>=1-1e-7 else "b"
        records.append([i,int(ref_owners[i]),label,float(areas[i]),cover,max(0.,1.-cover)*float(areas[i])])
    with (out/(k+"_classification.csv")).open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f);w.writerow(["reference_face","source_cell","class","face_area","opposing_coverage","exposed_area"]);w.writerows(records)
    save(out/(k+"_classification.json"),{g:{"faces":sum(v[2]==g for v in records),"area":sum(v[3] for v in records if v[2]==g),"uncovered_area":sum(v[5] for v in records if v[2]==g)} for g in "abc"})
    exposed=[v[0] for v in records if v[2]=="b"]
    if exposed:
        bad=ref.extract_cells(exposed)
        plot=pv.Plotter(off_screen=True,window_size=(1200,800))
        plot.set_background("white")
        plot.add_mesh(product,opacity=.16,color="gray")
        plot.add_mesh(bad,color="red",show_edges=True)
        plot.camera_position="iso"
        plot.show(screenshot=str(out/(k+"_exposed.png")))
    save(receipt,fingerprints)

if __name__=="__main__":
    for k in [v for v in sys.argv[1:] if not v.startswith("--")] or ["C","F"]:
        run(k)
