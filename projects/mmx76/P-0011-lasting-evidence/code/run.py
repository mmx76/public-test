"""Runs the registered analysis after the plan is merged: python3 run.py <folder with .xpt files> <output folder>.
Written by AI (Claude)."""
import csv, json, sys
from pathlib import Path
import numpy as np
import analysis as an
import nhanes
import shift as sh


def save(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), delimiter="\t")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


if __name__ == "__main__":
    table, out = nhanes.load(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    rows, series = an.measure(table)
    verdicts, by, g = an.decide(rows, series)
    save(out / "shifts.tsv", rows)
    save(out / "cycles.tsv", series)
    more = {f"{c}, {x}": an.by_change(rows, c, exposure=x) for c in by for x in an.EXPOSURES}
    more |= {f"{c}, the other way round": an.by_change(rows, c, swap=True) for c in by}
    more |= {f"{c}, every pair": an.by_change(rows, c, limit=0) for c in by}
    e = {k: float(np.nanmean(v)) if k != "largest allowance, share of effect" else [float(q) for q in v]
         for k, v in an.example(series).items()}
    (out / "summary.json").write_text(json.dumps(dict(verdicts=verdicts, main=by, build_up=g, secondary=more, example=e), indent=1))
    print(json.dumps(verdicts, indent=1))
