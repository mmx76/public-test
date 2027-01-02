"""Measure brains with SynthSeg 2.0, robust mode. One result per scan, saved as soon as it is done; a finished scan is never run again.

Usage: python3 measure.py SCANS.tsv OUT_DIR WORK_DIR [--part 0/6] [--batch 6] [--threads 4] [--only N]
SCANS.tsv: columns dataset, person, file (the path of the scan in the OpenNeuro bucket), size. No group is read here, and no volume is printed.
OUT_DIR gets vol_KEY.csv, qc_KEY.csv and info_KEY.json (version, machine, seconds) for each scan. Images are deleted once measured.
--part 1/6 runs the second sixth of the list. --only N runs the first N scans of the list, for comparing machines.
A scan that fails is tried once more, on its own, at the end.
Needs mri_synthseg from FreeSurfer 7.4.1 on the path (setup_worker.sh), and about 34 GB of memory and swap together.
"""
import argparse, csv, json, os, platform, shutil, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BUCKET = "https://s3.amazonaws.com/openneuro.org/"


def key(r):
    return f"{r['dataset']}__{r['person']}"


def finished(out):
    f = set(os.listdir(out)); return {x[4:-4] for x in f if x.startswith("vol_") and "qc_" + x[4:] in f}


def fetch(job):
    r, d = job; o = f"{d}/{key(r)}.nii.gz"
    for i in range(7):
        try:
            with urllib.request.urlopen(BUCKET + urllib.parse.quote(r["file"]), timeout=120) as u, open(o, "wb") as h:
                shutil.copyfileobj(u, h)
            if os.path.getsize(o) == int(r["size"]):
                return
        except OSError:
            pass
        time.sleep(2 ** i)
    if os.path.exists(o):
        os.remove(o)


def save(path, text):
    """Written under another name first, so a half-written file never counts."""
    t = os.path.join(os.path.dirname(path), "tmp_" + os.path.basename(path)); open(t, "w").write(text); os.replace(t, path)


def rows(f):
    """Header and finished lines of a table that SynthSeg is still writing."""
    if not os.path.exists(f):
        return "", {}
    t = open(f).read(); l = t[:t.rfind("\n") + 1].splitlines()
    return (l[0], {x.split(",")[0]: x for x in l[1:]}) if l else ("", {})


def machine():
    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    return dict(host=platform.node(), cpu=cpu, cores=os.cpu_count(), memory_gb=round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30, 1))


def run(batch, a, info):
    """One start of SynthSeg for a few scans. Returns the scans without a result."""
    d = f"{a.work}/now"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/in")
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(fetch, [(r, d + "/in") for r in batch]))
    names = {key(r) for r in batch}; done, t = set(), time.time()
    with open(a.work + "/synthseg.log", "w") as log:
        p = subprocess.Popen(["mri_synthseg", "--i", d + "/in", "--o", d + "/seg", "--parc", "--robust", "--vol", d + "/vol.csv", "--qc", d + "/qc.csv", "--threads", str(a.threads), "--cpu"],
                             stdout=log, stderr=log, env={**os.environ, "TF_MKL_ALLOC_MAX_BYTES": str(64 * 2 ** 30)})   # large scans use swap instead of stopping at the memory size
        while True:
            over = p.poll() is not None
            (hv, v), (hq, q) = rows(d + "/vol.csv"), rows(d + "/qc.csv")
            for k in sorted((v.keys() & q.keys() & names) - done):
                s = round(time.time() - t); t = time.time(); done.add(k)
                save(f"{a.out}/info_{k}.json", json.dumps({**info, "seconds": s, "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}))
                save(f"{a.out}/qc_{k}.csv", hq + "\n" + q[k] + "\n"); save(f"{a.out}/vol_{k}.csv", hv + "\n" + v[k] + "\n")
                if os.path.exists(f"{d}/in/{k}.nii.gz"):
                    os.remove(f"{d}/in/{k}.nii.gz")
                print(time.strftime("%H:%M:%S"), "ok", k, f"{s}s", flush=True)
            if over:
                break
            time.sleep(3)
    lost = [r for r in batch if key(r) not in done]
    if lost:
        tail = "".join(l for l in open(a.work + "/synthseg.log", errors="replace").readlines()[-25:])
        print(time.strftime("%H:%M:%S"), "FAILED", *map(key, lost), "code", p.returncode, flush=True)
        open(f"{a.work}/failed.log", "a").write(" ".join(map(key, lost)) + "\n" + tail + "\n")
    shutil.rmtree(d); return lost


def main():
    p = argparse.ArgumentParser(); p.add_argument("scans"); p.add_argument("out"); p.add_argument("work"); p.add_argument("--part", default="0/1")
    p.add_argument("--batch", type=int, default=1); p.add_argument("--threads", type=int, default=os.cpu_count()); p.add_argument("--only", type=int); p.add_argument("--reverse", action="store_true", help="start at the end of the share, to help another machine with it")
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True); os.makedirs(a.work, exist_ok=True)
    k, n = map(int, a.part.split("/")); R = list(csv.DictReader(open(a.scans), delimiter="\t"))
    mine = R[:a.only] if a.only else [r for i, r in enumerate(R) if i % n == k]; done = finished(a.out)
    done |= {x[7:-4] for x in os.listdir(a.out) if x.startswith("failed_")}       # failed twice: left out, as the plan says of failed scans
    todo = [r for r in mine if key(r) not in done]; info = dict(tool="FreeSurfer 7.4.1 mri_synthseg --robust --parc --cpu", threads=a.threads, part=a.part, **machine())
    print(f"{len(mine)} scans in this share, {len(mine) - len(todo)} finished, {len(todo)} to do", flush=True); lost = []
    for i in range(0, len(todo), a.batch):
        b = todo[::-1 if a.reverse else 1][i:i + a.batch]; now = finished(a.out); b = [r for r in b if key(r) not in now]   # another machine may have done it
        lost += run(b, a, info) if b else []
    twice = [r for x in lost if key(x) not in finished(a.out) for r in run([x], a, info)]
    for r in twice:
        save(f"{a.out}/failed_{key(r)}.txt", f"failed twice, part {a.part}\n")
    print(f"DONE, failed twice: {len(twice)}", flush=True)


if __name__ == "__main__":
    main()
