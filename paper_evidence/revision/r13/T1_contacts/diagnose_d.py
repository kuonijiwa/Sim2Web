"""Track the polygon missing in D from independently merged geometry into the two interior-face passes."""
from pathlib import Path
import sys,importlib.util
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from collections import Counter
from sim2web.fields import derive_fields,attach_source_ids,category_output_name
from sim2web.regions import identify_void
from sim2web.geometry import partition,exterior_surface,coincident_faces,enclosed_faces,polygons
spec=importlib.util.spec_from_file_location("contact_metrics",Path(__file__).with_name("measure.py"))
metrics=importlib.util.module_from_spec(spec);spec.loader.exec_module(metrics)
cfg,src=case("D");mesh=pv.read(src)
derive_fields(mesh,cfg,cfg.resolve_stress_order(src)[0]);attach_source_ids(mesh)
group=category_output_name(cfg.geometry.groups.field)
part=partition(mesh,identify_void(mesh,cfg).mask,group)
candidate=exterior_surface(part,cfg.geometry.exterior.split_by_group)
ref=part.solid.clean(tolerance=1e-7,average_point_data=False,produce_merge_map=False).extract_surface()
prod=pv.read(next(cfg.cache_dir.rglob("exterior_surface.vtp")))
def ids(surface):
    geom=surface.copy(deep=False);geom.points=surface.points.astype("float32")
    return {int(idx):bytes(row) for size,indices,rows in metrics.keys(geom,1e-8) for idx,row in zip(indices,rows)}
reference=ids(ref);published=ids(prod);raw=ids(candidate)
miss=Counter(reference.values())-Counter(published.values())
same=coincident_faces(candidate);targets=np.array([raw[i] in miss for i in range(candidate.n_cells)])
geom=enclosed_faces(candidate,part.solid,candidates=targets)
offsets,conn=polygons(candidate);areas=candidate.compute_cell_sizes(length=False,volume=False)["Area"]
found=[]
for i in np.flatnonzero(targets):
    p=candidate.points[conn[offsets[i]:offsets[i+1]]]
    found.append(dict(source_cell=int(candidate.cell_data["Source_Cell_ID"][i]),vertices=len(p),area=float(areas[i]),centroid=p.mean(axis=0).tolist(),offset=.02*float(np.sqrt(areas[i])),removed_by_coincident=bool(same[i]),two_sides_inside=bool(geom[i])))
save(Path(__file__).with_name("D_missing_face.json"),dict(reference_owners=[int(ref.cell_data["Source_Cell_ID"][i]) for i,v in reference.items() if v in miss],candidate_matches=found))
