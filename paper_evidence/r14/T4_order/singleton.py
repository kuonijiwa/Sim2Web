"""Isolate single-tuple PyVista column views. Compare all six published stress scalars on two supported permutations."""
import sys,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
import yaml
out=Path(__file__).parent
names="XX YY ZZ XY XZ YZ".split()
rows=[]
for n in [1,2,3]:
    previous={}
    for order in [names,"XX YY ZZ XY YZ XZ".split()]:
        folder=TEMP/"singleton"/(str(n)+"_"+"".join(order));folder.mkdir(parents=True,exist_ok=True)
        grid=pv.ImageData(dimensions=(n+1,2,2)).cast_to_unstructured_grid()
        values=np.arange(1,n+1)[:,None]*np.array([[-19.,-12.,-2.,3.,7.,1.]])
        grid.cell_data["Stress"]=values[:,[names.index(k) for k in order]]
        a=grid.GetCellData().GetArray("Stress")
        for j,k in enumerate(order):a.SetComponentName(j,k)
        src=folder/"source.vtu";grid.save(src)
        cfg={"schema":"sim2web-config/1","title":"stress-order fixture","input":{"stages":[{"file":src.name,"name":"test"}]},"fields":{"stress":{"name":"Stress","order":"from_file","unit_check":False}},"geometry":{"primary":"exterior","exterior":{"enabled":True,"internal_faces":"keep","split_by_group":False}},"sections":{"enabled":False}}
        f=folder/"cfg.yaml";f.write_text(yaml.safe_dump(cfg),encoding="utf8")
        row=dict(source_cells=n,order=order)
        for label,args in [("build",["build",str(f),"--no-viewer"]),("validate",["validate",str(f)])]:
            cmd=[sys.executable,"-m","sim2web",*args];t=time.perf_counter()
            p=subprocess.run(cmd,capture_output=True,text=True)
            row[label]=dict(command=cmd,exit_code=p.returncode,seconds=time.perf_counter()-t,text=p.stdout+p.stderr)
        target=pv.read(next(folder.rglob("exterior_surface.vtp")))
        arrays={k:np.asarray(v) for k,v in target.cell_data.items() if k.startswith("Stress_")}
        row["product_shapes"]={k:list(v.shape) for k,v in arrays.items()}
        row["matches_original_order"]={k:np.array_equal(v,previous[k]) for k,v in arrays.items()} if previous else None
        previous=arrays
        probe=pv.read(src)
        s=probe.cell_data["Stress"]
        probe.cell_data["view_column"]=s[:,0]
        probe.cell_data["owned_column"]=np.array(s[:,0],copy=True,subok=False)
        row["vtk_components_view_vs_owned_copy"]=[probe.GetCellData().GetArray(k).GetNumberOfComponents() for k in ("view_column","owned_column")]
        rows.append(row);save(out/"singleton.json",rows)
