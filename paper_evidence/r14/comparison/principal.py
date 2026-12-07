"""Compare the new publication to archived native ParaView arrays keyed by source cell."""
import sys
from pathlib import Path
import numpy as np
import pyvista as pv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import case, save, HERE
import json
out=Path(__file__).parent
for k in "ABCDF":
    cfg,_=case(k)
    prior=Path("F:/sim2web_r13_measurements/t6")/k
    native=np.load(prior/"published_check/native.npy",mmap_mode="r")
    job=json.loads((prior/"job.json").read_text())
    peak=np.zeros(3); occurrences=0
    for p in cfg.cache_dir.rglob("*.vtp"):
        mesh=pv.read(p); ids=np.asarray(mesh.cell_data["Source_Cell_ID"])
        values=np.column_stack([mesh.cell_data[f"Stress_{key}_Principal"] for key in ("Min","Mid","Max")])
        peak=np.maximum(peak,np.abs(native[ids]-values).max(axis=0));occurrences+=len(ids)
    save(out/(k+"_principal.json"),dict(max_MPa=(peak*job["to_MPa"]).tolist(),cell_occurrences=occurrences,
        reference=f"ParaView 5.13.3 archived reordered source-cell arrays, case {k}"))
