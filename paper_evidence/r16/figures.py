"""Re-use the r14 paper cameras, field, Turbo bands, framing and typography."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from run import OUT, OLD, R14, SCRATCH, ROOT, run, save, digest

def main():
    work=SCRATCH/"figures"
    old=R14/"figures"
    recipe=OLD/"figure_check"
    for folder in ("captures","plots"):
        shutil.copytree(old/folder,work/folder,dirs_exist_ok=True)
    states=json.loads((old/"states.json").read_text(encoding="utf8"))
    for k in "CF":
        states[k]["site"]=str(SCRATCH/k/"site")
    save(work/"states.json",states)
    run("figures/capture",["node",recipe/"capture.mjs",work/"states.json",R14/"stages/site",R14/"D/site","unused",work/"captures","4"])
    run("figures/render",[sys.executable,recipe/"render_case_c.py",Path("C:/swv_r4_20261121/pv_baselines_corrected/C/surface.vtp"),
        next((SCRATCH/"C/site").rglob("exterior_surface.vtp")),work/"plots"])
    shutil.copy2(work/"captures/fig4.json",OUT/"figures/fig4_capture.json")
    shutil.copy2(work/"plots/fig6.json",OUT/"figures/fig6_render.json")
    checks={}
    for rel in ["captures/case_"+k+".png" for k in "CF"]+["plots/"+n+".png" for n in ("surface_b","detail_b")]:
        with Image.open(old/rel) as a0, Image.open(work/rel) as b0:
            a=a0.convert("RGB"); b=b0.convert("RGB")
            assert a.size==b.size
            changed=0
            for y in range(0,a.height,128):
                roi=(0,y,a.width,min(y+128,a.height))
                d=np.abs(np.array(a.crop(roi),dtype="int16")-np.array(b.crop(roi),dtype="int16"))
                changed+=int((d.max(axis=2)>16).sum())
            checks[rel]=dict(pixels=a.width*a.height,delta_gt16=changed,fraction=changed/(a.width*a.height))
    save(OUT/"figures/pixels.json",checks)
    run("figures/compose",[sys.executable,ROOT/"paper_evidence/web_slicing_figures_stages/r11/compose_figures.py",work])
    print_data=json.loads((work/"delivery/print_check.json").read_text(encoding="utf8"))["figures"]
    selected={}
    for num,name in [(4,"fig4_published_cases.png"),(6,"fig6_internal_faces.png")]:
        if num==4 and max(checks["captures/case_"+k+".png"]["fraction"] for k in "CF")<=.0001:
            continue
        # Fig. 6 also prints the polygon count in the panel heading.
        src=work/"delivery"/name
        dest=OUT/"figures"/name
        shutil.copy2(src,dest)
        selected[str(num)]=print_data[str(num)]
        assert selected[str(num)]["sha256"]==digest(dest)
    save(OUT/"figures/print_check.json",selected)

if __name__=="__main__":
    main()
