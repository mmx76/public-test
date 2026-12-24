"""Runs the study and writes summary tables only. Written by AI (Claude).
Merge the pre-registration first.
Usage: python3 run.py --plan-merged --esther FIG2A.xls --rio SOURCE.xlsx --plasma SAGsvsPlasma.xlsx --covariates df_SAGs-covars.xlsx --out TABLES
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

import limits as L
import load

SEED, REPS = 20261224, 10_000
CHECKSUMS = {"esther": "e367827519914dcb5b2675ff470e0b29e3d125a21ef14403452f5fa2246187fc",
             "rio": "5c921f6004fe0c44bb1e64b05893448d729d064d52c4f4341c27ffda78b6d90a",
             "plasma": "cf4037bd6403959ba8782e6a3386350349da8429e1c1ff34d1e6f13ec483fde3",
             "covariates": "1482b808ffa3959c1fae731c2f58d428a6c8a283fc6c5d8c56d9dfb6885013fc"}


def study(samples, reps=REPS):
    """samples: name -> (test, published limit, healthy values, healthy ages, patient values, ages known per person)."""
    rng = np.random.default_rng(SEED)
    main, steps, mix, by_age, other = [], [], [], [], []
    for name, (test, limit, y, age, p, paired) in samples.items():
        y, p, n = np.asarray(y, float), np.asarray(p, float), len(y)
        x, allow = int(L.flagged(y, limit).sum()), L.allowance(age)
        lo, hi = L.exact(x, n)
        d, dlo, dhi = L.cost(y, p, limit, reps // 5, rng)
        plo, phi = L.exact(int(L.flagged(p, limit).sum()), len(p), .95)
        main.append(dict(sample=name, test=test, published=limit[0], healthy=n, flagged=x, share=x / n, lower=lo, upper=hi,
                         allowance=allow, verdict=L.verdict(x, n, allow) if n >= 100 else "too few people to test",
                         updated=L.updated(y), patients=len(p), patients_flagged=L.flagged(p, limit).mean(),
                         patients_lower=plo, patients_upper=phi, change=d, change_lower=dlo, change_upper=dhi))
        sizes = [m for m in (20, 50, 100, 200) if m < n]
        for m, o in L.orders(y, p, sizes, reps, rng).items():
            q = np.quantile(o, [.05, .95], axis=0)
            steps.append(dict(sample=name, local=m, limit=o[:, 0].mean(), limit_5=q[0, 0], limit_95=q[1, 0], healthy=o[:, 1].mean(),
                              patients=o[:, 2].mean(), patients_5=q[0, 2], patients_95=q[1, 2]))
        if name == "Latin America":
            for m in (50, 100):
                o = L.mixed(y, p, m, .2, reps, rng)
                mix.append(dict(sample=name, local=m, patients_mixed=o[:, 0].mean(), patients_healthy_only=o[:, 1].mean()))
        for label, extra in L.OTHER[test].items():
            k = int(L.flagged(y, extra).sum())
            other.append(dict(sample=name, limit=label, healthy=n, share=k / n, **dict(zip(("lower", "upper"), L.exact(k, n, .95)))))
        if paired:
            age, u = np.asarray(age, float), L.updated(y)
            for label, s in (("under 65", age < 65), ("65 and over", age >= 65)):
                for which, f in (("published", L.flagged(y, limit)), ("updated", y > u)):
                    k = int(f[s].sum())
                    by_age.append(dict(sample=name, age=label, limit=which, healthy=int(s.sum()), share=k / s.sum(),
                                       **dict(zip(("lower", "upper"), L.exact(k, int(s.sum()), .95)))))
            if test == "ALZpath":
                s = age >= 60
                k = int((y[s] > L.healthy_limit(age[s])).sum())
                other.append(dict(sample=name, limit="healthy limits by age, 60 and over (target 2.5%)", healthy=int(s.sum()),
                                  share=k / s.sum(), **dict(zip(("lower", "upper"), L.exact(k, int(s.sum()), .95)))))
    return {k: pd.DataFrame(v) for k, v in dict(main=main, by_local_people=steps, unrecognized_patients=mix, by_age=by_age, other_limits=other).items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true")
    for a in ("esther", "rio", "plasma", "covariates", "out"):
        ap.add_argument("--" + a, required=True)
    ap.add_argument("--reps", type=int, default=REPS)      # fewer only for tests
    ap.add_argument("--made-up", action="store_true")      # skips the checksums, for test_code.py
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    for name, expected in CHECKSUMS.items():
        if load.checksum(getattr(a, name)) != expected and not a.made_up:
            sys.exit(f"The {name} file isn't the one the plan names.")
    eh, ep = load.esther(a.esther); rh, rp, rage = load.rio(a.rio); lh, lp = load.latin_america(a.plasma, a.covariates)
    counts = (len(eh), len(rh), len(rage), len(lh), len(ep), len(rp), len(lp))
    if counts != (394, 49, 49, 194, 121, 38, 196):
        sys.exit(f"The files hold other numbers of people than the plan: {counts}")
    out = study({"ESTHER": ("ALZpath", L.ALZPATH, eh.y, eh.age, ep.y, True),
                 "Latin America": ("Lumipulse", L.LUMIPULSE, lh.y, lh.age, lp.y, True),
                 "Rio de Janeiro": ("ALZpath", L.ALZPATH, rh.y, rage, rp.y, False)}, a.reps)
    os.makedirs(a.out, exist_ok=True)
    for name, t in out.items():
        t.to_csv(f"{a.out}/{name}.tsv", sep="\t", index=False, float_format="%.5g")
        print(f"\n{name}\n{t.to_string(index=False)}")
