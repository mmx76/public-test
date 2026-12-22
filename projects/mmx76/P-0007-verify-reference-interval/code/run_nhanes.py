"""Main NHANES analysis. Run only after the plan is merged. Writes one row per transfer."""
import sys

import pandas as pd

import nhanes_data as nd
import transfers as tr

STEPS = {"T1": ("2013-2014", "2015-2016"), "T2": ("2015-2016", "2017-2018"), "T3": ("2017-2018", "2021-2023")}


def table(samples, weighted=True, converted=False):
    rows = []
    for t, (a, b) in STEPS.items():
        for name, col in nd.ANALYTES.items():
            for sex in ("female", "male"):
                s, g = samples[a], samples[b]
                s, g = s[s.sex == sex], g[g.sex == sex]
                lim = None
                if converted:
                    x = s[s[col].notna() & (s.w > 0)]
                    lim = tuple(nd.convert(t, name, v) for v in tr.interval(x[col].to_numpy(), x.w.to_numpy()))
                    if lim[0] is None:
                        continue
                r = tr.transfer(s, g, col, limits=lim, weighted=weighted)
                if r:
                    rows.append(dict(transfer=t, analyte=name, sex=sex, **r, **tr.checks(r["total"])))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = sys.argv[1]
    S = {c: nd.sample(c) for c in nd.CYCLES}
    main = table(S)
    main.to_csv(f"{out}/nhanes_transfers.tsv", sep="\t", index=False, float_format="%.5g")
    table(S, converted=True).to_csv(f"{out}/nhanes_converted.tsv", sep="\t", index=False, float_format="%.5g")
    table(S, weighted=False).to_csv(f"{out}/nhanes_unweighted.tsv", sep="\t", index=False, float_format="%.5g")
    M = {c: nd.sample(c, no_medicines=True) for c in nd.CYCLES}
    table(M).to_csv(f"{out}/nhanes_no_medicines.tsv", sep="\t", index=False, float_format="%.5g")
    print("H1", tr.median_need(main, "analyte"))
    print("H2", tr.analyzer_change(main))
