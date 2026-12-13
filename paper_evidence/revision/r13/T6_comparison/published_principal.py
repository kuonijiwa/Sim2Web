"""Read actual VTP values by Source_Cell_ID and compare to both native ParaView pipelines."""
import sys,shutil,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import pyvista as pv
import numpy as np
out=Path(__file__).parent
pvbin=Path((ARCHIVE/"pvpython_path.txt").read_text(encoding="utf-8-sig").strip())
fields=["Stress_Min_Principal","Stress_Mid_Principal","Stress_Max_Principal"]
for k in "ACDBF":
    cfg,src=case(k);folder=TEMP/"t6"/k
    script=folder/"pv_workflow.py";shutil.copyfile(out/"pv_workflow.py",script)
    job=json.loads((folder/"job.json").read_text())
    result={}
    for mode in ["check","check_default"]:
        dest=folder/("published_"+mode);cmd=[str(pvbin),str(script),str(folder/"job.json"),mode,str(dest)]
        t=time.perf_counter();proc=subprocess.run(cmd,capture_output=True,text=True,errors="replace")
        row=dict(exit_code=proc.returncode,command=cmd,seconds=time.perf_counter()-t,log=proc.stdout+proc.stderr)
        if not proc.returncode:
            row.update(json.loads((dest/"check.json").read_text()))
            source=np.load(dest/"native.npy",mmap_mode="r")
            peak=np.zeros(3);count=0
            for path in cfg.cache_dir.rglob("*.vtp"):
                s=pv.read(path);ids=np.asarray(s.cell_data["Source_Cell_ID"])
                published=np.column_stack([s.cell_data[f] for f in fields])
                peak=np.maximum(peak,np.abs(published.astype("d")-source[ids]).max(axis=0));count+=len(ids)
            row.update(max_vs_published_mpa=(peak*job["to_MPa"]).tolist(),compared_cell_occurrences=count)
        result[mode]=row
        save(out/(k+"_published_principal.json"),result)
