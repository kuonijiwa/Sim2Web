from sequence import *
if __name__=='__main__':
    before=OUT/'layout_check'
    before.mkdir(exist_ok=True)
    for f in (OUT/'web').iterdir():
        if f.name.startswith("A_before"):continue
        if (before/f.name).exists():raise FileExistsError(f)
        f.rename(before/f.name)
    for k in ('test_viewer','build'):
        for ext in ('.json','.log'):shutil.copyfile(OUT/'checks'/(k+ext),before/(k+ext))
    npm=shutil.which("npm.cmd")
    command("test_viewer",[npm,"run","test:viewer"])
    command("build",[npm,"run","build"])
    refresh()
    for k in ['crankshaft_subdivide','plate_subdivide','crankshaft_corner','plate_corner','5M']:
        from sim2web.site import install_viewer
        site=TEMP/k/'site'
        old=hashes(site)
        install_viewer(site)
        assert hashes(site)==old
        save(OUT/'runs'/k/'final.json',dict(bytes=sum(f.stat().st_size for f in site.rglob('*') if f.is_file()),vtp=len(old)))
    launch("finish")
