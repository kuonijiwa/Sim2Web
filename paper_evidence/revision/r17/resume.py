from sequence import *
def ok(name):
    p=OUT/(name+'.json')
    return p.exists() and json.loads(p.read_text())['exit_code']==0
def finish():
    for i in (1,2,3):
        for k in ['crankshaft_subdivide','plate_subdivide','crankshaft_corner','plate_corner']:
            if not ok(f'runs/{k}/{i}/validate'):measure(k,i)
    if not ok('runs/5M/1/validate'):measure('5M',1)
    from web import trial
    for engine in ('Chrome','Edge','Firefox'):
        if not ok(f'web/A_{engine}_1'):trial('A',engine,1)
    for i in range(1,4):
        for mode in ['r16LAN','LAN','r164G','baseline','jitter','interrupt']:
            for k in 'AC':
                if not ok(f'web/{k}_{mode}_{i}'):trial(k,mode,i)
    launch("parallel")
if __name__=='__main__':
    if 'aux' in sys.argv:
        while not (OUT/'checks/export.json').is_file():time.sleep(3)
        assert ok('checks/export')
        for name in ['groups','accuracy']:
            try:launch(name)
            except RuntimeError:print('See checks/'+name+'.log')
    else:finish()
