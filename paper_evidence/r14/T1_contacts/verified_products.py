"""Audit the actual no-viewer products from the v0.2.1 real-data test run."""
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
import measure
from gate import gate_case
from common import HERE, TEMP, save


def sha(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()


def current_product(k):
    cfg, source = gate_case(k)
    source_digest=sha(source)
    base=TEMP/"release_contract_realdata"
    start=time.perf_counter()
    while True:
        for index in base.glob("test_current_configuration_val*/model_cache/index.json"):
            try:
                data=json.loads(index.read_text(encoding="utf8"))
            except (OSError,ValueError):
                continue
            stage=data["stages"][0]
            if stage["source"]["sha256"]!=source_digest:
                continue
            if data["generator"]["version"]!="0.2.1":
                raise ValueError(data["generator"])
            product=index.parents[1]
            for layer in stage["layers"]:
                path=product/layer["file"]
                assert sha(path)==layer["sha256"]
                target=cfg.output_dir/layer["file"]
                target.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(path,target)
            shutil.copyfile(index,cfg.cache_dir/"index.json")
            shutil.copyfile(index.parent/"build_report.json",cfg.cache_dir/"build_report.json")
            return stage, index
        status=HERE/"release_tests/realdata.json"
        if status.exists() and json.loads(status.read_text(encoding="utf8"))["exit_code"]:
            raise RuntimeError("Real-data suite failed before producing "+k)
        if time.perf_counter()-start>4*3600:
            raise TimeoutError(k)
        time.sleep(10)


if __name__=="__main__":
    measure.synthetic()
    measure.case=gate_case
    for k in "CDF":
        stage,index=current_product(k)
        started=time.perf_counter()
        measure.real(k)
        row=dict(product_from=str(index),produced_by="tests/test_realdata.py::test_current_configuration_validates",
                 processing_seconds=time.perf_counter()-started,layers=stage["layers"])
        save(measure.out/(k+"_gate.json"),row)
        if k in "CF":
            argv=[sys.executable,str(measure.out/"classify.py"),k,"--release"]
            start=time.perf_counter()
            with (measure.out/(k+"_classification.log")).open("w",encoding="utf8") as stream:
                p=subprocess.run(argv,stdout=stream,stderr=subprocess.STDOUT)
            save(measure.out/(k+"_classification_command.json"),dict(argv=argv,exit_code=p.returncode,seconds=time.perf_counter()-start))
            p.check_returncode()
            counts=json.loads((measure.out/(k+"_classification.json")).read_text(encoding="utf8"))
            if counts["b"]["faces"]:
                for script in ("exposed_detail.py","trace_overlap.py","reconcile.py"):
                    subprocess.run([sys.executable,str(measure.out/script),k],check=True)
        print("Audited",k,flush=True)
