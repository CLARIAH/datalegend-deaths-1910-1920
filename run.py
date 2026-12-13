#!/usr/bin/env python3
"""Rerun the Spanish flu data story's queries on a local QLever.

Steps (each can be run on its own; without a step, all run in order):

  get-data   download the dataset (N-Quads) into work/ and check its SHA-256
  index      build the QLever index in work/
  start      start the QLever server on http://localhost:7019
  queries    run queries/story/*.rq and write results/*.csv
  compare    compare results/ with expected/qlever/
  stop       stop the QLever server

Needs Python 3.9+ (standard library only), Docker, and the `qlever` command
line tool (`pip install qlever`).
"""
import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
DATA_FILE = "deaths-1910-1920.nq.gz"
SHA256 = "0a11b3fd122b0acc4a4ac7a842368fd120b6447ec0cb04b3571fb16addc15c59"
STATEMENTS = 25_598_173
ENDPOINT = "http://localhost:7019"

# The dataset on Dataverse.nl.
DATAVERSE = "https://dataverse.nl"
DOI = "doi:10.34894/QNMHPR"
# Druid's TriplyDB instance serves the same file until it ends on 2026-12-31.
DRUID_URL = "https://api.druid.datalegend.net/datasets/dataLegend/deaths-1910-1920/download.nq.gz"


def log(msg):
    print(msg, flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest):
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "datalegend-deaths-1910-1920/run.py"})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    tmp.rename(dest)


def dataverse_file_url(doi, filename):
    q = urllib.parse.urlencode({"persistentId": doi})
    try:
        with urllib.request.urlopen(f"{DATAVERSE}/api/datasets/:persistentId/?{q}", timeout=60) as r:
            files = json.load(r)["data"]["latestVersion"]["files"]
    except urllib.error.HTTPError as e:
        sys.exit(f"{doi} not available on {DATAVERSE} (HTTP {e.code}); is it published? "
                 "Use --source druid (until 2026-12-31) or --source /path/to/" + DATA_FILE)
    for f in files:
        if f["dataFile"]["filename"] == filename:
            return f"{DATAVERSE}/api/access/datafile/{f['dataFile']['id']}"
    sys.exit(f"{filename} not found in {doi}")


def get_data(args):
    WORK.mkdir(exist_ok=True)
    dest = WORK / DATA_FILE
    if dest.exists() and sha256(dest) == SHA256:
        log(f"{dest.relative_to(ROOT)}: present, checksum ok")
        return
    src = args.source
    if src == "dataverse":
        if not (args.doi or DOI):
            sys.exit("No DOI yet: use --source druid (until 2026-12-31) or --source /path/to/" + DATA_FILE)
        url = dataverse_file_url(args.doi or DOI, DATA_FILE)
    elif src == "druid":
        url = DRUID_URL
    else:
        url = None
    if url:
        log(f"downloading {url}")
        fetch(url, dest)
    else:
        shutil.copy(Path(src).expanduser(), dest)
    got = sha256(dest)
    if got != SHA256:
        sys.exit(f"checksum mismatch: {got}, expected {SHA256}")
    log(f"{dest.relative_to(ROOT)}: checksum ok")


def qlever(*cmd):
    shutil.copy(ROOT / "Qleverfile", WORK / "Qleverfile")
    log("$ qlever " + " ".join(cmd))
    subprocess.run(["qlever", *cmd], cwd=WORK, check=True)


def index(args):
    if (WORK / "deaths-1910-1920.meta-data.json").exists() and not args.force:
        log("index exists (use --force to rebuild)")
        return
    qlever("index", "--overwrite-existing")


def up():
    try:
        with urllib.request.urlopen(f"{ENDPOINT}/ping", timeout=5):
            return True
    except Exception:
        return False


def start(args):
    if up():
        log("server already running")
        return
    qlever("start")
    for _ in range(60):
        if up():
            log(f"server up at {ENDPOINT}")
            return
        time.sleep(2)
    sys.exit("server did not come up; see work/deaths-1910-1920.server-log.txt")


def stop(args):
    qlever("stop")


def query_files(args):
    files = sorted((ROOT / "queries" / "story").glob("*.rq"))
    if args.all:
        files += sorted((ROOT / "queries-original" / "other").glob("*.rq"))
    return files


def queries(args):
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    for f in query_files(args):
        body = urllib.parse.urlencode({"query": f.read_text()}).encode()
        req = urllib.request.Request(ENDPOINT, data=body, headers={
            "Accept": "text/csv", "Content-Type": "application/x-www-form-urlencoded"})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                (out / f"{f.stem}.csv").write_bytes(r.read())
            rows = sum(1 for _ in open(out / f"{f.stem}.csv")) - 1
            log(f"{f.stem}: {rows} rows, {time.time() - t:.1f}s")
        except Exception as e:
            log(f"{f.stem}: FAILED {e}")


def rows(path):
    with open(path, newline="") as f:
        r = list(csv.reader(f))
    return r[0], sorted(r[1:])


def same(a, b):
    if a == b:
        return True
    try:
        x, y = float(a), float(b)
    except ValueError:
        return False
    return math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12)


def compare(args):
    bad = 0
    for f in sorted((ROOT / "expected" / "qlever").glob("*.csv")):
        got = ROOT / "results" / f.name
        if not got.exists():
            log(f"{f.stem}: no result");  bad += 1;  continue
        (h1, r1), (h2, r2) = rows(f), rows(got)
        ok = h1 == h2 and len(r1) == len(r2) and all(
            len(a) == len(b) and all(same(x, y) for x, y in zip(a, b)) for a, b in zip(r1, r2))
        log(f"{f.stem}: {'identical' if ok else 'DIFFERENT'} ({len(r2)} rows, expected {len(r1)})")
        bad += not ok
    if bad:
        sys.exit(f"{bad} queries differ from expected/qlever/")
    log("all results match expected/qlever/")


STEPS = {"get-data": get_data, "index": index, "start": start, "queries": queries,
         "compare": compare, "stop": stop}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", nargs="?", choices=list(STEPS), help="run one step (default: all but stop)")
    p.add_argument("--source", default="dataverse",
                   help="where to get the data: dataverse (default), druid, or a local file path")
    p.add_argument("--doi", help="override the dataset DOI on Dataverse.nl")
    p.add_argument("--all", action="store_true", help="also run queries-original/other/ (no expected results; most need Virtuoso)")
    p.add_argument("--force", action="store_true", help="rebuild the index even if it exists")
    args = p.parse_args()
    for name in [args.step] if args.step else ["get-data", "index", "start", "queries", "compare"]:
        STEPS[name](args)


if __name__ == "__main__":
    main()
