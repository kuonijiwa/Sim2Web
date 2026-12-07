#!/usr/bin/env python3
"""Sim2Web r15 Part 3: serial cold runs on a loopback static server."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import median
from threading import Event, Thread

import psutil
from playwright.sync_api import sync_playwright

CASES = {"A": "flac3d_cavern_iv2", "C": "3dec_slope"}
VIEWPORT = {"width": 1600, "height": 900}

class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass

def close_match(a, b):
    return math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-12)

def verify(actors, coloring, field, idx):
    stage = idx["stages"][0]
    limits = [stage["fields"][field][k] for k in ("min", "max")]
    assoc = idx["fields"][field]["association"]
    checks = {}
    for key, a in actors.items():
        if not a["scalarVisibility"]:
            continue
        r = a["dataRange"]
        checks[key] = bool(a["arrayFound"] and a["array"] == field and a["association"] == assoc
            and r and (r[0] >= limits[0] or close_match(r[0], limits[0]))
            and (r[1] <= limits[1] or close_match(r[1], limits[1])))
    return {"expectedField": field, "expectedAssociation": assoc, "indexedStageRange": limits,
            "actorChecks": checks, "passed": bool("section" in checks and any(k.startswith("layer:") for k in checks) and all(checks.values())),
            "coloring": coloring, "actors": actors}

def mem_loop(root, stop, samples):
    while not stop.is_set():
        rss = 0
        try:
            procs = root.children(recursive=True)  # excludes the Playwright driver itself
        except psutil.Error:
            break
        for p in procs:
            try:
                rss += p.memory_info().rss
            except psutil.Error:
                pass
        if rss:
            samples.append(rss)
        stop.wait(.1)

def run(pw, name, case, run_id, site, out, chrome, headed_firefox):
    ipath = site / "model_cache/index.json"
    idx = json.loads(ipath.read_bytes())
    viewer = idx["viewer"]
    axis = viewer["default_axis"]
    options = idx["stages"][0]["sections"][axis]
    default_k = (len(options) - 1) // 2
    candidates = [k for k in range(len(options)) if k != default_k]
    n = min(10, len(candidates))
    assert n == 10, f"{case}: fewer than 10 non-default sections"
    positions = [candidates[round(i*(len(candidates)-1)/(n-1))] for i in range(n)]
    rec = dict(browser=name, case=case, run=run_id, status="failed", errors=[], httpFailures=[],
               consoleErrors=[], switches=[], indexSha256=hashlib.sha256(ipath.read_bytes()).hexdigest(),
               utc=dt.datetime.now(dt.timezone.utc).isoformat(), screenshot=None)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(site)))
    Thread(target=srv.serve_forever, daemon=True).start()
    browser = None
    samples, stop = [], Event()
    root = psutil.Process().children()[0]  # standalone script: sole direct child is Playwright driver
    t = Thread(target=mem_loop, args=(root, stop, samples), daemon=True)
    t.start()
    try:
        if name == "chromium":
            browser = pw.chromium.launch(executable_path=chrome, args=[
                "--no-sandbox", "--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
        else:
            browser = pw.firefox.launch(headless=not headed_firefox, firefox_user_prefs={
                "webgl.force-enabled": True, "browser.cache.disk.enable": False})
        rec["browserVersion"] = browser.version
        ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=1, service_workers="block")
        page = ctx.new_page()
        page.set_default_timeout(120_000)
        page.on("pageerror", lambda e: rec["errors"].append(str(e)))
        page.on("console", lambda m: rec["consoleErrors"].append(m.text[:1000]) if m.type=="error" else None)
        page.on("response", lambda r: rec["httpFailures"].append({"url":r.url,"status":r.status}) if r.status>=400 else None)
        page.on("requestfailed", lambda r: rec["httpFailures"].append({"url":r.url,"failure":r.failure}))
        if name == "chromium":
            cdp = ctx.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        page.goto(f"http://127.0.0.1:{srv.server_port}/index.html?prefetch=0", wait_until="commit")
        page.wait_for_function("""() => window.__SIM2WEB__?.summary()?.events?.firstRender || document.querySelector('.error')?.textContent""")
        initial = page.evaluate("""() => {
          const c=document.createElement('canvas');
          const gl=c.getContext('webgl2');
          const ex=gl?.getExtension('WEBGL_debug_renderer_info');
          const renderer=ex?gl.getParameter(ex.UNMASKED_RENDERER_WEBGL):gl?.getParameter(gl.RENDERER);
          gl?.getExtension('WEBGL_lose_context')?.loseContext();
          const a=window.__SIM2WEB__;
          return {renderer:renderer??null, webgl2:!!gl, summary:a?.summary(),
                 coloring:a?.activeColoring(), actors:a?.describeActors(),
                 siteError:document.querySelector('.error')?.textContent??null};
        }""")
        rec["initial"] = initial
        if not initial.get("summary"):
            raise RuntimeError(f"viewer not ready: {initial.get('siteError')}")
        summary = initial["summary"]
        rec["firstFrameMs"] = summary["events"]["firstRender"]
        rec["firstFrameIncludesSection"] = any(f["role"]=="section" for f in summary["startupFiles"]) and "section" in initial["actors"]
        rec["verification"] = verify(initial["actors"], initial["coloring"], viewer["default_field"], idx)
        rec["initialSection"] = {"axis":axis, "index":default_k, "value":options[default_k]["value"]}
        if not rec["firstFrameIncludesSection"]:
            raise RuntimeError("Startup marked firstRender without visible initial section and section payload")
        screenshot = out / "screenshots" / f"{case}_{name}_{run_id}.png"
        page.screenshot(path=screenshot)
        rec["screenshot"] = str(screenshot.relative_to(out))
        for k in positions+[default_k]:
            res = page.evaluate("""async ([axis,i]) => {
              const api=window.__SIM2WEB__, t=performance.now();
              const r=await Promise.race([api.setSection(axis,i),new Promise((_,f)=>setTimeout(()=>f(new Error('switch timeout')),120000))]);
              return {...r, endToEndMs:performance.now()-t};
            }""", [axis, k])
            res["index"] = k
            if res["value"] != options[k]["value"] or res["cached"] != (k == default_k):
                raise RuntimeError(f"Unexpected section/cache timing: {res}")
            rec["switches"].append(res)
        rec["newSwitchMedianMs"] = median(r["endToEndMs"] for r in rec["switches"] if not r["cached"])
        rec["revisitMs"] = rec["switches"][-1]["endToEndMs"]
        rec["status"] = "pass" if rec["verification"]["passed"] and not rec["errors"] and not rec["httpFailures"] else "failed"
    except Exception as e:
        rec["failure"] = str(e)
    finally:
        stop.set()
        t.join()
        rec["peakBrowserTreeRssMiB"] = max(samples)/1048576 if samples else None
        rec["memorySampleCount"] = len(samples)
        if browser:
            browser.close()
        srv.shutdown()
        srv.server_close()
    return rec

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--chrome")
    ap.add_argument("--headed-firefox", action="store_true")
    ap.add_argument("--browser", choices=("chromium","firefox"), nargs="+", default=["chromium","firefox"])
    ap.add_argument("--case", choices=CASES, nargs="+", default=list(CASES))
    ap.add_argument("--runs", type=int, default=3)
    a = ap.parse_args()
    (a.out/"screenshots").mkdir(parents=True, exist_ok=True)
    with (a.out/"browser_runs.jsonl").open("a") as f, sync_playwright() as pw:
        for case in a.case:
            for browser in a.browser:
                for i in range(1, a.runs+1):
                    record = run(pw, browser, case, i, a.repo/"examples"/CASES[case]/"site", a.out, a.chrome, a.headed_firefox)
                    print(json.dumps(record), file=f, flush=True)
                    print(case, browser, i, record["status"], record.get("failure", ""), record.get("firstFrameMs"), flush=True)
