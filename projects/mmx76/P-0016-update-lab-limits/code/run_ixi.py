"""Build the IXI arrays and run the stream in order of scan date (section 6.2). Written by AI (Claude).

    python3 run_ixi.py --plan-merged --brainnet <clone of github.com/dfsp-spirit/brainnet> --out <folder>
Everyone at Guy's or Hammersmith with a FreeSurfer table row, a scan date, an age and a sex is used. No row for a
person is written: only shares averaged over people and measures.
"""
import argparse, json, os, sys
import numpy as np
import pandas as pd
import scipy.optimize._highspy._highs_wrapper as highs
import ixi, learn

highs.check_option = lambda *a: (0, "not checked")          # see run_nhanes.py
SEX = "SEX_ID (1=m, 2=f)"
RULES = ("fixed", "all", "window", "restart")


def load(folder):
    f = lambda n: os.path.join(folder, "inst", "extdata", n)
    parts, names = [], []
    for m in ("thickness", "area", "volume"):
        for h in ("lh", "rh"):
            t = pd.read_csv(f(f"IXI_aparcstats_{m}_{h}.tsv"), sep="\t")
            t = t.set_index(t.columns[0])
            cols = [c for c in t if c.startswith(h + "_") and not any(x in c for x in ("Mean", "WhiteSurfArea"))]
            assert len(cols) == 34
            parts.append(t[cols]); names += cols
    y = pd.concat(parts, axis=1)
    assert y.shape[1] == 204 and y.notna().all().all()
    d = pd.read_excel(f("IXI.xls"))
    d["date"] = pd.to_datetime(d["STUDY_DATE"], errors="coerce", format="mixed")
    d = d[["IXI_ID", SEX, "AGE", "date"]].drop_duplicates()
    clash = d["IXI_ID"][d["IXI_ID"].duplicated(keep=False)].unique()
    d = d[~d["IXI_ID"].isin(clash)].set_index("IXI_ID")     # an ID with two different records can't be placed
    who = pd.DataFrame(index=y.index)
    who["id"] = y.index.str.extract(r"^IXI(\d+)", expand=False).astype(int)
    who["hospital"] = y.index.str.split("-").str[1]
    who = who.join(d, on="id")
    two = who["hospital"].isin(["Guys", "HH"])
    ok = two & who["date"].notna() & who["AGE"].notna() & who[SEX].isin([1, 2])
    counts = dict(rows={k: int(v) for k, v in who["hospital"].value_counts().items()},
                  no_date=float(who["date"].isna()[two].mean()), ids_with_two_records=int(who["id"][two].isin(clash).sum()),
                  used={k: int(v) for k, v in who["hospital"][ok].value_counts().items()},
                  dates={k: [str(g.min().date()), str(g.max().date())] for k, g in who[ok].groupby("hospital")["date"]})
    return y[ok].to_numpy(float), who[ok], counts, names


def refit_flags(y, age, sex, lo, hi, score, rest, rule):
    """Quantile regression on the stream itself, refitted after every person from the 20th on."""
    X, rng, out = learn.design(age, sex)[rest], np.random.default_rng(ixi.SEED), np.empty((len(rest), y.shape[1]), bool)
    for j in range(y.shape[1]):
        a, b, v = lo[rest, j], hi[rest, j], y[rest, j]
        _, _, first = learn.run_stream(a, b, score[rest, j], rng.random(len(rest)), rule, (0.0, 0.0))
        for t in range(len(rest)):
            if t < learn.MIN_N:
                out[t, j] = a[t] < 0 or b[t] > 0
            else:
                L, U = (X[t] @ learn.quantile_regression(X[first[t]:t], v[first[t]:t], q) for q in (.025, .975))
                out[t, j] = v[t] < L - 1e-9 or v[t] > U + 1e-9
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true")
    ap.add_argument("--brainnet", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This opens the study's data. Merge the pre-registration first, then pass --plan-merged.")
    y, who, counts, names = load(a.brainnet)
    age, sex = who["AGE"].to_numpy(float), (who[SEX] == 1).to_numpy(float)
    hosp, date = who["hospital"].to_numpy(str), who["date"].to_numpy()
    order = ixi.scan_order(hosp, date, who["id"].to_numpy())
    n = int((hosp == "Guys").sum())
    lo, hi, score, rest = ixi.starting_interval(y, age, sex, order, n)
    g = n - n // 2                                           # people from Guy's who are left in the stream
    out = dict(counts=counts, start_from=n // 2, guys_in_stream=g, stream=len(rest), measures=y.shape[1], blocks={}, parts={})
    flags = {f"conformal_{r}": ixi.flagged(lo, hi, score, rest, rule=r) for r in RULES}
    flags["conformal_known"] = ixi.flagged(lo, hi, score, rest, rule="all", known=g)
    for r in RULES[1:]:
        flags[f"refit_{r}"] = refit_flags(y, age, sex, lo, hi, score, rest, r)
    kinds = np.array([k.rsplit("_", 1)[1] for k in names])
    for k, x in flags.items():
        out["blocks"][k] = ixi.in_blocks(x).tolist()
        out["parts"][k] = {"guys": x[:g].mean(), "guys_from_40": x[39:g].mean(), "hh": x[g:].mean(),
                           "hh_first_40": x[g:g + 40].mean(), "hh_after_40": x[g + 40:].mean(),
                           **{f"hh_{m}": x[g:][:, kinds == m].mean() for m in ("thickness", "area", "volume")}}
    real, share, rand = ixi.order_test(lo, hi, score, rest[:g])
    out["order"] = dict(real=real, above_share_of_random=share, random=[float(q) for q in np.quantile(rand, [.05, .5, .95])])
    json.dump(out, open(os.path.join(a.out, "ixi.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "blocks"}, indent=1, default=float))


if __name__ == "__main__":
    main()
