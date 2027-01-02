"""Which scans the AI reads. Input: the public table of human ratings, at the commit named in the plan. No AI output is used.

Usage: python scans.py study-HBN_desc-T1_qc.tsv /folder/outside/the/repository/scans.csv
"""
import sys

import numpy as np
import pandas as pd

SEED, GOOD, BORDERLINE = 20270102, 400, 200


def choose(path):
    "every clearly bad scan, plus a random 400 good and 200 borderline ones, in random order"
    d = pd.read_csv(path, sep="\t"); d = d[d.t1_duplicate_qc == "Include"].sort_values("participant_id")
    assert d.participant_id.is_unique and set(d.qc_determination) == {"Pass", "Artifact", "Fail"}
    counts = d.qc_determination.value_counts().to_dict(); rng = np.random.default_rng(SEED)
    take = [d[d.qc_determination == "Fail"]] + [d[d.qc_determination == q].iloc[rng.choice(counts[q], min(n, counts[q]), replace=False)]
                                                for q, n in (("Pass", GOOD), ("Artifact", BORDERLINE))]
    s = pd.concat(take)[["participant_id", "session_id", "qc_determination"]]
    return s.iloc[rng.permutation(len(s))].reset_index(drop=True), counts


if __name__ == "__main__":
    s, counts = choose(sys.argv[1]); s.to_csv(sys.argv[2], index=False); print(counts); print(s.qc_determination.value_counts())
