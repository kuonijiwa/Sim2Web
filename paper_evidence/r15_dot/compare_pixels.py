#!/usr/bin/env python3
"""Compare RGB captures over the predeclared central viewport, no alignment."""
from itertools import combinations
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
out=Path(sys.argv[1])
records=[json.loads(x) for x in (out/'browser_runs.jsonl').read_text().splitlines()]
comparison=[]
for a,b in combinations(records,2):
    if a['case'] != b['case'] or not (a['screenshot'] and b['screenshot']):
        continue
    if a['browser'] != b['browser'] and a['run'] != b['run']:
        continue
    with Image.open(out/a['screenshot']) as ai, Image.open(out/b['screenshot']) as bi:
        assert ai.size==bi.size==(1600,900)
        w,h=ai.size
        box=(round(.28*w),round(.05*h),round(.80*w),round(.95*h))
        aa=np.asarray(ai.convert('RGB').crop(box),dtype=np.int16)
        bb=np.asarray(bi.convert('RGB').crop(box),dtype=np.int16)
    difference=np.abs(aa-bb)
    peak=np.max(difference,axis=2)
    comparison.append({'case':a['case'],'images':[a['screenshot'],b['screenshot']],
                  'crossBrowser':a['browser']!=b['browser'],'cropLTRB':box,'pixels':int(peak.size),
                  'differentRGBFraction':float(np.mean(peak>0)),
                  'channelDifferenceGreaterThan10Fraction':float(np.mean(peak>10)),
                  'meanAbsoluteChannelDifference':float(difference.mean())})
(out/'pixel_comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
