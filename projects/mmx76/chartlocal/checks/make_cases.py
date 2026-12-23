"""Make the shared test cases: made-up people, and what the Python version says about them. The Python and R tests both
have to reproduce these numbers, so the two versions can't drift apart. Usage: python3 checks/make_cases.py"""
import csv
import pathlib
import warnings

import numpy as np

import chartlocal as cl
from chartlocal._families import quantile, shift

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = [ROOT / "python/tests/synthetic", ROOT / "r/tests/testthat/synthetic"]
SHAPES = {"GG": [(1.5,), (-0.8,), (0.0005,)], "BCT": [(0.8, 9.0), (-1.2, 6.0), (1.0, 300000.0)], "BCCG": [(1.3,), (-0.5,)]}


def main():
    g = np.random.default_rng(20261223)
    people, cases, k = [], [], 0
    for family, shapes in SHAPES.items():
        for shape in shapes:
            for method, n in (("eb", 5), ("eb", 12), ("adjusted", 5), ("plain", 15), ("shift", 8), ("eb", 60), ("none", 6)):
                for link in ("log", "identity"):
                    k += 1
                    m, level = n + 8, (0.95, 0.9, 0.99)[k % 3]
                    age = g.uniform(8, 60, m)
                    par = (2.6 - 0.006 * age, 0.07 + 0.0004 * age) + tuple(np.full(m, s) for s in shape)
                    fam = family
                    full = par + ((np.full(m, np.inf),) if family == "BCCG" else ())
                    safe = tuple(np.where(np.abs(p) < 1e-3, 1e-3, p) if i == 2 else np.minimum(p, 1e5) if i == 3 and family == "BCT" else p
                                 for i, p in enumerate(full))
                    y = quantile(np.clip(g.normal(size=m), -3.5, 3.5), shift(safe, g.normal(0, 0.06), g.normal(0, 0.12)), fam)
                    p = dict(zip(("mu", "sigma", "nu", "tau"), par))
                    sd = (0.05 if link == "log" else 0.12, 0.1)
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        a = cl.adjust_chart(y[:n], {q: v[:n] for q, v in p.items()}, family, sd if method == "eb" else None, method, level, mu_link=link)
                    s, i, at = cl.chart_score(a, y, p), cl.chart_interval(a, p), cl.site_params(a, p)
                    cases.append([k, family, method, link, repr(level), n, *(repr(float(v)) for v in (*sd, a.mu_shift, a.sigma_shift, a.cutoff)),
                                  "" if a.loglik is None else repr(a.loglik)])
                    for j in range(m):
                        people.append([k, repr(float(y[j])), *(repr(float(v[j])) for v in par), *([""] if len(par) == 3 else []),
                                       *(repr(float(v[j])) for v in (s["centile"], s["z"])), int(s["flagged"][j]),
                                       *(repr(float(v[j])) for v in (i["lower"], i["upper"], at["mu"], at["sigma"]))])
    for folder in OUT:
        for name, head, rows in (("cases.csv", "case,family,method,mu_link,level,n,sd_mu,sd_sigma,mu_shift,sigma_shift,cutoff,loglik", cases),
                                 ("people.csv", "case,y,mu,sigma,nu,tau,centile,z,flagged,lower,upper,site_mu,site_sigma", people)):
            with open(folder / name, "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(head.split(","))
                w.writerows(rows)
    print(len(cases), "cases,", len(people), "people")


if __name__ == "__main__":
    main()
