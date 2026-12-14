"""Summarize existing records. All triples are [median, minimum, maximum]."""
from pathlib import Path
import json,statistics as st
d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
raw=d/'raw'
man=read(d/'inputs.json')['cases']
def stats(items):
    z=list(items)
    assert len(z)==3
    return [st.median(z),min(z),max(z)]
def calc(k):
    def fetch(mode):
        rows=[]
        for i in range(1,4):
            file=raw/f'{k}_{mode}_{i}'
            rec=read(file.with_suffix('.json'))
            meta=read(file.with_suffix('.process.json'))
            assert meta['exit']==0
            row=rec if mode=='field' else rec['runs'][0]
            row['rss']=meta['peakSummedChromeWorkingSetBytes']
            if mode!='field':
                net=row['network']
                used=[r for r in net['rows'] if r['end']<=net['ms']]
                assert not net['spanning'] and not any(r['diskCache'] for r in used)
                assert sum(r['encoded'] for r in used)==net['encodedBytes']
                row['local']=sum(r['encoded'] for r in used if r['host']=='127.0.0.1')
                assert not row['errors']
            rows.append(row)
        return rows
    sim=fetch('sim')
    gl=fetch('glance')
    fields=fetch('field')
    assert len(set(x['browser'] for x in sim+gl+fields))==1
    assert all(x['verificationPassed'] and len(x['sectionSwitches'])==30 and
               not any(s['cached'] for s in x['sectionSwitches']) for x in sim)
    assert all(len(x['samples'])==4 and all(v['verified'] for v in x['samples'])
               and any(v['array']=='TotalDisplacement' and v['arrayFound'] for v in x['initial'].values()) for x in fields)
    assert all(x['firstImageMs']>0 and x['count']>=10000 for x in gl)
    assert all(any(r['path']=='/scene.vtkjs' and r['status']==200 and r['end']<=x['firstImageMs'] for r in x['network']['rows']) for x in gl)
    if k in 'ACD':
        old=read(d.parents[1]/f'comparison_paraview_glance/windows_r4/cases/{k}/sim2web_browser.json')['runs'][0]
        def positions(x):return [(v['axis'],v['value']) for v in x['sectionSwitches']]
        assert all(positions(x)==positions(old) for x in sim)
    def shared(rows):
        return dict(encodedBytes=stats(x['network']['encodedBytes'] for x in rows),
                    loopbackBytes=stats(x['local'] for x in rows),
                    firstMs=stats(x['network']['ms'] for x in rows),rssBytes=stats(x['rss'] for x in rows))
    g=man[k]['glance']
    s=man[k]['sim']
    return dict(browser=sim[0]['browser'],
        sim=dict(**shared(sim),sections=sum(s['sections'].values()),
                 modelBytes=stats(x['startupBytes'] for x in sim),
                 sliderMs=stats(x['sectionSwitchMedianMs'] for x in sim),
                 sliderUpperR4Ms=stats(x['upperMiddleR4Ms'] for x in sim),
                 fieldMs=stats(x['median_ms'] for x in fields),
                 heapStartupMiB=stats(x['heapAfterStartupMiB'] for x in sim),
                 heapSweepMiB=stats(x['heapAfterSweepMiB'] for x in sim),
                 actorChecks=sum(len(x['verification']) for x in sim)),
        glance=dict(**shared(gl),objects=g['objects'],slices=g['slices'],
                    requestFailures=[len(x['failedRequests']) for x in gl]))
out={k:calc(k) for k in 'ABCDF'}
(d/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
for k,v in out.items(): print(k,v['sim']['firstMs'],v['glance']['firstMs'],v['sim']['sliderMs'],v['sim']['fieldMs'])
