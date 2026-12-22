"""Comparisons that were not planned, run after the registered results had been seen. Written by AI (Claude).
python3 explore.py <manylabs2018.rda> <output folder>"""
import sys
from pathlib import Path
import numpy as np
import labs, sharing as s

if __name__ == "__main__":
    questions, _ = labs.questions(labs.read(sys.argv[1]))
    r = {q: s.one_question(*x, seed=[s.SEED, i, s.STUDIES]) for i, (q, x) in enumerate(questions.items())}   # as in run.py
    r = {q: x for q, x in r.items() if x["clear"]}
    show = lambda x: "{:.1%} ({:.1%} to {:.1%})".format(*x)
    out = ["# Not planned in advance", ""]
    groups = {"At least 40% of labs were not significant": [x for x in r.values() if x["not_significant"] >= .4],
              "Fewer were": [x for x in r.values() if x["not_significant"] < .4]}
    for name, g in groups.items():
        m = np.array([x["missed"] for x in g])
        out += [f"- **{name}** ({len(g)} experiments, {min(x['not_significant'] for x in g):.0%} to {max(x['not_significant'] for x in g):.0%} not significant):"
                f" missed at 0%, 50%, 75% and 100% " + ", ".join(f"{m[:, s.LEVELS == k].mean():.1%}" for k in (0, .5, .75, 1)) +
                f"; extra at half {show(s.interval(s.extra(m, .5)))}, at three quarters {show(s.interval(s.extra(m, .75)))}"]
    m = np.array([x["missed"] for x in r.values()])
    curve = m.mean(0) - m[:, -1].mean()
    out += [f"- **Average curve crosses 5 points** at {np.interp(-s.MARGIN, -curve, s.LEVELS):.0%} shared"]
    for rate in (.11, .34, .47):
        out += [f"- **At {rate:.0%} shared:** missed {np.interp(rate, s.LEVELS, m.mean(0)):.1%}, loss left {np.interp(rate, s.LEVELS, curve) / curve[0]:.0%}"]
    zeros = sum(int((x[0] == 0).sum()) for x in questions.values())
    out += [f"- Labs with an estimate of exactly zero: {zeros}"]
    (Path(sys.argv[2]) / "exploratory.md").write_text("\n".join(out) + "\n")
