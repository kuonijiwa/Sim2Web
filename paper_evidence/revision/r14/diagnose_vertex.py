"""Identify the shape function and candidate cut edge at the worst section vertex."""
import sys,json
from pathlib import Path
import numpy as np
import pyvista as pv
from common import case, HERE
from sim2web.validate import reference_fields, _vertex_cells, _interpolate_in_cell, probe

k,batch=sys.argv[1:]
cfg,src=case(k)
data=json.loads((HERE/batch/k/"1/validate/validation_summary.json").read_text())
stage=next(iter(data["stages"].values()))
fields=stage["relative_error_budget"]["fields"]["section_interpolation"]
m=pv.read(src)
ref,_=reference_fields(m,cfg,cfg.resolve_stress_order(src)[0])
for n in fields:
    item=fields[n]; v=item["vertex"]
    cut=pv.read(cfg.output_dir/item["file"]); x=np.asarray(cut.points[v],dtype="d")
    owner,st=_vertex_cells(cut)
    ids=np.asarray(cut.cell_data["Source_Cell_ID"])[owner[st[v]:st[v+1]]]
    print(n, item, "coord", x,cut.points.dtype,"value",cut.point_data[n][v],"source IDs",ids)
    for cid in np.unique(ids)[:3]:
        cell=m.get_cell(cid)
        xyz=np.asarray(cell.points,dtype="d")
        cids=np.array(cell.point_ids)
        u=np.asarray(m.point_data[cfg.fields.displacement.name][cids])
        print(" source",cid,"cell type",cell.type, "volume",cell.cast_to_unstructured_grid().volume)
        print(" interpolation",_interpolate_in_cell(m,cid,x,ref))
        axis="xyz".index(Path(item["file"]).stem.split("_")[1])
        for ed in cell.edges:
            a,b=ed.points
            if a[axis]==b[axis]:continue
            t=(x[axis]-a[axis])/(b[axis]-a[axis])
            xp=a+t*(b-a)
            if -1e-6<t<1+1e-6 and np.linalg.norm(xp-x)<1e-4:
                d=[np.argmin(np.linalg.norm(xyz-p,axis=1)) for p in (a,b)]
                print(" matching edge",d,"distance",np.linalg.norm(xp-x),"u",u[d[0]]+t*(u[d[1]]-u[d[0]]))
