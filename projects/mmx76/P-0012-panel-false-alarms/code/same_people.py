"""Writes which people some of the main run's draws used, so that recheck.R can score the same ones, and compares the answers.
Written by AI (Claude).    python3 same_people.py write D kind draws new
                           python3 same_people.py compare D kind draws new recheck_folder"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import study as T
import panels as Q, real as R

what, D, kind, draws, new = sys.argv[1], Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
S = T.load(D / f"sites_{kind}_BCT.pkl"); S = {s: v for s, v in S.items() if v["n"] >= 45}
d = pd.read_csv(D / f"{kind}_people.csv", usecols=["id", "round" if kind == "blood" else "fold"])
ids = {p: R.load_part(D / f"charts_{kind}", v["tests"][:1], "BCT", p)[0] for v in S.values() for p in [v["part"]]}
if kind == "brain":
    b = pd.read_csv(D / "brain_people.csv", usecols=["id", "site"]).set_index("id").site; ids = {s: ids[v["part"]][(b.loc[ids[v["part"]]] == s).to_numpy()] for s, v in S.items()}
if what == "write":
    rows = []
    for s, v in S.items():
        for q in range(draws):
            l, w, _ = T.who(v, 39, q); rows.append([s, q, *ids[s][l], *ids[s][w[:new]], *[""] * (new - len(w[:new]))])
    pd.DataFrame(rows).to_csv(D / f"same_people_{kind}.csv", index=False, header=["site", "draw"] + [f"p{i}" for i in range(39 + new)])
else:
    other = pd.read_csv(Path(sys.argv[6]) / f"recheck_{kind}_draws.csv"); rows = []
    for s, v in S.items():
        W = [T.who(v, 39, q) for q in range(draws)]; off = v["chart"].offsets([w[0] for w in W])
        for q, ((l, w, _), o) in enumerate(zip(W, off)):
            w = w[:new]; a, c = Q.one_draw(R.Scored(v["chart"], w, l, o), w, l, [np.arange(len(v["tests"]))], [v["cut"]["c"]])
            rows.append(dict(site=s, draw=q, usual=a["usual"].mean(), alarm_borrowed=a["shared"].mean(), alarm_conformal=a["conformal"].mean(), borrowed=c[3., "shared"].ravel()[0], conformal=c[3., "conformal"].ravel()[0], bonferroni=c[3., "bonferroni"].ravel()[0]))
    m = pd.DataFrame(rows).astype({"site": str}).merge(other.astype({"site": str}), on=["site", "draw"], suffixes=("_main", "_recheck")); m.to_csv(D / f"recheck_{kind}_side_by_side.csv", index=False)
    print(len(m), "draws compared")
    for k in ("usual", "alarm_borrowed", "alarm_conformal", "borrowed", "conformal", "bonferroni"):
        x, y = m[k + "_main"], m[k + "_recheck"]; print(f"{k:16s} main {x.mean():.4f}  recheck {y.mean():.4f}  mean absolute gap per draw {(x - y).abs().mean():.4f}")
