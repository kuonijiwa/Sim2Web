"""Run sequential fresh CLI processes; report trial times, exact argv and exit status."""
import argparse
import json
import shutil
import subprocess
import sys
import time
import datetime
import platform
from pathlib import Path

from common import HERE, ROOT, ARCHIVE, NAMES, TEMP
from sim2web.config import load_config

def config(k):
    if k in NAMES:
        return ROOT / "examples" / NAMES[k] / "sim2web.yaml"
    if k == "stages":
        return ROOT / "examples/flac3d_cavern_stages/sim2web.yaml"
    if k in ("smoke", "5M"):
        return Path("F:/sim2web_r13_measurements/scale") / k / "case.yaml"
    return ARCHIVE / {"G":"abaqus/crankshaft.yaml", "G_plate":"abaqus/plate.yaml", "H":"moose/case.yaml"}[k]

def measure(k, trial, tasks, batch):
    folder = HERE / batch / k / str(trial)
    folder.mkdir(parents=True, exist_ok=True)
    cfg = config(k)
    site = TEMP / k / "site"
    cache = site / load_config(cfg).output.cache
    success = True
    for task in tasks:
        action = "validate" if task == "sample" else task
        args = [sys.executable, "-m", "sim2web", action, str(cfg), "--set", "output.dir="+str(site)]
        if action == "validate":
            args += ["--out", str(folder/task)]
        if task == "sample":
            args += ["--sections", "10"]
        import sim2web
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            import psutil
            cpu=psutil.cpu_percent(interval=.5)
            memory=psutil.virtual_memory().available
        except ImportError:
            cpu=memory=None
        started=time.perf_counter()
        with (folder/(task+".log")).open("w", encoding="utf8") as stream:
            rc=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT).returncode
        result=dict(command=args,exit_code=rc,seconds=time.perf_counter()-started,
                    version=sim2web.__version__,runtime_package=sim2web.__file__,start_utc=utc,cpu_busy_percent_before=cpu,available_ram_bytes_before=memory)
        if action == "build" and rc==0:
            idx=json.loads((cache/"index.json").read_text(encoding="utf8"))
            result["stages"]=[dict(id=s["id"],source=s["source"],layers=s["layers"],
                sections=sum(map(len,s["sections"].values()))) for s in idx["stages"]]
            result["package_bytes"]=sum(p.stat().st_size for p in site.rglob("*") if p.is_file()
                                        and "validation" not in p.relative_to(site).parts)
            shutil.copy2(cache/"build_report.json", folder/"build_report.json")
        (folder/(task+".json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
        print(k,trial,task,rc,round(result["seconds"],2),flush=True)
        if rc:
            success=False
            if action=="build":
                break
    return success

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("cases",nargs="+")
    ap.add_argument("--batch",default="timings")
    ap.add_argument("--trials",type=int,default=3)
    ap.add_argument("--tasks",nargs="+",default=["build","validate","sample"])
    a=ap.parse_args()
    success=True
    for i in range(1,a.trials+1):
        for k in a.cases:
            success=measure(k,i,a.tasks,a.batch) and success
    sys.exit(0 if success else 1)
