"""Regroup existing action inventories. No configuration or measurement changes."""
from pathlib import Path
import json
d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
hist=read(d.parent/'r17/historical.json')['actions']
out={}
def category(action):
    if action.startswith('Set sections.') or action=='Set viewer.default_axis':return 'sections'
    if action in ('Run build','Run full validate','Set title','Set description','Set viewer.subtitle','Set input.stages[0].name'):return 'export'
    return 'basic'
for k,expected in zip('ABCDF',[25,17,21,23,18]):
    detail=f'r16/actions/{k}.json' if k in 'CF' else f'r14/comparison/{k}_sim_actions_detail.json'
    x=read(d.parent/detail)
    assert x['actions']==['Open VTU in inspect','Save draft',*['Set '+s['setting'] for s in x['settings']],'Run build','Run full validate']
    groups={g:[a for a in x['actions'] if category(a)==g] for g in ['basic','sections','export']}
    counts={g:len(v) for g,v in groups.items()}
    counts['total']=sum(counts.values())
    assert counts['total']==expected
    counts13=len(read(d.parent/f'r13/T6_comparison/{k}_sim_actions_detail.json')['actions'])
    pv={name:hist[k]['default'][name] for name in counts}
    out[k]=dict(source=detail,groups=groups,sim=counts,pv=pv,r13=counts13)
    print(k,counts,pv)
(d/'effort.json').write_text(json.dumps(out,indent=2)+'\n')
