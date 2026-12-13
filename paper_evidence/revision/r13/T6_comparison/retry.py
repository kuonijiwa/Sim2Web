"""Repeat isolated failed packaging trials after repairing the measurement harness."""
import sys,time,subprocess,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
out=Path(__file__).parent
for k in "ACDBF":
    folder=TEMP/"t6"/k
    records=sorted(out.glob(k+"_*.json"))
    for path in records:
        old=json.loads(path.read_text(encoding="utf8"))
        if not isinstance(old,dict) or old.get("action") not in ("default","corrected") or old.get("exit_code")==0 or "failure" in path.stem:continue
        action=old["action"];cmd=old["command"];shutil.copyfile(out/"pv_workflow.py",folder/"pv_workflow.py")
        backup=path.with_name(path.stem+"_initial_failure.json")
        if not backup.exists():shutil.copyfile(path,backup)
        now=time.perf_counter();p=subprocess.run(cmd,capture_output=True,text=True,errors="replace")
        row=dict(case=k,trial=old["trial"],action=action,command=cmd,exit_code=p.returncode,wall_seconds=time.perf_counter()-now,stdout_tail=p.stdout[-1800:],stderr_tail=p.stderr[-2300:],retry_after_harness_repair=True)
        if not p.returncode:row.update(json.loads((folder/action/"pack.json").read_text()))
        save(path,row);print(k,action,p.returncode,flush=True)
