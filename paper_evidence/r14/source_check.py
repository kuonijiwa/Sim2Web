"""Verify input SHA, size, cell count and data association against the r13 products."""
import hashlib
import json
from pathlib import Path
import pyvista as pv
from common import HERE, case, table


def inspect():
    old=json.loads((HERE/"r13_baseline/source_inventory.json").read_text(encoding="utf8"))
    rows=[]
    for key,previous in old.items():
        cfg,path=case(key)
        with path.open("rb") as stream:
            digest=hashlib.file_digest(stream,"sha256").hexdigest()
        mesh=pv.read(path)
        name=cfg.fields.stress.name
        association="cell" if name in mesh.cell_data else "point" if name in mesh.point_data else "absent"
        original=previous["source"]
        matches=(digest==original["sha256"] and path.stat().st_size==original["bytes"] and
                 mesh.n_cells==original["cells"] and association==previous["stress"]["association"])
        rows.append(dict(case=key,file=path.name,bytes=path.stat().st_size,cells=mesh.n_cells,points=mesh.n_points,
                         sha256=digest,stress_association=association,declared_unit=cfg.fields.stress.unit,match_r13=matches))
        del mesh
    table(HERE/"source_check.csv",rows)
    if not all(row["match_r13"] for row in rows):
        raise SystemExit("One or more source inputs differ")
if __name__=="__main__":
    inspect()
