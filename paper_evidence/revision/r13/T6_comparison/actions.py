import sys,time,subprocess,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
out=Path(__file__).parent
pvbin=Path((ARCHIVE/"pvpython_path.txt").read_text(encoding="utf-8-sig").strip())
for k in "ACDBF":
    folder=TEMP/"t6"/k
    script=folder/"pv_action_defaults.py";shutil.copyfile(out/"pv_action_defaults.py",script)
    target=folder/"pv_actions.json";cmd=[str(pvbin),str(script),str(folder/"job.json"),str(target)]
    t=time.perf_counter();p=subprocess.run(cmd,capture_output=True,text=True,errors="replace")
    r=dict(command=cmd,exit_code=p.returncode,seconds=time.perf_counter()-t,output=p.stdout+p.stderr)
    if p.returncode==0:r.update(json.loads(target.read_text()))
    save(out/(k+"_pv_actions.json"),r);print(k,p.returncode)

subprocess.run([sys.executable,str(out/"published_principal.py")],check=True)
