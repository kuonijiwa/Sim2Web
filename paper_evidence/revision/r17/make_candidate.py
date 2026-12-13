from bench import *
import zipfile
import tempfile
fresh=Path(tempfile.mkdtemp(prefix='package-',dir=TEMP))
dist=TEMP/'candidate'
for name in ['pyproject.toml','README.md','LICENSE','DATA_LICENSE.md']:shutil.copy2(ROOT/name,fresh/name)
shutil.copytree(ROOT/'src/sim2web',fresh/'src/sim2web',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
before=next((BASE/'release').glob("sim2web-0.2.2-*.whl"))
assert sha(before)=="9019bdc2837b57a132cbe56d9251adbbabeba8b33f51e9b7e91f8216ce5d75e8"
run('checks/wheel',[sys.executable,'-m','pip','wheel',fresh,'--no-deps','--no-build-isolation','-w',dist])
file=dist/before.name
install=fresh/'installed'
run('checks/install',[sys.executable,'-m','pip','install','--no-deps','--upgrade','--target',install,file])
run('checks/import_wheel',[sys.executable,'-c',"import sim2web;print(sim2web.__file__,sim2web.__version__)"],env={**os.environ,'PYTHONPATH':str(install)+os.pathsep+os.environ["PYTHONPATH"]})
with zipfile.ZipFile(file) as z:
    assert z.testzip() is None
    for k in NAMES:
        site=TEMP/k/'site'
        observed={n.split('/',2)[-1] for n in z.namelist() if n.startswith('sim2web/viewer_dist/')}
        assert observed=={'index.html'}|{f.relative_to(site).as_posix() for f in (site/'assets').rglob('*') if f.is_file()}
    for n in z.namelist():
        if n.startswith("sim2web/"):
            assert z.read(n)==(ROOT/'src'/n).read_bytes(),n
    for k in NAMES:
        for n in z.namelist():
            if n.startswith('sim2web/viewer_dist/'):
                assert z.read(n)==(TEMP/k/'site'/n.split('/',2)[-1]).read_bytes()
save(OUT/'wheel.json',dict(baseline=sha(before),candidate=sha(file),name=file.name,bytes=file.stat().st_size,installed=install,source_and_viewer_identical=True))
