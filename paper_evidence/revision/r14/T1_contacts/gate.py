"""Check all synthetic models and compare current geometry products to the r13 welded reference."""
import json,sys,subprocess,time,hashlib
from pathlib import Path
import measure
from measure import case, out, TEMP, save, synthetic
from common import ROOT,NAMES
original=case
def gate_case(k):
    cfg,src=original(k)
    cfg.output.dir=str(TEMP/k/"geometry_release")
    return cfg,src
if __name__=="__main__":
    synthetic()
    measure.case=gate_case
    for k in "CDF":
        cfg,_=gate_case(k)
        argv=[sys.executable,"-m","sim2web","build",str(ROOT/"examples"/NAMES[k]/"sim2web.yaml"),"--no-viewer","--set","sections.enabled=false","--set","output.dir="+cfg.output.dir]
        start=time.perf_counter()
        with (out/(k+"_gate.log")).open("w",encoding="utf8") as f:
            rc=subprocess.run(argv,stdout=f,stderr=subprocess.STDOUT).returncode
        row=dict(argv=argv,exit_code=rc,seconds=time.perf_counter()-start)
        if not rc:
            stage=json.loads((cfg.cache_dir/"index.json").read_text(encoding="utf8"))["stages"][0]
            row["layers"]=stage["layers"]
            row["match_classification_input"]=all(Path(TEMP/k/"site"/p["file"]).exists() and
                hashlib.sha256((TEMP/k/"site"/p["file"]).read_bytes()).hexdigest()==p["sha256"] for p in stage["layers"])
            measure.real(k)
        save(out/(k+"_gate.json"),row)
        if rc:sys.exit(rc)
