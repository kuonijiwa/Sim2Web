from pathlib import Path
from PIL import Image
import numpy as np
import json
out=Path(__file__).parent
import subprocess,time
exe={"Chrome":"C:/Program Files/Google/Chrome/Application/chrome.exe","Edge":"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe","Firefox":"C:/swv_run_20261121/playwright_browsers/firefox-1466/firefox/firefox.exe"}
for k in "AC":
    for e,program in exe.items():
        path=out/(k+"_"+e+".json")
        if not path.exists():continue
        runs=json.loads(path.read_text());ok=sum(not r.get("error") for r in runs)
        if not (0<ok<3):continue
        (out/(k+"_"+e+"_original_attempts.json")).write_text(json.dumps(runs,indent=2),encoding="utf8")
        for i in range(1,4):
            key=k+"_retry"+str(i)
            cmd=["node",str(out/"measure.mjs"),key,e,program,"F:/sim2web_r13_measurements/"+k+"/site","retry"]
            now=time.perf_counter();p=subprocess.run(cmd)
            with (out/"commands.jsonl").open("a",encoding="utf8") as log:
                print(json.dumps(dict(command=cmd,exit_code=p.returncode,wall_seconds=time.perf_counter()-now)),file=log)
            for r in json.loads((out/(key+"_"+e+".json")).read_text()):
                r["run"]=len(runs)+1;r["key"]=k;r["recovery"]=True;runs.append(r)
                if not r.get("error"):ok+=1
            path.write_text(json.dumps(runs,indent=2),encoding="utf8")
            if ok>=3:break
rows=[]
for k in ("A","C"):
    base=out/(k+"_Chrome_initial.png")
    for e in ("Chrome","Edge","Firefox"):
        path=out/(k+"_"+e+"_initial.png")
        if not path.exists() or not base.exists():continue
        a=np.asarray(Image.open(base).convert("RGB")).astype(int)
        b=np.asarray(Image.open(path).convert("RGB")).astype(int)
        d=abs(a-b).max(axis=2)
        ref=json.loads((out/(k+"_Chrome.json")).read_text())[0]
        other=json.loads((out/(k+"_"+e+".json")).read_text())[0]
        boxes=[ref["canvas"],other["canvas"]]
        x0,y0=[int(np.ceil(max(c[axis] for c in boxes))) for axis in ("x","y")]
        x1,y1=[int(np.floor(min(c[a]+c[size] for c in boxes))) for a,size in (("x","width"),("y","height"))]
        roi=d[y0:y1,x0:x1]
        # Common central crop excludes the control rail, orientation widget and legend.
        h,w=d.shape
        yc=slice(int(.05*h),int(.95*h));xc=slice(int(.28*w),int(.8*w))
        foreground=np.minimum(a[yc,xc],b[yc,xc]).min(axis=2)<240
        assert foreground.any()
        delta=d[yc,xc][foreground]
        rows.append(dict(central_crop_fraction_xyxy=[.28,.05,.8,.95],central_foreground_pixels=int(foreground.sum()),central_foreground_difference=float((delta>0).mean()),central_foreground_over8=float((delta>8).mean()),canvas_pixel_difference=float((roi>0).mean()),canvas_over_8_levels=float((roi>8).mean()),same_initial_actor_metadata=ref["initial_actors"]==other["initial_actors"],field_matches_index=other["initial_field_matches"],case=k,browser=e,image_size=list(a.shape[:2]),different_rgb_fraction=float((d>0).mean()),over_8_levels_fraction=float((d>8).mean()),over_32_levels_fraction=float((d>32).mean())))
(out/"pixels.json").write_text(json.dumps(rows,indent=2),encoding="utf8")
