"""Create SHA-256 manifests and verify the stage and capture evidence."""
from pathlib import Path
import subprocess,hashlib,sys,json,struct,zipfile
d=Path(__file__).resolve().parent
aux=Path(sys.argv[1])
wheel=Path(sys.argv[2])
source=Path('examples/flac3d_cavern_stages')
site=aux/'site'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def describe(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def save(name,m):(d/name).write_bytes((json.dumps(m,indent=2,ensure_ascii=False)+'\n').encode())
assert sha(wheel)=='81bb199140cd91fe6072c0154b22dfabe5ab69f1fb78fab254e78339a97c4dc5'
with zipfile.ZipFile(wheel) as z:
    for name in z.namelist():
        if name.startswith('sim2web/viewer_dist/') and not name.endswith('/'):
            assert (site/name.split('/',2)[2]).read_bytes()==z.read(name)
index=read(site/'model_cache/index.json')
assert index['generator']['version']=='0.2.2'
stages=[s['id'] for s in index['stages']]
assert stages==['I-1','I-3','II-2','III-3','IV-2']
inputs=['sim2web.yaml']+['input/'+s+'.vtu' for s in stages]
inputs={i:describe(aux/i) for i in inputs}
for key,item in inputs.items():
    assert sha(source/key)==item['sha256']
    committed=subprocess.check_output(['git','show','a3793e895b6861c294df0529c59687b72798fcbd:'+(source/key).as_posix()])
    if key.endswith('.vtu'):
        assert ('oid sha256:'+item['sha256']).encode() in committed.splitlines()
        assert ('size '+str(item['bytes'])).encode() in committed.splitlines()
    else:
        assert (source/key).read_bytes()==committed
public={p.relative_to(site).as_posix():describe(p) for p in sorted(site.rglob('*')) if p.is_file() and 'validation' not in p.relative_to(site).parts}
manifest=''.join(f"{public[key]['sha256']}  {key}\n" for key in sorted(public))
(d/'site.sha256').write_bytes(manifest.encode())
vtp=[p for p in public if p.endswith('.vtp')]
counts={}
for stage in index['stages']:
    items=[*stage['layers'],*(s for axis in stage['sections'].values() for s in axis)]
    for entry in items:
        assert public[entry['file']]['sha256']==entry['sha256']
    counts[stage['id']]=len(items)
assert sum(counts.values())==len(vtp)
valid=site/'validation'
checks=read(valid/'validation_summary.json')
assert not checks['failures'] and list(checks['stages'])==stages
for k,result in checks['stages'].items():
    assert not result['failures'] and not result['exact_mismatches'] and result['files']==counts[k]
(d/'validation_summary.json').write_bytes((valid/'validation_summary.json').read_bytes().replace(b'\r\n',b'\n'))
shots={}
for key in ['min','max']:
    f=d/f'r20_fig2_locate_{key}.png'
    w,h=struct.unpack('>II',f.read_bytes()[16:24])
    assert (w,h)==tuple(i*2 for i in read(d/'capture.json')['viewport'].values())
    shots[key]=dict(**describe(f),width=w,height=h)
report=dict(wheel=describe(wheel),inputs=inputs,build=read(aux/'build.json'),validation=read(aux/'validate.json'),
    siteBytes=sum(a['bytes'] for a in public.values()),siteFiles=len(public),vtpByStage=counts,
    siteManifest=describe(d/'site.sha256'),index=public['model_cache/index.json'],
    buildReport=public['model_cache/build_report.json'],validationFiles={p.name:describe(p) for p in valid.iterdir() if p.is_file()},
    captures=shots)
assert report['build']['exit']==report['validation']['exit']==0
save('package_checks.json',report)
print(len(vtp),report['siteManifest'],shots)
