from sequence import *
from resume import ok
from web import trial
def attempt(f,*a,**kw):
    try:f(*a,**kw)
    except RuntimeError as e:print("See failure",e,flush=True)
if __name__=='__main__':
    if not ok('checks/python'):command('python',[sys.executable,'-m','pytest','-q'])
    refresh()
    if not ok('checks/realdata'):command("realdata",[sys.executable,"-m","pytest","-q","-m","realdata"],env={**os.environ,"SIM2WEB_REALDATA":"1"})
    for i in (1,2,3):
        for k in ['crankshaft_subdivide','plate_subdivide','crankshaft_corner','plate_corner']:
            if not ok(f'runs/{k}/{i}/validate'):attempt(measure,k,i)
    if not ok('runs/5M/1/validate'):attempt(measure,'5M',1)
    for engine in ('Chrome','Edge','Firefox'):
        if not ok(f'web/A_{engine}_1'):attempt(trial,'A',engine,1)
    for i in range(1,4):
        for mode in ['r16LAN','LAN','r164G','baseline','jitter','interrupt']:
            for k in 'AC':
                if not ok(f'web/{k}_{mode}_{i}'):attempt(trial,k,mode,i)
    if not ok("checks/parallel"):launch("parallel")
