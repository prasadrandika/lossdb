"""Run every repro against every PyPI release of its package.

A repro sets ``lost`` to True when the bug happens. A crash (for example because
an old release has no such feature) counts as "unknown", never as affected.
"""
import json, re, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from packaging.version import Version

HERE = Path(__file__).parent
CACHE = Path.home() / ".cache" / "lossdb"
RUN = "import sys,runpy;sys.path.insert(0,sys.argv[1]);ns=runpy.run_path(sys.argv[2]);print('LOST' if ns['lost'] else 'OK')"

def releases(package):
    out = subprocess.run([sys.executable, "-m", "pip", "index", "versions", package], capture_output=True, text=True).stdout
    found = re.search(r"Available versions: (.*)", out).group(1).split(", ")
    return sorted((v for v in found if not Version(v).is_prerelease), key=Version)

def install(package, version):
    target = CACHE / package / version
    if not (target / ".done").exists():
        done = subprocess.run(["uv", "pip", "install", "-q", "--python", sys.executable, "--target", str(target), f"{package}=={version}"], capture_output=True, text=True)
        target.mkdir(parents=True, exist_ok=True)
        (target / ".done").write_text(done.stderr[-300:] if done.returncode else "")
    return target

def run(target, repro):
    try:
        done = subprocess.run([sys.executable, "-W", "ignore", "-c", RUN, str(target), str(repro)], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "ERR timeout"
    last = done.stdout.strip().splitlines()[-1:] or [""]
    return last[0] if last[0] in ("LOST", "OK") else "ERR " + (done.stderr.strip().splitlines()[-1:] or ["?"])[0][:140]

def main(only):
    repros = [p for p in sorted((HERE / "repros").glob("LOSS-*.py")) if not only or p.stem in only]
    package_of = {p: re.search(r"^package: (\S+)", p.read_text(), re.M).group(1) for p in repros}
    versions = {pkg: releases(pkg) for pkg in sorted(set(package_of.values()))}
    results = json.loads((HERE / "results.json").read_text()) if (HERE / "results.json").exists() else {}
    with ThreadPoolExecutor(4) as pool:
        jobs = [(pkg, v) for pkg, vs in versions.items() for v in vs]
        targets = dict(zip(jobs, pool.map(lambda j: install(*j), jobs)))
        work = [(p, v) for p in repros for v in versions[package_of[p]]]
        outcome = dict(zip(work, pool.map(lambda w: run(targets[package_of[w[0]], w[1]], w[0]), work)))
    for p in repros:
        results[p.stem] = {"package": package_of[p], "results": {v: outcome[p, v] for v in versions[package_of[p]]}}
    (HERE / "results.json").write_text(json.dumps(results, indent=1))
    for p in repros:
        res = results[p.stem]["results"]; groups = []
        for v, o in res.items():
            k = o.split()[0]
            if groups and groups[-1][0] == k: groups[-1][2] = v
            else: groups.append([k, v, v])
        print(p.stem, package_of[p], " ".join(f"{k}[{a}..{b}]" for k, a, b in groups))
        latest = list(res.values())[-1]
        if latest.startswith("ERR"): print("    latest:", latest)

if __name__ == "__main__":
    main(set(sys.argv[1:]))
