"""Non-overlapping wall-clock instrumentation of stock CLI calls."""
import time, sys, json, functools
from pathlib import Path
from sim2web import pipeline, cli
times={}
def wrap(obj,name,key):
    original=getattr(obj,name)
    @functools.wraps(original)
    def call(*args,**kwargs):
        start=time.perf_counter()
        result=original(*args,**kwargs)
        times[key]=times.get(key,0)+time.perf_counter()-start
        return result
    setattr(obj,name,call)
for name in ("inner_boundary","exterior_surface","excavation_boundary"):
    wrap(pipeline,name,"surface")
for name in ("section_whole","section_per_group","section_discontinuous"):
    wrap(pipeline,name,"cut")
wrap(pipeline,"split_internal_faces","contacts")
wrap(pipeline,"write_vtp","vtp")
wrap(pipeline.pv,"read","read")
original=Path.write_text
def timed_write(self,*args,**kwargs):
    t=time.perf_counter()
    result=original(self,*args,**kwargs)
    if self.name=="index.json": times["index"]=time.perf_counter()-t
    return result
Path.write_text=timed_write
start=time.perf_counter()
rc=cli.main(["build",*sys.argv[1:]])
times["other"]=time.perf_counter()-start-sum(times.values())
print("R17_TIMINGS",json.dumps(times))
sys.exit(rc)
