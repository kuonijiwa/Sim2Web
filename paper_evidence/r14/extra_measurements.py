"""Supplemental r14 measurements; each external command is recorded on completion."""
import json, shutil, subprocess, sys, time, os
from pathlib import Path
from common import HERE, TEMP, ROOT, NAMES
from run_cases import config
out=HERE/"web"
out.mkdir(exist_ok=True)
def run(args, name):
    started=time.perf_counter()
    with (out/(name+".log")).open("w",encoding="utf8") as f:
        rc=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT).returncode
    (out/(name+"_command.json")).write_text(json.dumps(dict(command=list(map(str,args)),exit_code=rc,wall_seconds=time.perf_counter()-started),indent=2),encoding="utf8")
    print(name,rc,flush=True)
    return rc

def sensitivity():
    for k,tols in (("A",["1e-6","1e-5","1e-4","1e-3"]),("B",["1e-5","1e-4","1e-3","1e-2"])):
        run([sys.executable,"-m","sim2web","sensitivity",str(config(k)),"--thresholds","1e-10","1e-9","1e-8","1e-7","1e-6","1e-4","1e-2","--tolerances",*tols,"--out",str(out/(k+"_sensitivity.json"))],k+"_sensitivity")
    for k in "CF":
        run([sys.executable,"-m","sim2web","build",str(config(k)),"--no-viewer","--set","sections.enabled=false","--set","geometry.exterior.internal_faces=keep","--set","output.dir="+str(TEMP/k/"generic")],k+"_generic")
        index=TEMP/k/"generic/model_cache/index.json"
        if index.is_file():
            shutil.copy2(index,HERE/"comparison"/(k+"_generic_index.json"))
    run([sys.executable,str(HERE/"comparison/actions.py")],"actions")
    run([sys.executable,str(HERE/"comparison/principal.py")],"principal")

def browser():
    chrome="C:/Program Files/Google/Chrome/Application/chrome.exe"
    for k in "ACDBF":
        run(["node","benchmark/browser_benchmark.mjs","--site",str(TEMP/k/"site"),"--browser",chrome,"--runs","3","--sections","10","--out",str(out/(k+"_browser.json"))],k+"_browser")
    work=TEMP/"web_slicing";work.mkdir(exist_ok=True)
    for k in "AC":
        d=work/("data_"+k);d.mkdir(exist_ok=True)
        shutil.copy2(Path("C:/swv_r6_20261121")/d.name/"case.json",d/"case.json")
        # Detached benchmark directory, reusing the r6 camera, positions and protocol.
        site=work/("site_"+k)
        if not site.exists():
            shutil.copytree(TEMP/k/"site",site)
        for net in ["LAN","4G"]:
            combined={"case":k,"method":"W","network":net,"cold":[],"switches":[],"warmup":[]}
            for rep in range(1,4):
                rc=run(["node","benchmark/web_slicing/measure.mjs",str(work),k,"W",net,sys.executable,"3","5"],f"{k}_{net}_{rep}")
                record=work/f"trial_{k}_W_{net}/trial.json"
                if rc or not record.exists():raise RuntimeError(f"web benchmark failed: {k} {net} {rep}")
                shutil.copy2(record,out/f"{k}_W_{net}_{rep}.json")
                values=json.loads(record.read_text(encoding="utf8"))
                for key in ["cold","switches","warmup"]:
                    combined[key].extend(dict(row,batch=rep) for row in values[key])
            (out/(k+"_W_"+net+".json")).write_text(json.dumps(combined,indent=2),encoding="utf8")
    for net in ["LAN","4G"]:
        run(["node","benchmark/r8/stage_benchmark.mjs",str(TEMP/"stages/site"),net,str(out/("stages_"+net+".json")),"3"],"stages_"+net)
if __name__=="__main__":
    if "web" in sys.argv:browser()
    if "data" in sys.argv:sensitivity()
