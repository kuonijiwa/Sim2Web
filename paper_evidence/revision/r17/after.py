from sequence import *
from web import trial
while not (OUT/'checks/finish.json').exists() or (OUT/'checks/finish.json').stat().st_mtime < (OUT/'checks/finish.log').stat().st_mtime:
    time.sleep(5)
if not (OUT/'web/A_Edge_1.result.json').exists():
    for ext in ['json','log']:
        f=OUT/'web'/('A_Edge_1.'+ext)
        if f.exists():shutil.copyfile(f,OUT/'preflight'/('edge_handoff.'+ext))
    trial('A','Edge',1)
launch('probe')
launch('historical')
launch('metadata')
