"""Serial timing and product identity audit. Run from the repository root."""
import sys, os, time, json, shutil, hashlib, subprocess, datetime
from pathlib import Path
import psutil
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
TEMP = Path(os.environ.get("R17_WORK", "F:/sim2web_r17_measurements"))
BASE = Path(os.environ.get("R16_WORK", "F:/sim2web_r16_measurements"))
NAMES=dict(zip("ABCDEF",["flac3d_cavern_iv2","flac3d_slope_exac23","3dec_slope","flac3d_pit_case4","ogs_slope","3dec_slope_case_f"]))
def save(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf8")
def sha(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()
def run(name,args,**kwargs):
    path=OUT/name
    path.parent.mkdir(exist_ok=True,parents=True)
    info=dict(command=list(map(str,args)),cpu=psutil.cpu_percent(interval=1),free=psutil.virtual_memory().available,
              start=datetime.datetime.now(datetime.timezone.utc).isoformat())
    print(name,flush=True)
    start=time.perf_counter()
    with path.with_suffix(".log").open("wb") as stream:
        proc=subprocess.Popen(args,stdout=stream,stderr=subprocess.STDOUT,**kwargs)
        peak=0
        while proc.poll() is None:
            try: peak=max(peak,psutil.Process(proc.pid).memory_info().peak_wset)
            except psutil.Error: pass
            time.sleep(.05)
    info.update(seconds=time.perf_counter()-start,exit_code=proc.returncode,peak_wset=peak)
    save(path.with_suffix(".json"),info)
    if proc.returncode: raise RuntimeError(name)
def hashes(site):
    return {f.relative_to(site).as_posix():sha(f) for f in sorted(site.rglob("*.vtp"))}
def measure(key,trial):
    site=TEMP/key/"site"
    dest=OUT/"runs"/key/str(trial)
    if key in NAMES: cfg=ROOT/"examples"/NAMES[key]/"sim2web.yaml"
    elif key=="5M": cfg=Path("F:/sim2web_r13_measurements/scale/5M/case.yaml")
    else: cfg=TEMP/key/(key.split("_")[0]+".yaml")
    options=[str(cfg),"--set","output.dir="+str(site)]
    run(dest/"build",[sys.executable,OUT/"profile_build.py",*options])
    if key in NAMES:
        ref=hashes(BASE/key/"site")
        got=hashes(site)
        mismatch=[n for n in sorted(set(ref)|set(got)) if ref.get(n)!=got.get(n)]
        save(dest/"hashes.json",dict(files=len(got),differences=mismatch,sha256=got))
        if not ref or mismatch: raise RuntimeError("STOP: "+str(mismatch))
    cache=site/"model_cache"
    shutil.copyfile(cache/"build_report.json",dest/"report.json")
    idx=json.loads((cache/"index.json").read_text(encoding="utf8"))
    stage=idx["stages"][0]
    save(dest/"size.json",dict(generator=idx["generator"],source=stage["source"],layers=stage["layers"],
           sections=sum(map(len,stage["sections"].values())),bytes=sum(p.stat().st_size for p in site.rglob("*") if p.is_file())))
    if key not in NAMES:
        run(dest/"validate",[sys.executable,"-m","sim2web","validate",*options,"--out",str(dest/"validation")])
if __name__=="__main__":
    for i in (1,2,3):
        for item in sys.argv[1:]: measure(item,i)
