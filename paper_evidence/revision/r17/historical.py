from bench import *
import statistics as st, re
def data(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
rev=OUT.parent
t6=rev/'r13/T6_comparison'
t9=rev/'r13/T9_scale'
pv={}
for k in 'ABCDF':
    src=data(t6/(k+'_pv_actions.json'))
    result=dict(faces=src['surface_faces'])
    for mode in ('default','corrected'):
        ops=src[mode]
        s=sum(bool(re.match('^[xyz]=',x)) for x in ops)
        r=sum(x in ['Apply Programmable Filter','Set permutation script'] for x in ops)
        assert ops[-2:]==['Export scene','Choose Glance template']
        result[mode]=dict(basic=len(ops)-s-r-2,sections=s,export=2,order=r,total=len(ops),seconds=[data(t6/f'{k}_{mode}_{j}.json')['seconds_open_to_html'] for j in (1,2,3)])
    pv[k]=result
old={}
for k in 'AC':
    for net in ('LAN','4G'):
        runs=[data(rev/'r14/web'/f'{k}_W_{net}_{j}.json')['cold'] for j in (1,2,3)]
        old[k+net]=dict(counts=list(map(len,runs)),first=[r['first']['ms'] for trial in runs for r in trial],bytes=[r['transferAtFirst']['httpBytes'] for trial in runs for r in trial])
old5=[data(t9/f'5M_{j}_build.json') for j in (1,2,3)]
def count(files):
    result={}
    for f in files:
        lines=f.read_text(encoding='utf8').splitlines()
        result[f.relative_to(ROOT).as_posix()]=[len(lines),sum(bool(x.strip()) for x in lines)]
    return dict(files=result,total=len(result),physical=sum(v[0] for v in result.values()),nonblank=sum(v[1] for v in result.values()))
counts={x:count(sorted(p for p in (ROOT/x).rglob('*') if p.suffix in exts)) for x,exts in [('src/sim2web',{'.py'}),('viewer/src',{'.js','.vue'}),('workbench/src',{'.js','.vue'})]}
script=(t6/'pv_workflow.py').read_text().splitlines()
kept=[]
skip=False
for l in script:
    if l.startswith('if mode in ("check"'):skip=True
    if l.startswith('vector='):skip=False
    if skip or l.startswith(('ops=','def op(','def write(','    ops.', '    (dest/name)', 'ops.', 'op(', 'start=', 't=', 'reorder_seconds=', 'elapsed=', '    op(', '        ops.')):continue
    if l.startswith('html='):break
    kept.append(l)
example=OUT/'pv_loop.py'
example.write_text(chr(10).join(kept)+chr(10),encoding='utf8')
compile(example.read_text(),str(example),'exec')
save(OUT/'historical.json',dict(actions=pv,loop_lines=len(kept),old_web=old,scale=dict(seconds=[x['seconds'] for x in old5],peak=[x['peak_child_working_set'] for x in old5],first=[data(t9/f'5M_{j}_Chrome.json')[0]['first_ms'] for j in (1,2,3)]),counts=counts))
