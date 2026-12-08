"""Prepare the release candidate after the four local suites and T1 succeed."""
import sys
import time
from pathlib import Path
import shutil
from run import run,OUT,ROOT,SCRATCH,save
import json

def read(p):
    return json.loads(p.read_text(encoding="utf-8"))
if __name__=="__main__":
    while not (OUT/"tests/realdata.json").exists():
        time.sleep(10)
    for suite in ["python_final","T1_face_pairs","realdata","viewer","workbench"]:
        assert read(OUT/"tests"/(suite+".json"))["exit_code"]==0,suite
    assert "8 passed" in (OUT/"tests/realdata.log").read_text(encoding="utf-8")
    for file,old,new in [
        ("src/sim2web/_version.py",'"0.2.1"','"0.2.2"'),
        ("package.json",'"version": "0.2.1"','"version": "0.2.2"'),
        ("package-lock.json",'"version": "0.2.1"','"version": "0.2.2"'),
        ("CITATION.cff","version: 0.2.1","version: 0.2.2"),
        ("CHANGELOG.md","## 0.2.1","## 0.2.2\n\n- Add sampled contact coverage for faster publication of fractured block models.\n  Full projected coverage remains the default. Both modes enforce the same\n  exclusive contact gap. Sampled coverage can omit partially exposed faces.\n- Enable sampled coverage for the two 3DEC slope examples and record the chosen\n  mode in each stage of the build report.\n\n## 0.2.1")]:
        p=ROOT/file
        s=p.read_text(encoding="utf8")
        assert old in s,file
        p.write_text(s.replace(old,new),encoding="utf8",newline="\n")
    run("package/frontend",["cmd.exe","/d","/c","npm run build"])
    run("package/wheel",[sys.executable,"-m","pip","wheel",".","--no-deps","--no-build-isolation","-w",str(SCRATCH/"release")])
    wheel=next((SCRATCH/"release").glob("sim2web-0.2.2-*.whl"))
    run("package/install",[sys.executable,"-m","pip","install","--no-deps","--target",str(SCRATCH/"install"),str(wheel)])
    import os
    env=dict(os.environ)
    env["PYTHONPATH"]=str(SCRATCH/"install")+os.pathsep+env["PYTHONPATH"]
    run("package/version",[sys.executable,"-c","import sim2web;print(sim2web.__file__,sim2web.__version__);assert sim2web.__version__=='0.2.2'"],env)
    run("package/compare",[sys.executable,str(OUT/"run.py"),"compare"],env)
