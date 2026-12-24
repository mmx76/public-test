"""The extra NHANES streams behind Figure 3b, Figure S1 and Table S2, with only the rules they show. Written by AI (Claude).

    python3 run_figure_streams.py --code <projects/mmx76/P-0016-update-lab-limits/code> --out <the same folder as run_nhanes.py>
Run run_nhanes.py first for the streams timeline, healthy and contaminated_20. The rules draw no random numbers, so a run
with fewer rules gives the same numbers as the full one.
"""
import argparse, os, pickle, sys
from multiprocessing import Pool

ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True); ap.add_argument("--out", required=True); ap.add_argument("--jobs", type=int, default=4)
a = ap.parse_args()
sys.path.insert(0, a.code)
import nhanes, run_nhanes

SHOWN = ("fixed", "all", "window", "restart")
nhanes.SAMPLE_QUANTILES = {}


def one(job):
    an, s, st, refit = job
    path = os.path.join(a.out, "nhanes", run_nhanes.name(an, s, st, refit))
    if not os.path.exists(path):
        table = pickle.load(open(os.path.join(a.out, "nhanes_table.pkl"), "rb"))[an, s]
        kw = dict(reps=nhanes.REPS_REFIT[st], reps_refit=nhanes.REPS_REFIT[st], rules={"all": nhanes.RULES["all"]}) if refit \
            else dict(reps=nhanes.REPS, reps_refit=0, rules={k: nhanes.RULES[k] for k in SHOWN})
        pickle.dump(nhanes.run(table, st, **kw), open(path + ".part", "wb"))
        os.replace(path + ".part", path)
    return path


if __name__ == "__main__":
    keys = list(pickle.load(open(os.path.join(a.out, "nhanes_table.pkl"), "rb")))
    jobs = [(an, s, st, False) for st in ("contaminated_50", "contaminated_05", "contaminated_10") for an, s in keys] + [(an, s, "healthy", True) for an, s in keys]
    with Pool(a.jobs) as pool:
        for i, p in enumerate(pool.imap_unordered(one, jobs, chunksize=1), 1):
            print(i, len(jobs), os.path.basename(p), flush=True)
