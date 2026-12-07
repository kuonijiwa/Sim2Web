"""Repeat r11 cameras and compare against archived uncomposed evidence images."""
import json,shutil,sys,threading,subprocess,time,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import HERE,ROOT,TEMP,case
from sim2web.workbench import make_server
from sim2web.inspect import inspect_vtu
recipe=Path(__file__).parent
rehearse="--rehearse" in sys.argv
out=TEMP/"capture_preflight" if rehearse else recipe
out.mkdir(exist_ok=True)
suite=ROOT/"paper_evidence/web_slicing_figures_stages/r11"
old=Path("C:/swv_r11_20261123")
work=TEMP/("figure_protocol_check" if rehearse else "figures");work.mkdir(exist_ok=True)
for key in ["captures","plots"]:
    shutil.copytree(old/key,work/key,dirs_exist_ok=True)
states=json.loads(Path("C:/swv_r7_20261121/view_states_local.json").read_text(encoding="utf-8-sig"))
for k in "ABCDEF":states[k]["site"]=str(TEMP/k/"site")
(work/"states.json").write_text(json.dumps(states),encoding="utf8")
cfg,src=case("D")
values=cfg.to_dict()
values["input"]["stages"][0]["file"]=str(src)
values["output"]["dir"]="site"
project=TEMP/"D"
if rehearse:
    project=work/"project"
    project.mkdir(exist_ok=True)
    temporary_site=project/"site"
    shutil.copytree(cfg.output_dir,temporary_site,dirs_exist_ok=True)
    cfg.output.dir=str(temporary_site)
(project/"case.yaml").write_text(yaml.safe_dump(values,sort_keys=False),encoding="utf8")
dest=cfg.output_dir/"validation";dest.mkdir(exist_ok=True)
record=HERE/("geometry_reference/D/1/validate/validation_summary.json" if rehearse else "timings/D/3/validate/validation_summary.json")
shutil.copy2(record,dest/"validation_summary.json")
srv=make_server(project,port=0);srv.RequestHandlerClass.project.inspection=inspect_vtu(src)
thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
def run(args,tag):
    start=time.perf_counter()
    with (out/(tag+".log")).open("w",encoding="utf8") as f:
        proc=subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT)
    (out/(tag+"_command.json")).write_text(json.dumps(dict(argv=list(map(str,args)),seconds=time.perf_counter()-start,exit_code=proc.returncode),indent=2),encoding="utf8")
    proc.check_returncode()
try:
    args=["node",str(recipe/"capture.mjs"),work/"states.json",TEMP/"stages/site",cfg.output_dir,
          f"http://127.0.0.1:{srv.server_port}",work/"captures","24"]
    run(args,"capture")
finally:
    srv.shutdown();srv.server_close()
base=Path("C:/swv_r4_20261121/pv_baselines_corrected/C/surface.vtp")
surf=next((TEMP/"C/site/model_cache").rglob("exterior_surface.vtp"))
run([sys.executable,recipe/"render_case_c.py",base,surf,work/"plots"],"render_c")
for file,name in [(work/"captures/fig2.json","Fig3_capture.json"),(work/"captures/fig4.json","Fig4_capture.json"),(work/"plots/fig6.json","Fig6_render.json")]:
    shutil.copy2(file,out/name)
stats={}
for folder,names in [("captures",["steps","diagnostics","pit",*["case_"+k for k in "ABCDEF"]]),("plots",["surface_a","surface_b","detail_a","detail_b"])]:
    for name in names:
        a=Image.open(old/folder/(name+".png")).convert("RGB")
        b=Image.open(work/folder/(name+".png")).convert("RGB")
        if a.size!=b.size:stats[name]={"old_size":a.size,"new_size":b.size};continue
        # Stripe processing bounds temporary allocations for print-resolution images.
        total=a.width*a.height; different=visible=0
        for y in range(0,a.height,128):
            roi=(0,y,a.width,min(y+128,a.height));x=np.asarray(a.crop(roi),dtype="i2");v=np.asarray(b.crop(roi),dtype="i2")
            d=np.abs(x-v).max(axis=2);different+=int((d!=0).sum());visible+=int((d>16).sum())
        stats[name]={"pixels":total,"different":different,"delta_gt16":visible,"fraction_gt16":visible/total}
(out/"comparison.json").write_text(json.dumps(stats,indent=2),encoding="utf8")
run([sys.executable,suite/"compose_figures.py",work],"compose")
for i,name,final in [(2,"fig2_workbench.png","Fig3_workbench.png"),(6,"fig6_internal_faces.png","Fig6_internal_faces.png")]:
    shutil.copy2(work/"delivery"/name,out/final)
if any(stats["case_"+k].get("fraction_gt16",1)>.0001 for k in "ABCDEF"):
    shutil.copy2(work/"delivery/fig4_published_cases.png",out/"Fig4_published_cases.png")

loaded=json.loads((work/"delivery/print_check.json").read_text(encoding="utf8"))["figures"]
proof={}
for original, dest in [(2,3),(4,4),(6,6)]:
    file=next(out.glob(f"Fig{dest}_*.png"),None)
    if file:
        details=dict(loaded[str(original)],file=file.name,layout_source=f"r11 Fig{original}")
        assert details["sha256"]==hashlib.sha256(file.read_bytes()).hexdigest()
        proof[f"Fig{dest}"]=details
(out/"print_check.json").write_text(json.dumps(proof,indent=2,ensure_ascii=False)+"\n",encoding="utf8")

for png in out.glob("Fig*.png"):
    with Image.open(png) as image:
        image.convert("RGB").save(png.with_suffix(".tif"),compression="tiff_lzw",dpi=(600,600))
