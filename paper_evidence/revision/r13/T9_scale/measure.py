"""Serial scale trials. Record actual child peak working set, log tail and resource-stop conditions."""
import sys,time,ctypes,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from ctypes import wintypes as w
out=Path(__file__).parent
ctypes.windll.kernel32.SetErrorMode(3)  # suppress OS modal crash dialogs only for test children
class Counters(ctypes.Structure):
    _fields_=[("cb",w.DWORD),("faults",w.DWORD)]+[(k,ctypes.c_size_t) for k in ("peak_ws","ws","peak_paged","paged","peak_nonpaged","nonpaged","commit","peak_commit")]
def cpu():
    idle,kernel,user=(ctypes.c_ulonglong() for i in range(3))
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle),ctypes.byref(kernel),ctypes.byref(user))
    return idle.value,kernel.value+user.value
def memory(offset=32):
    raw=ctypes.create_string_buffer(64);ctypes.c_uint32.from_buffer(raw).value=64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(raw)
    return ctypes.c_uint64.from_buffer(raw,offset).value
for key in ("5M","10M"):
    folder=TEMP/"scale"/key
    for trial in (1,2,3):
        for action in ("build","validate","sample","browser"):
            if action=="browser":
                cmd=["node",str(out.parent/"T7_browsers/measure.mjs"),key+"_"+str(trial),"Chrome","C:/Program Files/Google/Chrome/Application/chrome.exe",str(folder/"site"),"scale"]
            else:
                cmd=[sys.executable,"-m","sim2web","build" if action=="build" else "validate",str(folder/"case.yaml")]
                if action=="sample":cmd+=["--sections","3"]
            a=cpu();time.sleep(.5);b=cpu();busy=100*(1-(b[0]-a[0])/max(1,b[1]-a[1]))
            free_physical=memory(16)
            log=out/(key+"_"+str(trial)+"_"+action+".log");start=time.perf_counter();reserve=768*2**20;reason=None;ws=commit=0;minimum=memory()
            with log.open("w",encoding="utf8") as f:
                p=subprocess.Popen(cmd,stdout=f,stderr=f)
                while p.poll() is None:
                    cnt=Counters();cnt.cb=ctypes.sizeof(cnt)
                    if ctypes.windll.psapi.GetProcessMemoryInfo(w.HANDLE(int(p._handle)),ctypes.byref(cnt),cnt.cb):
                        ws=max(ws,cnt.peak_ws);commit=max(commit,cnt.peak_commit)
                    remaining=memory();minimum=min(minimum,remaining)
                    if remaining<reserve:
                        reason="Host commit headroom below 768 MiB; stopped trial to preserve workstation";p.terminate();break
                    time.sleep(.15)
                code=p.wait()
            row=dict(action=action,case=key,trial=trial,host_cpu_busy_percent_before=busy,host_free_memory_bytes_before=free_physical,command=cmd,exit_code=code,seconds=time.perf_counter()-start,peak_child_working_set=ws,peak_child_commit=commit,minimum_available_commit=minimum,stop_reason=reason)
            if action=="build" and code==0:
                site=folder/"site"; stage=json.loads((site/"model_cache/index.json").read_text())["stages"][0]
                row.update(primary=[l for l in stage["layers"] if l["role"]=="primary"][0]["bytes"],sections=sum(map(len,stage["sections"].values())),total_bytes=sum(f.stat().st_size for f in site.rglob("*") if f.is_file() and "validation" not in f.parts))
            save(log.with_suffix(".json"),row)
            if code and action=="build":break
