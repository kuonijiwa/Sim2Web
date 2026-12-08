"""Sequential workstation runs. Set R14_REPO to a checkout of evidence/r14."""
import argparse
import datetime
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import psutil

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
OLD = Path(os.environ["R14_REPO"]) / "paper_evidence/r14"
SCRATCH = Path(os.environ.get("R16_SCRATCH", "F:/sim2web_r16_measurements"))
R14 = Path(os.environ.get("R14_SCRATCH", "F:/sim2web_r14_measurements"))
sys.path.insert(0, str(OLD))
from common import NAMES

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def run(name, argv, env=None):
    dest = OUT / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(name, flush=True)
    cpu = psutil.cpu_percent(interval=1)
    available = psutil.virtual_memory().available
    utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    t = time.perf_counter()
    with dest.with_suffix(".log").open("w", encoding="utf-8") as f:
        proc = subprocess.run(argv, cwd=ROOT, env=env, stdout=f, stderr=subprocess.STDOUT)
    row = dict(command=list(map(str,argv)), exit_code=proc.returncode, seconds=time.perf_counter()-t,
               start_utc=utc, cpu_percent_before=cpu, available_bytes_before=available)
    save(dest.with_suffix(".json"), row)
    if proc.returncode:
        raise SystemExit(proc.returncode)

def suites():
    run("tests/python", [sys.executable, "-m", "pytest", "-q", "--disable-warnings"])
    for suite in ["viewer","workbench"]:
        run("tests/"+suite, ["node","--test",f"{suite}/tests/"+("lib.test.js" if suite=="viewer" else "model.test.js")])
    run("tests/T1", [sys.executable, str(OUT/"analysis.py"), "synthetic"])
    run("tests/realdata", [sys.executable, "-m","pytest","-q","-m","realdata","--disable-warnings",
                           "--basetemp="+str(SCRATCH/"pytest_realdata")], dict(os.environ,SIM2WEB_REALDATA="1"))

def build(k, branch, trial, validate=False):
    cfg = ROOT / "examples" / NAMES[k] / "sim2web.yaml"
    site = SCRATCH / k / "site"
    opts = [str(cfg), "--set", "output.dir="+str(site)]
    dest = f"{branch}/{k}/{trial}"
    run(dest+"/build", [sys.executable,"-m","sim2web","build",*opts])
    index=json.loads((site/"model_cache/index.json").read_text(encoding="utf-8"))
    report=site/"model_cache/build_report.json"
    s=index["stages"][0]
    save(OUT/dest/"size.json",dict(generator=index["generator"],source=s["source"],layers=s["layers"],
        sections=sum(map(len,s["sections"].values())),bytes=sum(p.stat().st_size for p in site.rglob("*") if p.is_file())))
    shutil.copy2(report, OUT/dest/"build_report.json")
    if validate:
        for task in ["validate","sample"]:
            run(dest+"/"+task,[sys.executable,"-m","sim2web","validate",*opts,"--out",str(OUT/dest/task),
                *(["--sections","10"] if task=="sample" else [])])
    else:
        prev = R14/k/"site"
        def listing(root):
            return {p.relative_to(root).as_posix():digest(p) for p in root.rglob("*") if p.is_file()}
        a,b=listing(prev),listing(site)
        rows=[dict(file=f,old=a.get(f),new=b.get(f),identical=f in a and a[f]==b.get(f)) for f in sorted(a.keys()|b.keys())]
        save(OUT/dest/"comparison.json",rows)
        def differences(a,b,path=""):
            if isinstance(a,dict) and isinstance(b,dict):
                return [item for key in sorted(a.keys()|b.keys())
                        for item in differences(a.get(key),b.get(key),path+"/"+key)]
            if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
                return [item for i,(x,y) in enumerate(zip(a,b))
                        for item in differences(x,y,path+"/"+str(i))]
            return [] if a==b else [dict(key=path,old=a,new=b)]
        for name in ("index","build_report"):
            rel=Path("model_cache")/(name+".json")
            save(OUT/dest/(name+"_differences.json"),
                 differences(json.loads((prev/rel).read_text(encoding="utf8")),
                             json.loads((site/rel).read_text(encoding="utf8"))))
        if not any(r["file"].endswith(".vtp") for r in rows) or any(not r["identical"] for r in rows if r["file"].endswith(".vtp")):
            raise SystemExit("VTP byte comparison failed for "+k)

if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("task", choices=["suites","compare","timings"])
    a=arg.parse_args()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if a.task=="suites":
        suites()
    elif a.task=="compare":
        for k in "ABDE":
            build(k,"compatibility",1)
    else:
        for i in range(1,4):
            for k in "CF":
                build(k,"timings",i,True)
