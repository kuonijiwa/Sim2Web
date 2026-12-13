"""Validate the streamed file layout on a tiny grid before allocating multi-million-cell models."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from generate import generate
import numpy as np
import pyvista as pv
from sim2web.config import load_config
from sim2web.pipeline import build
from sim2web.validate import validate_package
generate("smoke",(8,8,8))
path=TEMP/"scale/smoke"
m=pv.read(path/"grid.vtu")
assert m.n_points==729 and m.n_cells==512 and set(m.celltypes)=={12}
assert np.array_equal(m.point_data["u"][:,0],(1e-4*m.points[:,0]).astype("f4"))
cfg=load_config(path/"case.yaml")
r=build(cfg,copy_viewer=False);v=validate_package(cfg)
save(Path(__file__).with_name("smoke_validation.json"),dict(points=m.n_points,cells=m.n_cells,void_cells=int(m.cell_data["void"].sum()),section_count=r.stages[0].report["section_count"],failures=v["failures"]))
if v["failures"]:sys.exit(1)
