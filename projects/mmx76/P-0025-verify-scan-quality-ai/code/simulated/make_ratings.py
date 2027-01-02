"""Made-up ratings and AI scores, with as many scans of each kind as in the real table. No real scan plays a part."""
import numpy as np
import pandas as pd

COUNTS = {"Pass": 1386, "Artifact": 815, "Fail": 129}


def ratings(rng, path):
    q = rng.permutation(np.repeat(list(COUNTS), list(COUNTS.values()))); n = len(q)
    d = pd.DataFrame(dict(participant_id=[f"MADEUP{i:05d}" for i in range(n + 6)], session_id=rng.choice(["siteA", "siteB"], n + 6),
                          qc_determination=list(q) + ["Pass"] * 4 + ["Fail", "Artifact"], t1_duplicate_qc=["Include"] * n + ["Exclude"] * 6))
    d.sample(frac=1, random_state=1).to_csv(path, sep="\t", index=False)


def scores(rng, chosen, missed=.1, flagged=.18):
    wrong = rng.random(len(chosen)) < np.where(chosen.qc_determination == "Fail", missed, flagged); bad = chosen.qc_determination == "Fail"
    hi = np.where(bad, ~wrong, wrong); return pd.DataFrame(dict(id=chosen.participant_id, share_flagged=np.where(hi, .51 + .4 * rng.random(len(hi)), .5 * rng.random(len(hi)))))
