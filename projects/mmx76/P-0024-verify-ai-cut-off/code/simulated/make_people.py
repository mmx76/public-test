"""Made-up people in the layout of the published file. No real score or accuracy is used."""
import numpy as np
import pandas as pd


def people(rng, n=23900, share_tb=.153, month_sd=0., apart=1.6, rho=.7, lasts=1):
    "month_sd: how far the scores of people with TB move over time, in SDs of the score; lasts: months until the next move"
    date = np.sort(rng.integers(0, 870, n)); month = date // 30
    tb = (rng.random(n) < share_tb).astype(int); shift = rng.normal(0, month_sd, 40)[month // lasts] * tb
    base = rng.normal(size=n); d = pd.DataFrame({"date": pd.Timestamp("2014-05-15") + pd.to_timedelta(date, "D"), "tb": tb})
    for i, v in enumerate(("CAD4TB 6", "CAD4TB 7", "qXR 2", "qXR 3")):
        z = np.sqrt(rho) * base + np.sqrt(1 - rho) * rng.normal(size=n) + apart * tb + shift - .3 * (i % 2)
        d[v] = np.round(100 / (1 + np.exp(-z)), 1)
    return d


def as_file(d, rng, path):
    "the same people as a file like the published one, with some repeated and unusable rows"
    f = pd.DataFrame({"PID_OMRS": [f"X{i}" for i in range(len(d))], "Radiology.Result": "X-Ray Normal", "Result.Date": d.date.dt.strftime("%Y-%m-%d"),
                      "Age": 40, "Xpert2Outcome_num": d.tb, "CAD4TBv6": d["CAD4TB 6"], "CAD4TBv7": d["CAD4TB 7"], "qXRv2": d["qXR 2"], "qXRv3": d["qXR 3"], "Gender": "never read"})
    f.loc[0, "Age"] = 9; f.loc[1, "Radiology.Result"] = "Image Unclear"; f.loc[2, "CAD4TBv6"] = -1
    f["Result.Date"] = f["Result.Date"].astype(object); f.loc[6, "Result.Date"] = None; clash = f.iloc[[5]].assign(qXRv3=1.23)
    pd.concat([f, f.iloc[[3, 4]], clash]).sample(frac=1, random_state=1).to_csv(path, index=False)
