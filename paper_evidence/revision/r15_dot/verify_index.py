#!/usr/bin/env python3
"""Check initial viewer arrays against stage index and matching VTP assets."""
import argparse, json, math
from pathlib import Path
import numpy as np
import pyvista as pv
CASES = {"A":"flac3d_cavern_iv2","C":"3dec_slope"}

p=argparse.ArgumentParser()
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
native, checks={}, []
for line in (a.out/'browser_runs.jsonl').read_text().splitlines():
    row=json.loads(line)
    if not row.get('verification'):
        continue
    site=a.repo/'examples'/CASES[row['case']]/'site'
    idx=json.loads((site/'model_cache/index.json').read_bytes())
    stage=idx['stages'][0]
    field=idx['viewer']['default_field']
    section=row['initialSection']
    paths={f"layer:{layer['id']}":layer['file'] for layer in stage['layers']}
    paths['section']=stage['sections'][section['axis']][section['index']]['file']
    vr=row['verification']
    intended=vr['indexedStageRange']
    mapper=vr['coloring']
    result={'case':row['case'],'browser':row['browser'],'run':row['run'],
            'field':field,'indexedRange':intended,'actorChecks':{}}
    match_pair=lambda x,y: len(x)==len(y)==2 and all(math.isclose(b,c,rel_tol=1e-6,abs_tol=1e-12) for b,c in zip(x,y))
    result['coloringMatchesIndex']=bool(mapper['name']==field and mapper['association']==vr['expectedAssociation']
                                        and match_pair([mapper['min'],mapper['max']],intended))
    for key,actor in vr['actors'].items():
        if not actor['scalarVisibility']:
            continue
        path=site/paths[key]
        if path not in native:
            mesh=pv.read(path)
            data=mesh.point_data if vr['expectedAssociation']=='point' else mesh.cell_data
            x=np.asarray(data[field])
            assert x.ndim==1 and np.isfinite(x).all()
            native[path]=(float(x.min()), float(x.max()), mesh.n_points,mesh.n_cells)
        lo,hi,points,cells=native[path]
        result['actorChecks'][key]=dict(file=paths[key],vtpRange=[lo,hi],
            browserRange=actor['dataRange'], matchesVTP=match_pair(actor['dataRange'],[lo,hi])
            and actor['points']==points and actor['cells']==cells,
            lutRange=actor['lutRange'],lutMatchesIndex=match_pair(actor['lutRange'],intended))
    result['pass']=bool(vr['passed'] and result['coloringMatchesIndex'] and result['actorChecks'] and
        all(x['matchesVTP'] and x['lutMatchesIndex'] for x in result['actorChecks'].values()))
    checks.append(result)
(a.out/'index_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(f"{sum(r['pass'] for r in checks)} / {len(checks)} initial index and asset checks passed")
