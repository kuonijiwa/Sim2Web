"""Resolve uncovered welded-reference keys by original-cell and exact Float32 vertices."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter
import numpy as np
import pyvista as pv
from measure import out, case, save


def vertex_key(points):
    coords=np.asarray(points,dtype=np.float32).view(np.uint32)
    return sorted(tuple(int(x) for x in row) for row in coords)


def reconcile(k):
    details=out/f"{k}_exposed_details.json"
    if not details.exists():
        return
    cfg,_=case(k)
    product=pv.read(next((cfg.output_dir.parent/"geometry_release").rglob("exterior_surface.vtp")))
    owners=np.asarray(product.cell_data["Source_Cell_ID"])
    result=[]
    for x in json.loads(details.read_text(encoding="utf8")):
        ids=np.flatnonzero(owners==x["source_cell"])
        matches=[int(i) for i in ids if vertex_key(product.get_cell(int(i)).points)==vertex_key(x["source_vertices"])]
        result.append(dict(reference_face=x["reference_face"],source_cell=x["source_cell"],matching_published_faces=matches,
                           source_is_present=bool(matches),weld_shift=x["max_weld_displacement"],
                           reference_exposed_area=x["uncovered_area"],centroid=x["centroid"]))
    save(out/f"{k}_native_face_check.json",result)
    recovered={r["reference_face"] for r in result if r["source_is_present"]}
    if not recovered:
        return
    path=out/f"{k}_classification.csv"
    original=out/f"{k}_projection_only.csv"
    if not original.exists():
        original.write_bytes(path.read_bytes())
    with original.open(encoding="utf8",newline="") as stream:
        reader=csv.DictReader(stream);rows=list(reader);columns=reader.fieldnames
    for record in rows:
        if int(record["reference_face"]) in recovered:
            assert record["class"]=="b"
            record["class"]="c"
    with path.open("w",encoding="utf8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(rows)
    save(out/f"{k}_classification.json",{g:dict(faces=sum(r["class"]==g for r in rows),
         area=sum(float(r["face_area"]) for r in rows if r["class"]==g),
         uncovered_area=sum(float(r["exposed_area"]) for r in rows if r["class"]==g)) for g in "abc"})
if __name__=="__main__":
    for k in sys.argv[1:]:reconcile(k)
