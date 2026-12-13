"""One untimed follow-up for a resource stop. Capture live Python stack samples without modifying Sim2Web."""
import sys,time,ctypes,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
out=Path(__file__).parent
trials=[json.loads((out/("10M_"+str(i)+"_build.json")).read_text()) for i in (1,2,3)]
if not any(r.get("stop_reason") for r in trials):sys.exit(0)
cfg=TEMP/"scale/10M/case.yaml";dest=TEMP/"scale/10M_diagnostic_site"
code="import faulthandler,sys;faulthandler.dump_traceback_later(2,repeat=True);from sim2web.cli import main;sys.exit(main())"
cmd=[sys.executable,"-u","-c",code,"build",str(cfg),"--set","output.dir="+str(dest)]
t=time.perf_counter();reason=None;reserve=768*2**20;ctypes.windll.kernel32.SetErrorMode(3)
with (out/"10M_diagnostic.log").open("w",encoding="utf8") as f:
    child=subprocess.Popen(cmd,stdout=f,stderr=f)
    while child.poll() is None:
        stats=ctypes.create_string_buffer(64);ctypes.c_uint32.from_buffer(stats).value=64;ctypes.windll.kernel32.GlobalMemoryStatusEx(stats)
        available=ctypes.c_uint64.from_buffer(stats,32).value
        if available<reserve:
            reason="same 768 MiB remaining commit threshold reached";child.terminate();break
        time.sleep(.1)
    rc=child.wait()
save(out/"10M_diagnostic.json",dict(command=cmd,exit_code=rc,seconds=time.perf_counter()-t,reason=reason,last_headroom_bytes=available,completed_files=[str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()]))
