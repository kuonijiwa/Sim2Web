"""Emit traceable numeric summaries after triplicate builds have completed."""
import csv,json,statistics
from pathlib import Path
from common import HERE,TEMP,ROOT,save,table
from tables import read,trials

def collect():
    rows=[];validations=[]; volume_results=[]
    keys=[*list("ABCDEFGH"),"G_plate","stages"]
    for k in keys:
        d=HERE/"timings"/k/"1/validate/validation_summary.json"
        v=read(d); assert not v["failures"], (k,v["failures"])
        for stage,s in v["stages"].items():
            assert s["relative_error_budget"]["limit"]==5e-5
            for field,error in s.get("max_interp_abs_error",{}).items():
                if k in list("ABCDEF") and field in ("X_Disp","Y_Disp","Z_Disp","TotalDisplacement"):
                    volume_results.append(dict(case=k,stage=stage,field=field,volume_max_abs_m=error,probe_disagreements=s["probe_disagreements"],vertices_on_discontinuities=s["vertices_on_discontinuities"]))
            validations.append(dict(case=k,stage=stage,exact_arrays=s["exact_arrays"],tuple_count=s["exact_tuples"],mismatches=s["exact_mismatches"],files=s["files"],field_edge_probes=s.get("edge_probe_points",0),volume_probes=s.get("volume_only_probe_points",0),unlocated_volume=s["unlocated_section_points"]))
            for cat,fields in s["relative_error_budget"]["fields"].items():
                for field,x in fields.items():
                    rows.append(dict(case=k,stage=stage,category=cat,field=field,**x))
    table(HERE/"budgets.csv",rows);table(HERE/"validation_counts.csv",validations)
    maxima=[]
    for category,field in sorted({(x["category"],x["field"]) for x in rows}):
        peak=max((r for r in rows if (r["category"],r["field"])==(category,field)),key=lambda r:r["relative_error"])
        maxima.append(peak)
    table(HERE/"field_maxima.csv",maxima)
    old=Path("F:/sim2web_r14_reference/paper_evidence/r13")
    before=read(old/"T9_scale/5M_3_validate.json")
    after=read(HERE/"scale_final/5M/1/validate/validation_summary.json")
    totals=dict(applies_to="A–H, additional G plate and five-stage package",source_aligned_tuples=sum(x["tuple_count"] for x in validations),exact_mismatches=sum(x["mismatches"] for x in validations),max_ratio={c:max(x["relative_error"] for x in rows if x["category"]==c) for c in set(x["category"] for x in rows)},budget_limit=5e-5,above_original_1e_minus_5=[dict(case=x["case"],stage=x["stage"],field=x["field"],ratio=x["relative_error"]) for x in rows if x["relative_error"]>1e-5],max_section_displacement_error=max(x["max_abs_error"] for x in rows if x["category"]=="section_interpolation" and x["field"] in ("X_Disp","Y_Disp","Z_Disp","TotalDisplacement") and x["case"] in "ABCDEF"),five_million=dict(before_exit=before["exit_code"],after_failures=after["failures"]))
    table(HERE/"volume_probe.csv",volume_results)
    totals["max_volume_probe_displacement_error"]=max(volume_results,key=lambda r:r["volume_max_abs_m"])
    save(HERE/"precision_summary.json",totals)
    web=HERE/"web"
    br=[]
    for k in "ACD":
        v=read(web/(k+"_browser.json"))
        br.append(dict(case=k,runs=len(v["runs"]),checks=sum(len(q["verification"]) for q in v["runs"]),failed=sum(not (z["matchesIndex"] and z["dataWithinIndexedRange"]) for q in v["runs"] for z in q["verification"]),page_errors=sum(len(q["errors"]) for q in v["runs"]),first_ms=[q["navigationToFirstImageMs"] for q in v["runs"]]))
    save(web/"render_checks.json",br)
    checks=[]
    for k in "AB":
        data=read(web/(k+"_sensitivity.json"));base=data["baseline"]
        checks.append(dict(case=k,combinations=len(data["rows"]),same=sum(r["jaccard_vs_baseline"]==1. and r["boundary_faces"]==base["boundary_faces"] and abs(r["boundary_area"]-base["boundary_area"])<1e-7 for r in data["rows"]),faces=base["boundary_faces"],area=base["boundary_area"]))
    save(web/"sensitivity_counts.json",checks)
    rows=[]
    for k in "CF":
        idx=read(TEMP/k/"generic/model_cache/index.json")["stages"][0]
        gen=next(l for l in idx["layers"] if l["id"]=="exterior")
        pub=next(l for l in trials(k,"build")[0]["stages"][0]["layers"] if l["id"]=="exterior")
        rows.append(dict(case=k,source_bytes=idx["source"]["bytes"],generic_faces=gen["cells"],generic_bytes=gen["bytes"],generic_percent=100*gen["bytes"]/idx["source"]["bytes"],published_faces=pub["cells"],published_bytes=pub["bytes"],published_percent=100*pub["bytes"]/idx["source"]["bytes"]))
    table(HERE/"block_products.csv",rows)
    rows=[];v=read(HERE/"timings/stages/1/build_report.json")
    for s in v["stages"]:
        row=dict(stage=s["stage"],faces=s["excavation_boundary"]["faces"],area=s["excavation_boundary"]["area"],sections=s["section_count"])
        for net in ("LAN","4G"):
            runs=read(web/("stages_"+net+".json"))["runs"]
            for way in ("forward","backward"):
                selected=[it for r in runs for it in r["switches"] if it["to"]==s["stage"] and it["direction"]==way]
                for field in ("latencyMs","encodedHttpBytes"):
                    values=[it[field] for it in selected]
                    if values:
                        row[f"{net}_{way}_{field}"]=statistics.median(values)
                        row[f"{net}_{way}_{field}_range"]=[min(values),max(values)]
        rows.append(row)
    table(HERE/"five_stages.csv",rows)
if __name__=="__main__":collect()
