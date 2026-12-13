"""Modes check or timing. Serial child processes. Timing requires author-confirmed idle host."""
import sys,time,subprocess,shutil,difflib,ctypes
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import yaml
from sim2web.inspect import inspect_vtu,draft_config
from sim2web.config import config_from_dict
out=Path(__file__).parent
def leaf(obj,prefix=""):
    if isinstance(obj,dict):
        return {k:v for n,x in obj.items() for k,v in leaf(x,(prefix+"."+n).strip(".")).items()}
    return {prefix:obj}
def prepare(k):
    cfg,src=case(k); stage=json.loads((cfg.cache_dir/"index.json").read_text(encoding="utf8"))["stages"][0]
    folder=TEMP/"t6"/k;folder.mkdir(parents=True,exist_ok=True)
    local=folder/(k+".vtu")
    if not local.exists():shutil.copyfile(src,local)
    pvbin=Path((ARCHIVE/"pvpython_path.txt").read_text(encoding="utf-8-sig").strip())
    job=dict(source=str(local),order=cfg.resolve_stress_order(src)[0],threshold=cfg.geometry.excavation.null_threshold,void=stage["void"]["cells"]>0,sections={axis:[a["value"] for a in rows] for axis,rows in stage["sections"].items()},unit=cfg.fields.stress.unit,to_MPa={"MPa":1,"Pa":1e-6}[cfg.fields.stress.unit],glance=str(ARCHIVE/"Glance_Kitware.html"))
    shutil.copyfile(out/"pv_workflow.py",folder/"pv_workflow.py")
    jobfile=folder/"job.json";save(jobfile,job)
    args=cfg.to_dict();args["input"]["stages"][0]["file"]=str(local);args["output"]["dir"]=str(folder/"site")
    file=folder/"sim2web.yaml";file.write_text(yaml.safe_dump(args),encoding="utf8")
    draft=draft_config(inspect_vtu(src),cfg.input.stages[0].file)
    before=leaf(config_from_dict(yaml.safe_load(draft),cfg.base_dir).to_dict())
    after=leaf(cfg.to_dict())
    # Scratch output relocation is implementation detail of this experiment.
    skip={"output.dir"}
    settings=[dict(setting=p,from_draft=before.get(p),to_final=after.get(p)) for p in sorted(set(before)|set(after)) if p not in skip and before.get(p)!=after.get(p)]
    save(out/(k+"_sim_actions.json"),dict(actions=["Open source in inspect","Save generated configuration",*["Set "+r["setting"] for r in settings],"Build package","Validate package"],settings=settings,scope="One logical list-valued setting counts once; CLI authoring path. Per-stage filename edits are grouped."))
    return pvbin,jobfile,folder,file
if __name__=="__main__":
    mode=sys.argv[1]
    for k in sys.argv[2] if len(sys.argv)>2 else "ACDBF":
        pvbin,job,folder,cfg=prepare(k)
        for trial in range(1,2 if mode=="check" else 4):
            for action in (["check"] if mode=="check" else ["default","corrected","build","validate","sample"]):
                dest=folder/action
                if action in ["check","default","corrected"]:
                    cmd=[str(pvbin),str(folder/"pv_workflow.py"),str(job),action,str(dest)]
                else:
                    cmd=[sys.executable,"-m","sim2web","build" if action=="build" else "validate",str(cfg)]
                    if action=="sample":cmd+=["--sections","10"]
                def cpu_sample():
                    idle,kernel,user=(ctypes.c_ulonglong() for i in range(3))
                    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle),ctypes.byref(kernel),ctypes.byref(user))
                    return idle.value,kernel.value+user.value
                a=cpu_sample();time.sleep(1);b=cpu_sample()
                busy=100*(1-(b[0]-a[0])/max(1,b[1]-a[1]))
                mem=ctypes.create_string_buffer(64)
                ctypes.c_uint32.from_buffer(mem).value=64
                ctypes.windll.kernel32.GlobalMemoryStatusEx(mem)
                free_mb=ctypes.c_uint64.from_buffer(mem,16).value/2**20
                now=time.perf_counter()
                p=subprocess.run(cmd,capture_output=True,text=True,errors="replace")
                row=dict(case=k,trial=trial,host_cpu_busy_percent_before=busy,host_free_physical_MiB_before=free_mb,action=action,command=cmd,exit_code=p.returncode,wall_seconds=time.perf_counter()-now,stdout_tail=p.stdout[-1600:],stderr_tail=p.stderr[-2400:])
                artifact=dest/("check.json" if action=="check" else "pack.json")
                if action in ["check","default","corrected"] and not p.returncode:row.update(json.loads(artifact.read_text()))
                save(out/(k+"_"+action+"_"+str(trial)+".json"),row)
                print(k,trial,action,p.returncode,flush=True)
    if mode=="check" and os.environ.get("R13_CHECK_ONLY")!="1":
        # Optional combined run; measured workflows start after all correctness checks.
        for key in sys.argv[2] if len(sys.argv)>2 else "ACDBF":
            result=out/(key+"_check_1.json")
            if json.loads(result.read_text())["exit_code"]:
                raise RuntimeError("Corrected ParaView check failed for "+key)
        p=subprocess.run([sys.executable,__file__,"timing",sys.argv[2] if len(sys.argv)>2 else "ACDBF"])
        sys.exit(p.returncode)
