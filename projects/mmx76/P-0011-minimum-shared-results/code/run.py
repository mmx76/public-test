"""Runs the registered analysis after the plan is merged: python3 run.py <folder with .xpt files> <output folder>.
Written by AI (Claude)."""
import csv, sys
from multiprocessing import Pool
from pathlib import Path
import analysis as an
import nhanes


def save(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), delimiter="\t")
        w.writeheader()
        w.writerows({k: f"{v:.5g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def one_test(job):
    table, size, test = job
    return an.part_b(table, size, tests=[test])


def part_b(table, size):
    """The same numbers as an.part_b, with the blood tests shared out over the processor's cores."""
    with Pool() as pool:
        return [r for rows in pool.map(one_test, [(table, size, t) for t in nhanes.TESTS], 1) for r in rows]


if __name__ == "__main__":
    table, out = nhanes.load(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    a, b = an.part_a(table), part_b(table, an.SIZE)
    save(out / "part_a.tsv", a)
    save(out / "part_a_swapped.tsv", an.part_a(table, swap=True))
    for size in an.SIZES:
        rows = b if size == an.SIZE else part_b(table, size)
        for q in ("same", "adjusted"):                         # a file per question keeps each under 500 rows
            for null in (True, False):
                save(out / f"part_b_{size}_{q}_{'none' if null else 'real'}.tsv",
                     [r for r in rows if r["question"] == q and r["null"] == null])
    verdicts, A, B, d = an.decide(a, b)
    with open(out / "decisions.md", "w") as f:
        for title, x in (("Verdicts", verdicts), ("Part A, average missed", A), ("Part B, false 'answered'", B), ("H4 difference", d)):
            print(f"## {title}\n\n{x}\n", file=f)
