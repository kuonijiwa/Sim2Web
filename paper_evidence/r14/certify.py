"""Record the release gates using subprocess exit codes, commands and wall time."""
import json,os,subprocess,sys,time,shutil
from pathlib import Path
from common import ROOT,HERE,TEMP
folder=HERE/"release_tests";folder.mkdir(exist_ok=True)
actions={
    "python":[sys.executable,"-m","pytest","-q","--disable-warnings"],
    "viewer":["node","--test","viewer/tests/lib.test.js"],
    "workbench":["node","--test","workbench/tests/model.test.js"],
    "realdata":[sys.executable,"-m","pytest","-q","-m","realdata","--disable-warnings","--basetemp="+str(TEMP/"release_contract_realdata")]}
for action in sys.argv[1:] or actions.keys():
    argv=actions[action];env=os.environ.copy()
    for key in ["SIM2WEB_REALDATA","SIMWEBVIEW_REALDATA"]:env.pop(key,None)
    if action=="realdata":env["SIM2WEB_REALDATA"]="1"
    start=time.perf_counter()
    with (folder/(action+".log")).open("w",encoding="utf8") as stream:
        p=subprocess.run(argv,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    data=dict(command=argv,exit_code=p.returncode,wall_seconds=time.perf_counter()-start,
        realdata=env.get("SIM2WEB_REALDATA"),release_candidate=subprocess.check_output(["git","rev-parse","fix/r14"],text=True).strip())
    (folder/(action+".json")).write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    print(action,data,flush=True)
    if p.returncode:sys.exit(p.returncode)
