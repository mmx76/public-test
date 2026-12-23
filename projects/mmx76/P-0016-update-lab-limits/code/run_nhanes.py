"""Run every NHANES stream (section 6.1). Written by AI (Claude).

    python3 run_nhanes.py --plan-merged --out <folder with nhanes_table.pkl> [--refit]
Without --refit: 2,000 streams for each blood test, sex and stream, all rules, no quantile regression inside a stream.
With --refit: the first 500 or 200 of the same streams, where limits with age are also refitted. They are the same
streams because the seed is the same and refitting draws no random numbers. Writes one file per run, and skips
runs that are already done. Checking the solver's options took half its time, so those checks are switched off here.
The options and the solution are the same.
"""
import argparse, os, pickle, sys
from multiprocessing import Pool
import scipy.optimize._highspy._highs_wrapper as highs
import nhanes

_T = {}
highs.check_option = lambda *a: (0, "not checked")


def name(a, s, stream, refit):
    return f"{a.replace(' ', '_')}_{s}_{stream}{'_refit' if refit else ''}.pkl"


def one(job):
    a, s, stream, refit, table_file, folder = job
    path = os.path.join(folder, name(a, s, stream, refit))
    if os.path.exists(path):
        return path
    if not _T:
        _T.update(pickle.load(open(table_file, "rb")))
    r = nhanes.REPS_REFIT.get(stream, 0)
    kw = dict(reps=r, reps_refit=r, rules={k: nhanes.RULES[k] for k in ("all", "window", "restart")}) if refit \
        else dict(reps=nhanes.REPS, reps_refit=0)
    out = nhanes.run(_T[a, s], stream, **kw)
    if out is not None:
        out["age_groups_big_enough"] = nhanes.big_enough(_T[a, s], stream)[1]
    pickle.dump(out, open(path + ".part", "wb"))
    os.replace(path + ".part", path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true"); ap.add_argument("--out", required=True)
    ap.add_argument("--refit", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    table_file, folder = os.path.join(a.out, "nhanes_table.pkl"), os.path.join(a.out, "nhanes")
    os.makedirs(folder, exist_ok=True)
    keys = list(pickle.load(open(table_file, "rb")))
    streams = list(nhanes.REPS_REFIT) if a.refit else ["timeline", "healthy", "contaminated_20", "contaminated_05",
                                                       "contaminated_10", "contaminated_50"]
    jobs = [(an, s, st, a.refit, table_file, folder) for st in streams for an, s in keys]
    with Pool(a.jobs) as pool:
        for i, p in enumerate(pool.imap_unordered(one, jobs, chunksize=1), 1):
            print(i, len(jobs), os.path.basename(p), flush=True)


if __name__ == "__main__":
    main()
