from bench import *
def command(name,args,**kw):
    run("checks/"+name,args,**kw)
def launch(name,*args):
    command(name,[sys.executable,OUT/(name+".py"),*args])
def suite():
    npm=shutil.which("npm.cmd")
    for what in ("test:viewer","test:workbench","build"):
        command(what.replace(":","_"),[npm,"run",what])
    for name,extra in [('python',[]),('realdata',['-m','realdata'])]:
        command(name,[sys.executable,'-m','pytest','-q',*extra],env={**os.environ,**({'SIM2WEB_REALDATA':'1'} if extra else {})})
def refresh():
    from sim2web.site import install_viewer
    sizes={}
    for k in NAMES:
        site=TEMP/k/'site'
        install_viewer(site)
        ref=hashes(BASE/k/'site')
        assert len(ref)>0 and hashes(site)==ref,k
        sizes[k]=dict(files=len(ref),differences=[],bytes=sum(f.stat().st_size for f in site.rglob('*') if f.is_file()))
    save(OUT/'packages.json',sizes)
if __name__=='__main__':
    while not (OUT/'runs/F/3/size.json').exists():
        time.sleep(5)
    for file in OUT.glob('runs/*/*/hashes.json'):assert not json.loads(file.read_text())['differences']
    launch("export")
    suite()
    refresh()
    for i in (1,2,3):
        for k in ['crankshaft_subdivide','plate_subdivide','crankshaft_corner','plate_corner']:
            measure(k,i)
    measure('5M',1)
    launch('web','after')
