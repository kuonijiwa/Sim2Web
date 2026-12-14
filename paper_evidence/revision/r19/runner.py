"""From repository root: python paper_evidence/revision/r19/runner.py glance sim field"""
import sys, time, json, subprocess, os
from pathlib import Path
from datetime import datetime, timezone
import psutil
d=Path('paper_evidence/revision/r19')
raw=d/'raw'
raw.mkdir(exist_ok=True)
r4=Path(os.getenv('R4','C:/swv_r4_20261121'))
r13=Path(os.getenv('T6','F:/sim2web_r13_measurements/t6'))
r17=Path(os.getenv('R17','F:/sim2web_r17_measurements'))
def run(mode,k,i):
    stem=raw/f'{k}_{mode}_{i}'
    rec=stem.with_suffix('.json')
    info=stem.with_suffix('.process.json')
    if info.exists():return
    assert not rec.exists()
    base=['node',str(d/f'{mode}.mjs')]
    if mode in ['glance','embedded']:
        cmd=['node',str(d/'glance.mjs'),str(Path.cwd()),str(r4/'Glance_Kitware.html' if mode=='glance' else r13/k/'default/scene.html'),str(rec),'no_screenshot','1']
        if mode=='glance':cmd.append(str(r13/k/'default/scene.vtkjs'))
    else:
        cmd=base+[str(r17/k/'site'),str(rec)]
    meta=dict(case=k,mode=mode,trial=i,argv=cmd,utc=datetime.now(timezone.utc).isoformat(),
        availableBytes=psutil.virtual_memory().available,cpuPct=psutil.cpu_percent(interval=1))
    t=time.monotonic()
    print(meta['utc'],stem,flush=True)
    log=stem.with_suffix('.tmp')
    with log.open('wb') as f:
        proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT)
        root=psutil.Process(proc.pid)
        peak=0
        while proc.poll() is None:
            try:
                total=0
                for child in root.children(recursive=True):
                    try:
                        if child.name().lower()=='chrome.exe': total+=child.memory_info().rss
                    except psutil.Error:pass
                peak=max(peak,total)
            except psutil.Error:pass
            time.sleep(.25)
    meta.update(seconds=time.monotonic()-t,exit=proc.returncode,peakSummedChromeWorkingSetBytes=peak)
    info.write_text(json.dumps(meta,indent=2)+'\n')
    print(meta['exit'],meta['seconds'],log.read_text(errors='replace')[-240:],flush=True)
    if not proc.returncode:log.unlink()
if __name__=='__main__':
    for mode in sys.argv[1:]:
        for i in range(1,4):
            for k in 'ABCDF':run(mode,k,i)
