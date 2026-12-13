"""Check record completeness, separately from scientific pass/fail. Never change experimental outcomes."""
import csv,json,sys
from pathlib import Path
root=Path(__file__).parent
missing=[]
def read(p):
    f=root/p
    if not f.is_file() or not f.stat().st_size:
        missing.append(p);return None
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.suffix==".json" else f
def rows(p):
    f=read(p)
    if f is None:return []
    with f.open(encoding="utf-8-sig") as h:return list(csv.DictReader(h))
keys=[*list("ABCDEFGH"),"G_plate",*["A_"+v for v in ("I-1","I-3","II-2","III-3","IV-2")]]
source=[];casts=[]
for k in keys:
    read(f"T0_precision/{k}_source.json")
    source+=rows(f"T0_precision/{k}.csv");casts+=rows(f"T0_precision/serialization_{k}.csv")
    read(f"T2_zero_stress/{k}.json")
for p in ("T1_contacts/C.json","T1_contacts/F.json","T1_contacts/D.json","T1_contacts/D_missing_face.json","T4_order/singleton.json","T4_order/builds.json","T5_sections/jump.json","T5_sections/abaqus.json","T6_comparison/TABLE_2.md","REPORT_r13.md"):read(p)
timings=[]
for k in "ACDBF":
    for action in ("default","corrected","build","validate","sample"):
        for trial in (1,2,3):
            r=read(f"T6_comparison/{k}_{action}_{trial}.json")
            if r:timings.append(r)
    read(f"T6_comparison/{k}_published_principal.json")
counts=dict(geometry_fixtures=len(rows("T1_contacts/synthetic.csv")),interpolation_combinations=len(rows("T5_sections/refinement.csv")),unit_combinations=len(rows("T3_units/matrix.csv")),timing_records=len(timings),successful_timing_records=sum(r["exit_code"]==0 for r in timings),source_values=sum(int(r["values"]) for r in source),source_bit_mismatches=sum(int(r["bit_mismatches"]) for r in source),serialization_values=sum(int(r["values"]) for r in casts),serialization_bit_mismatches=sum(int(r["bit_mismatches"]) for r in casts))
if "--final" in sys.argv:
    for k in "AC":
        for e in ("Chrome","Edge","Firefox"):
            r=read(f"T7_browsers/{k}_{e}.json")
            if r:
                if sum(not row.get("error") and bool(row.get("switches")) for row in r)<3:missing.append(k+" "+e+" triplicate")
                if any(not row.get("error") for row in r):read(f"T7_browsers/{k}_{e}_initial.png")
    for k in ("5M","10M"):
        read(f"T9_scale/{k}_source.json")
        for i in (1,2,3):
            r=read(f"T9_scale/{k}_{i}_build.json")
            if r and r["exit_code"]==0:
                for a in ("validate","sample","browser"):read(f"T9_scale/{k}_{i}_{a}.json")
    if "最终汇总" not in (root/"REPORT_r13.md").read_text(encoding="utf8"):missing.append("final report heading")
    for p in ("T9_scale/float32_norm.json","T9_scale/5M_norm.json","T9_scale/10M_diagnostic.json","T7_browsers/pixels.json","T8_network/environment.json","T10_extrema/C_Chrome.json","T10_extrema/full_range.png","T10_extrema/percentiles_probe.png"):read(p)
record=dict(missing=missing,counts=counts)
(root/("audit_final.json" if "--final" in sys.argv else "audit_group1.json")).write_text(json.dumps(record,indent=2)+"\n",encoding="utf8")
print(json.dumps(record));sys.exit(bool(missing))
