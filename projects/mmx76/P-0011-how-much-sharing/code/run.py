"""Runs the plan after it has merged. Written by AI (Claude).
python3 run.py labs <manylabs2018.rda> <output folder>
python3 run.py blood <folder with the first study's NHANES .xpt files> <output folder>"""
import csv, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import labs, sharing as s


def save(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), delimiter="\t")
        w.writeheader()
        w.writerows({k: f"{v:.5g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def run_labs(questions, counts, out):
    """The verdicts use the clear questions, five earlier labs, and the draws where at least one lab was significant."""
    lines = ["# What the code found", "", "Rows: " + ", ".join(f"{k} {v}" for k, v in counts.items()) + ".", ""]
    for studies in (s.STUDIES, *s.MORE):
        found = {q: s.one_question(*x, studies=studies, seed=[s.SEED, i, studies]) for i, (q, x) in enumerate(questions.items())}
        found = {q: r for q, r in found.items() if r}
        clear = {q: r for q, r in found.items() if r["clear"]}
        lines += [f"## {studies} earlier labs", "", f"{len(clear)} of {len(questions)} questions had a clear effect and enough labs.", ""]
        if len(clear) < 5:
            lines += ["Too few to say anything.", ""]
            continue
        missed = np.array([r["missed"] for r in clear.values()])
        save(out / f"curve_{studies}.tsv", s.curve(missed))
        save(out / f"curve_{studies}_every_draw.tsv", s.curve(np.array([r["missed_all"] for r in clear.values()])))
        save(out / f"questions_{studies}.tsv", [dict(question=q, shared=float(x), labs=r["labs"], not_significant=r["not_significant"],
                                                     missed=float(r["missed"][i]), size_over_need=float(r["size"][i]), nothing_heard=float(r["silent"][i]))
                                                for q, r in clear.items() for i, x in enumerate(s.LEVELS) if round(x * 20) % 5 == 0])
        if studies == s.STUDIES:
            for h, (verdict, x) in s.verdicts(missed).items():
                lines += [f"- **{h}:** {verdict}, " + ("too few questions" if x is None else "{:.1%} extra missed ({:.1%} to {:.1%})".format(*x))]
            one_out = [s.verdicts(np.delete(missed, i, 0)) for i in range(len(missed))]
            for h in ("H1", "H2"):
                v = [x[h][0] for x in one_out]
                lines += [f"- {h} with each question left out in turn: " + ", ".join(f"{k} {v.count(k)}" for k in sorted(set(v)))]
            lines += [""]
    (out / "decisions.md").write_text("\n".join(lines) + "\n")


def blood_job(job):
    import blood
    return blood.one_test(*job)


if __name__ == "__main__":
    what, source, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    if what == "labs":
        run_labs(*labs.questions(labs.read(source)), out)
    else:
        import blood, nhanes
        table = nhanes.load(source)
        with Pool() as pool:
            rows = [r for part in pool.map(blood_job, [(table, t) for t in nhanes.TESTS], 1) for r in part]
        save(out / "curve_blood_tests.tsv", blood.average(rows))
