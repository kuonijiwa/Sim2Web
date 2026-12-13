import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from sim2web.checks import stress_unit_check
out=Path(__file__).parent
units={"Pa":1,"kPa":1e3,"MPa":1e6}
rows=[]
def sweep(label,m,field,pa,zz):
    for true,factor in units.items():
        m.cell_data[field]=pa/factor
        for declared in units:
            res=stress_unit_check(m,field,zz,declared)
            status={"indeterminate":"indeterminate","consistent":"pass","inconsistent":"warning"}[res["assessment"]]
            rows.append(dict(scenario=label,true=true,declared=declared,result=status,equivalent_kN_m3=res.get("implied_unit_weight_kN_m3_if_"+declared),status=res["status"],candidates=",".join(res.get("consistent_units",[])),r2=res.get("fit_r2")))
m=pv.ImageData(dimensions=(9,8,41),spacing=(1,1,.5)).cast_to_unstructured_grid()
depth=20-m.cell_centers().points[:,2]
for label,k,sv in [("gravity",1,20000*depth),("K2",2,20000*depth),("K3",3,20000*depth),("uniform",2,np.full_like(depth,1e6)),("layered",1,16000*np.minimum(depth,6)+22000*np.clip(depth-6,0,7)+28000*np.maximum(depth-13,0)),("adversarial_non_gravity_low_gradient",1,1e6+20*depth)]:
    p=np.zeros((m.n_cells,6)); p[:,0]=p[:,1]=-k*sv;p[:,2]=-sv
    sweep(label,m,"S",p,2)
tiny=m.extract_cells(np.arange(8));sweep("insufficient",tiny,"S",np.ones((8,6)),2)
sparse=m.extract_cells(np.arange(8*7*3))
sweep("insufficient_depth_bins",sparse,"S",np.ones((sparse.n_cells,6)),2)
cfg,path=case("A");m=pv.read(path);s=cfg.fields.stress.name
sweep("A",m,s,np.asarray(m.cell_data[s],dtype="d")*units[cfg.fields.stress.unit],cfg.resolve_stress_order(path)[0].index("ZZ"))
table(out/"matrix.csv",rows)
