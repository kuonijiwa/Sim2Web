"""Shared paths. Set R14_SCRATCH and R13_ARCHIVE to equivalent local locations."""
import csv
import json
import os
from pathlib import Path
from sim2web.config import load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TEMP = Path(os.environ.get("R14_SCRATCH", "F:/sim2web_r14_measurements"))
ARCHIVE = Path(os.environ.get("R13_ARCHIVE", "C:/swv_r4_20261121"))
NAMES = dict(zip("ABCDEF", ["flac3d_cavern_iv2", "flac3d_slope_exac23", "3dec_slope", "flac3d_pit_case4", "ogs_slope", "3dec_slope_case_f"]))
STAGED_A = ["A_"+s for s in ("I-1","I-3","II-2","III-3","IV-2")]
def case(key):
    if key in STAGED_A:
        cfg=load_config(ROOT/"examples/flac3d_cavern_stages/sim2web.yaml")
        cfg.input.stages=[s for s in cfg.input.stages if s.name==key[2:]]
        cfg.output.dir=str(TEMP/key/"site")
        return cfg,Path(cfg.resolved_stages()[0].file)
    path = ROOT / "examples" / NAMES[key] / "sim2web.yaml" if key in NAMES else ARCHIVE / {"G":"abaqus/crankshaft.yaml","H":"moose/case.yaml","G_plate":"abaqus/plate.yaml"}[key]
    cfg = load_config(path)
    cfg.output.dir = str(TEMP / key / "site")
    return cfg, Path(cfg.resolved_stages()[0].file)
def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf8")
def table(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
