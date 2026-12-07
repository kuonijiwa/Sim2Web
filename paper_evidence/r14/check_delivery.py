"""Check the figures, measurement ledger, version and four tables before delivery."""
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image
from common import HERE, save


def read(file):
    return json.loads((HERE/file).read_text(encoding="utf-8-sig"))


def run():
    ledgers=sorted(p for p in (HERE/"timings").glob("*/*/*.json") if p.stem in {"build","validate","sample"})
    assert len(ledgers)==75
    for path in ledgers:
        r=read(path)
        assert r["exit_code"]==0 and r["version"]=="0.2.1" and "release" in r["runtime_package"],path
    builds=[p for p in ledgers if p.stem=="build"]
    validation=[p for p in ledgers if p.stem=="validate"]
    sampled=[p for p in ledgers if p.stem=="sample"]
    assert [len(builds),len(validation),len(sampled)]==[30,30,15]
    for p in validation+sampled:
        v=read(p.parent/p.stem/"validation_summary.json")
        assert not v["failures"]
        for summary in v["stages"].values():
            assert summary["relative_error_budget"]["limit"]==5e-5 and summary["exact_mismatches"]==0
            for fields in summary["relative_error_budget"]["fields"].values():
                assert all(f["relative_error"]<=5e-5 for f in fields.values())
    checks=read("web/render_checks.json")
    assert [(k["checks"],k["failed"],k["page_errors"]) for k in checks]==[(180,0,0),(180,0,0),(270,0,0)]
    for case in "AC":
        for network in ("LAN","4G"):
            r=read(f"web/{case}_W_{network}.json")
            assert len(r["cold"])==9 and len(r["switches"])==150
            assert all(q["status"]=="ok" for q in r["cold"])
    imgs={}
    for key,details in read("figure_check/print_check.json").items():
        path=HERE/"figure_check"/details["file"];blob=path.read_bytes()
        assert hashlib.sha256(blob).hexdigest()==details["sha256"] and len(blob)<=9_000_000
        with Image.open(path) as png, Image.open(path.with_suffix(".tif")) as tif:
            assert png.size==tif.size and png.mode==tif.mode=="RGB"
            assert all(599.95<=v<=600.05 for v in png.info["dpi"]+tif.info["dpi"])
            imgs[key]=dict(pixels=list(png.size),png_bytes=len(blob),tif_bytes=path.with_suffix(".tif").stat().st_size,sha256=details["sha256"])
    for k in range(1,5):
        assert (HERE/f"r14_TABLE_{k}.md").is_file()
    source=list(csv.DictReader((HERE/"source_check.csv").open(encoding="utf8")))
    assert len(source)==9 and all(x["match_r13"]=="True" for x in source)
    rel=read("release.json")
    assert rel["tagName"]=="v0.2.1" and rel["doi"] and not rel["isDraft"]
    for pattern in ("*.vtu","*.vtp","*.odb","*.npy","*.npz"):
        assert not list(HERE.rglob(pattern)),pattern
    save(HERE/"delivery_checks.json",dict(measurement_commands=len(ledgers),builds=len(builds),full_validations=len(validation),sampled_validations=len(sampled),
        archive_doi=rel["doi"],source_hashes_verified=len(source),browser_checks=sum(k["checks"] for k in checks),figures=imgs))
if __name__=="__main__":
    run()
