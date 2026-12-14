"""Verify the published trees and the complete scene inside each HTML. Run between timing batches."""
from runner import d,r4,r13,r17
import base64,hashlib,json,zipfile
read=lambda p: json.loads(p.read_text(encoding='utf-8'))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):
    return dict(bytes=p.stat().st_size,sha256=digest(p))
def check_html(html,scene,template):
    # Only normalize CRLF of the surrounding HTML, never the payload.
    with html.open('rb') as f,scene.open('rb') as v:
        prefix=f.read(template.stat().st_size+100000)
        off=prefix.index(b'var contentToLoad = "')+len(b'var contentToLoad = "')
        f.seek(off)
        while part:=v.read(3*1024**2):
            b=base64.b64encode(part)
            assert f.read(len(b))==b
        tail=f.read()
        assert tail.startswith(b'";') and b'Glance.importBase64Dataset("scene.vtkjs"' in tail
        outer=prefix[:off].rsplit(b'<script>',1)[0]+tail.split(b'</script>',1)[1].lstrip(b'\r\n')
        clean=lambda s:s.replace(b'\r\n',b'\n').strip()
        assert clean(outer)==clean(template.read_bytes())
        return off

def verify(k):
    site=r17/k/'site'
    ref=d.parent/f'r17/runs/{k}/3/hashes.json'
    record=read(ref)
    tree={f.relative_to(site).as_posix():f for f in site.rglob('*') if f.is_file()}
    hashes={name:digest(f) for name,f in tree.items() if name.endswith('.vtp')}
    assert hashes==record['sha256']
    size=sum(f.stat().st_size for f in tree.values())
    assert size==read(d.parent/'r17/packages.json')[k]['bytes']
    index=read(site/'model_cache/index.json')
    assert index['generator']['version']=='0.2.2'
    assets={name:info(f) for name,f in tree.items() if not name.endswith('.vtp')}
    with zipfile.ZipFile(wheel) as z:
        for name in z.namelist():
            if name.startswith('sim2web/viewer_dist/') and not name.endswith('/'):
                assert tree[name.split('/',2)[2]].read_bytes()==z.read(name)
    sim=dict(bytes=size,vtpCompared=len(hashes),mismatches=0,hashList=ref.as_posix(),otherFiles=assets,
             version=index['generator']['version'],sections={a:len(v) for a,v in index['stages'][0]['sections'].items()},
             defaultField=index['viewer']['default_field'],measuredField='TotalDisplacement')
    folder=r13/k/'default'
    scene=folder/'scene.vtkjs'
    html=folder/'scene.html'
    r=read(d.parent/f'r13/T6_comparison/{k}_default_3.json')
    assert html.stat().st_size==r['html_bytes']
    with zipfile.ZipFile(scene) as z:
        manifest=json.loads(z.read('index.json'))
    actors=manifest['scene']
    slices=sum(a['name'].startswith('Slice') for a in actors)
    assert len(actors)==slices+1==r['actors']
    assert all(a['mapper']['colorByArrayName']=='Displacement_Magnitude' for a in actors)
    glance=dict(html=info(html),vtkjs=info(scene),objects=len(actors),slices=slices,
                camera=manifest.get('camera'),color='Displacement_Magnitude',
                base64Offset=check_html(html,scene,template),embeddedMatches=True,templateMatches=True)
    print(k,len(hashes),size,slices,len(actors),flush=True)
    return dict(sim=sim,glance=glance)
wheel=r17/'candidate/sim2web-0.2.2-py3-none-any.whl'
template=r4/'Glance_Kitware.html'
assert digest(wheel)=='81bb199140cd91fe6072c0154b22dfabe5ab69f1fb78fab254e78339a97c4dc5'
result=dict(wheel=info(wheel),template=info(template),cases={k:verify(k) for k in 'ABCDF'})
(d/'inputs.json').write_text(json.dumps(result,indent=2)+'\n')
