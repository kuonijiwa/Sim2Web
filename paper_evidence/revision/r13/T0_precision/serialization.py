"""Observe pre-cast mesh, run original publisher unchanged, reread disk. Do not use these builds for timings."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import pyvista as pv
from sim2web.pipeline import _Publisher,build
from unittest.mock import patch
out=Path(__file__).parent
publish=_Publisher.__call__
def measure(k):
    counts={}
    def audited(self,mesh,relative,is_section):
        # Copy before the original publisher mutates the VTK dataset.
        raw={("geometry","coordinates"):np.asarray(mesh.points).copy()}
        for assoc,holder in [("point",mesh.point_data),("cell",mesh.cell_data)]:
            for name in holder:
                arr=np.asarray(holder[name])
                if arr.dtype.kind!="f":continue
                if name not in self.contract.quantitative or self.contract.is_category(name):continue
                target=name+"_DisplayOnly" if assoc=="point" and self.contract.is_cell_authoritative(name) else name
                raw[assoc,target]=arr.copy()
        product=publish(self,mesh,relative,is_section)
        actual=pv.read(self.stage_dir/relative)
        for (assoc,name),ref in raw.items():
            field=actual.points if assoc=="geometry" else (actual.point_data if assoc=="point" else actual.cell_data).get(name)
            if field is None:continue
            a=np.asarray(field)
            assert a.dtype==np.float32 and a.shape==ref.shape
            err=np.abs(a.astype("d")-ref.astype("d"))
            den=np.abs(ref.astype("d"))
            idx=("section" if is_section else "layer",assoc,name,str(ref.dtype))
            row=counts.setdefault(idx,dict(case=k,kind=idx[0],association=assoc,array=name,input_to_publisher=idx[3],files=0,values=0,bit_mismatches=0,max_abs=0.,max_abs_reference=0.,max_relative_to_array_max=None,max_per_value=0.))
            row["bit_mismatches"]+=int(np.count_nonzero(a.view("u4")!=ref.astype("f4").view("u4")))
            row["files"]+=1;row["values"]+=a.size
            row["max_abs"]=max(row["max_abs"],float(err.max()))
            row["max_abs_reference"]=max(row["max_abs_reference"],float(den.max()))
            row["max_per_value"]=max(row["max_per_value"],float(np.max(np.divide(err,den,out=np.zeros_like(err),where=den>0))))
        return product
    cfg,_=case(k);baseline=cfg.cache_dir;cfg.output.dir=str(TEMP/"serialization"/k)
    with patch.object(_Publisher,"__call__",audited):
        build(cfg,copy_viewer=False,quality=False)
    if baseline.is_dir():
        from sim2web.writer import sha256_file
        left={p.relative_to(baseline):p for p in baseline.rglob("*.vtp")}
        right={p.relative_to(cfg.cache_dir):p for p in cfg.cache_dir.rglob("*.vtp")}
        different=[str(p) for p in sorted(left.keys()|right.keys()) if p not in left or p not in right or sha256_file(left[p])!=sha256_file(right[p])]
        save(out/("repeat_"+k+".json"),dict(products=len(left),different=different))
    for row in counts.values():
        if row["max_abs_reference"]:row["max_relative_to_array_max"]=row["max_abs"]/row["max_abs_reference"]
    table(out/("serialization_"+k+".csv"),list(counts.values()))
if __name__=="__main__":
    from measure import measure as source_comparison
    for k in sys.argv[1:] or [*list("ABCDEFGH"),"G_plate",*STAGED_A]:
        measure(k)
        if k in STAGED_A:source_comparison(k,TEMP/"serialization"/k/"model_cache")
