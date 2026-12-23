"""Made-up files with the same names, columns and codes as the real ones, and known answers, to test analyze.py.

Run: python3 made_up_data.py. Takes about a minute. No real data are read.
"""
import sys
import tempfile
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

import analyze
from breakeven import *
from get_data import FS, outline

REGIONS = [f"region{i}" for i in range(34)]


def brains(folder, ids, size, own, rng):
    """FreeSurfer tables whose four simple measures are `own` plus head size."""
    folder.mkdir(parents=True)
    n = len(ids)
    area = 170_000 + 15_000 * own[:, 0]
    thick = 2.5 + 0.08 * own[:, 1]
    left = 0.5 + 0.01 * rng.normal(size=n)                  # share of the area in the left hemisphere
    shift = 0.02 * rng.normal(size=n)
    for h, part, move in (("lh", left, shift), ("rh", 1 - left, -shift * left / (1 - left))):
        a = pd.DataFrame(area[:, None] * part[:, None] / 34 * (1 + 0.1 * rng.normal(size=(n, 34))),
                         columns=[f"{h}_{r}_area" for r in REGIONS])
        a[f"{h}_WhiteSurfArea_area"], a["BrainSegVolNotVent"], a["eTIV"] = area * part, 1.0, 1.0
        t = pd.DataFrame(thick[:, None] + 0.15 * rng.normal(size=(n, 34)), columns=[f"{h}_{r}_thickness" for r in REGIONS])
        t[f"{h}_MeanThickness_thickness"], t["BrainSegVolNotVent"], t["eTIV"] = thick + move, 1.0, 1.0
        for m, x in (("area", a), ("thickness", t)):
            x.insert(0, f"{h}.aparc.{m}", ids)
            x.to_csv(folder / f"data-cortical_type-aparc_measure-{m}_hemi-{h}.tsv", sep="\t", index=False)
    v = pd.DataFrame({"Measure:volume": ids})
    for s in analyze.SUBCORTICAL:
        for side in ("Left", "Right"):
            v[f"{side}-{s}"] = 5000 + 400 * own[:, 2] + 300 * rng.normal(size=n)
    v["SubCortGrayVol"], v["CerebralWhiteMatterVol"] = 60_000 + 4000 * own[:, 2], 470_000 + 50_000 * own[:, 3]
    v.to_csv(folder / FS[0], sep="\t", index=False)


def adults(folder, n, share, big, rng):
    """The scan explains `share` of what the cheap measures leave over."""
    ids = [f"sub-{i:04d}" for i in range(1, n + 1)]
    male, size = rng.integers(0, 2, n), rng.normal(size=n)
    noise = 0.6 * size[:, None] + 0.8 * rng.normal(size=(n, 4))
    edu = rng.choice(3 if big else 2, n)
    neo = np.round(33 + 7 * rng.normal(size=(n, 5)))
    left = noise.sum(1) / np.sqrt(4 * 0.64 + 16 * 0.36)
    y = 200 + 40 * (0.6 * edu + 0.03 * neo[:, 2] + np.sqrt(share) * left + np.sqrt(1 - share) * rng.normal(size=n))
    t = pd.DataFrame({"participant_id": ids, "age": rng.uniform(19, 26, n).round(2),
                      "BMI": np.round(18 + rng.gamma(4, 1.2, n))})
    t[analyze.NEO] = neo
    if big:
        t["sex"], t["education_level"] = np.where(male, "male", "female"), np.array(["low", "medium", "high"])[edu]
        t["background_SES"], t["STAI_T"] = rng.integers(4, 13, n) / 2, np.round(40 + 9 * rng.normal(size=n))
        t["IST_intelligence_total"] = y
        t.loc[0, "IST_intelligence_total"], t.loc[1, "STAI_T"], t.loc[2, "BMI"] = np.nan, np.nan, 0
    else:
        t["sex"], t["education_category"] = np.where(male, "M", "F"), np.array(["applied", "academic"])[edu]
        t["raven_score"] = y
        t.loc[0, "sex"] = np.nan
    folder.mkdir(parents=True)
    t.to_csv(folder / "participants.tsv", sep="\t", index=False, na_rep="n/a")
    brains(folder / "derivatives/fs_stats", ids, size, noise + np.c_[male, 0 * male, 0.8 * male, male], rng)


def stroke(root, n, share, rng):
    """Bigger strokes are likelier to have a Rankin score. Returns the volumes, to check the outlines are read right."""
    ids = [f"sub-{i}" for i in range(1, n + 1)]
    voxel = np.array([1.5, 1.5, 4.0])
    count = np.minimum(np.floor(rng.lognormal(5, 1.6, n)), 60_000).astype(int)
    count[:3] = 0
    x = np.log1p(count * voxel.prod() / 1000)
    z = (x - x.mean()) / x.std()
    nihss = np.clip(np.round(rng.gamma(1.2, 5, n) * np.exp(0.4 * z)), 0, 35)
    left = z - np.polyval(np.polyfit(nihss, z, 1), nihss)
    noise = rng.normal(size=n)
    y = 2 + 0.1 * nihss + np.sqrt(share) * left / left.std() + np.sqrt(1 - share) * noise
    age = rng.integers(30, 95, n)
    t = pd.DataFrame({"participant_id": ids, "sex": rng.choice(["M", "F"], n), "age": [str(a) if a < 89 else "89+" for a in age],
                      "nihss": nihss, "gs_rankin_6isdeath": y})
    t.loc[rng.random(n) > 1 / (1 + np.exp(-0.7 - 0.5 * z)), "gs_rankin_6isdeath"] = np.nan
    t.loc[5, ["sex", "age", "nihss"]] = np.nan
    (root / "ds004889").mkdir()
    t.to_csv(root / "ds004889/participants.tsv", sep="\t", index=False, na_rep="n/a")
    turn = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])     # a rotated image, so the volume can't come from the diagonal
    for s, c in zip(ids[:-4], count):                       # the last four have no outline
        a = np.zeros((60, 50, 20), np.uint8)
        a.flat[rng.choice(a.size, c, replace=False)] = 1
        f = root / outline(s)
        f.parent.mkdir(parents=True)
        nib.save(nib.Nifti1Image(a, np.block([[turn * voxel, np.zeros((3, 1))], [np.zeros(3), 1]])), f)
    return pd.Series(x, ids)


def near(what, got, want, by):
    print(f"{'ok  ' if abs(got - want) <= by else 'FAIL'} {what}: {got:.4f}, should be {want:.4f} (within {by})")
    return abs(got - want) <= by


if __name__ == "__main__":
    rng, ok = np.random.default_rng(1), []
    analyze.DRAWS, analyze.BOOT = 300, 200
    for share, n in ((0.10, 6000), (0.0, 6000)):            # many people, so chance can't hide a mistake
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adults(root / "ds003097", n, share, True, rng)
            adults(root / "ds002785", n, share, False, rng)
            adults(root / "ds002790", 224, share, False, rng)
            x = stroke(root, 2000, share, rng)
            r = analyze.run(root, root / "results")
            seen = analyze.soop(root / "ds004889")
            main = r["main"].set_index(["outcome", "budget"])
            ok += [near("people, intelligence", main.people["intelligence", SMALL], n - 3, 0),
                   near("people, PIOP1", r["other_people"].people[0], n - 1, 0),
                   near("people with an outline", len(seen), 2000 - 4 - 1, 0),
                   near("largest error in log volume", (seen.log_stroke - x[seen.index]).abs().max(), 0, 1e-6),
                   near("oldest age", seen.age.max(), 89, 0),
                   near("share, intelligence", main.share["intelligence", SMALL], share, 0.02),
                   near("share, PIOP1", r["other_people"].share[0], share, 0.02),
                   near("share, stroke", main.share["stroke", SMALL], share, 0.03),
                   near("share, stroke, weighted", r["stroke_weighted"].share[0], share, 0.04),
                   near("ordinary line, PIOP", r["other_people"].worth_line[0], 0.067, 0.0005),
                   near("ordinary line, intelligence", main.worth_line["intelligence", SMALL], 0.0785, 0.0001)]
            s = r["small_studies"].set_index(["design", "method"])
            ok += [near(f"small studies, {d}, against the formula", s.r2_new_people[d, "ordinary"], s.formula[d, "ordinary"], 0.012)
                   for d in ("cheap", "simple scan")]
            v = main.verdict
            want = ("worth it", "worth it") if share else ("skip", "skip or unclear")
            got = (v["intelligence", SMALL], v["intelligence", LARGE])
            ok.append(all(g in w for g, w in zip(got, want)))
            print("ok  " if ok[-1] else "FAIL", f"verdicts at a share of {share}: {got}")
            for k, t in r.items():
                print(f"\n{k}\n{t.round(4).to_string(index=False)}")
    sys.exit(0 if all(ok) else "A check failed")
