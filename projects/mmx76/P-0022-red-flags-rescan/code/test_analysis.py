"""Tests on made-up people only: python3 test_analysis.py    (about a minute)"""
import io, pathlib, sys, tarfile, tempfile
import numpy as np
from scipy.stats import t as student
sys.path[:0] = [str(pathlib.Path(__file__).parent), str(pathlib.Path(__file__).parent / "simulated")]
import analysis as A, precision as P, read_stats as R


def made_up(rng, n=(48, 36, 41, 36, 49), regions=68, r=(.93, .90), spread=.18):
    sc = np.repeat([[1, 1], [2, 2], [0, 1], [0, 2], [1, 3]], n, axis=0); swap = rng.random(len(sc)) < .4; sc[swap] = sc[swap, ::-1]  # either order, as in the study
    P.REGIONS, P.SPREAD = regions, np.exp(.35 * A.norm.ppf((np.arange(regions) + .5) / regions)); same = sc[:, 0] == sc[:, 1]
    z = P.people(rng, len(sc), np.where(same[:, None], P.rhos(r[0]), P.rhos(r[1])), 0); age, male = rng.integers(20, 61, len(sc)).astype(float), rng.random(len(sc)) < .5
    scale, off = np.exp(spread * rng.standard_normal((4, regions))), .1 * rng.standard_normal((4, regions))
    y = 2.6 - .004 * age[:, None] + .12 * np.stack([scale[sc[:, v]] * z[v] for v in (0, 1)]) + np.stack([off[sc[:, v]] for v in (0, 1)])
    return y, sc, age, male


def brute(y, sc, age, male, average=True, spread=True):
    """The plan's words, one person and one region at a time."""
    n = len(age); a = (age - 40) / 10; X = np.column_stack([np.ones(n), a, a ** 2, male]); z = np.empty(y.shape)
    for k in range(y.shape[2]):
        for i in range(n):
            o = np.arange(n) != i; moved = o & (sc[:, 0] != sc[:, 1]); E = np.eye(4)
            avg = np.linalg.lstsq(E[sc[moved, 0]] - E[sc[moved, 1]], y[0, moved, k] - y[1, moved, k], rcond=None)[0] if average else np.zeros(4)
            adj = np.stack([y[v, :, k] - avg[sc[:, v]] for v in (0, 1)]); b = np.linalg.lstsq(np.vstack([X[o], X[o]]), np.concatenate(adj[:, o]), rcond=None)[0]
            e = adj - X @ b; logs = np.zeros(4)
            if spread:
                ratio = {}
                for s, t in A.LINKS:
                    pair = [j for j in range(n) if o[j] and set(sc[j]) == {s, t}]; at = lambda q: sum(e[list(sc[j]).index(q), j] ** 2 for j in pair)
                    ratio[s, t] = .5 * np.log(at(s) / at(t))
                logs = np.array([0, -ratio[0, 1], -ratio[0, 2], -ratio[0, 1] - ratio[1, 3]]); logs -= logs.mean()
            z[:, i, k] = e[:, i] / np.exp(logs[sc[i]])
    return z


def brute_flags(z):
    z = np.round(z, 9); f = np.zeros(z.shape, int)
    for k in range(z.shape[2]):
        for i in range(z.shape[1]):
            o = np.sort(np.delete(z[:, :, k], i, 1).ravel()); M = len(o); pos = .025 * (M + 1); j = int(pos); w = pos - j
            lo, hi = round(o[j - 1] + w * (o[j] - o[j - 1]), 9), round(o[M - j] + w * (o[M - j - 1] - o[M - j]), 9)
            f[:, i, k] = [1 if v > hi else -1 if v < lo else 0 for v in z[:, i, k]]
    return f


def close(name, gap, tol):
    print(f"{'ok  ' if gap <= tol else 'FAIL'} {name}: {gap:.1e} (allowed {tol:.0e})"); return gap <= tol


def fake_scan(folder, name, thick, area, volumes, etiv, holes, regions, zero=()):
    """A tar.gz laid out like FreeSurfer's, with made-up numbers."""
    files = {"scripts/build-stamp.txt": R.BUILD + "\n"}
    for h, side in enumerate(R.SIDES):
        files[f"stats/{side}.aparc.stats"] = "# Title made up\n# ColHeaders StructName NumVert SurfArea GrayVol ThickAvg ThickStd MeanCurv GausCurv FoldInd CurvInd\n" + "".join(
            f"{r} 100 {area[h, j]:.6f} 1 {0 if (h, j) in zero else thick[h, j]:.9f} .5 .1 .02 1 1\n" for j, r in enumerate(regions))
    files["stats/aseg.stats"] = "".join(f"# Measure {s}SurfaceHoles, {s}SurfaceHoles, Number of defect holes in {s} surfaces prior to fixing, {h}, unitless\n" for s, h in zip(R.SIDES, holes)) + \
        f"# Measure EstimatedTotalIntraCranialVol, eTIV, Estimated Total Intracranial Volume, {etiv:.6f}, mm^3\n# ColHeaders  Index SegId NVoxels Volume_mm3 StructName normMean normStdDev normMin normMax normRange  \n" + \
        "".join(f"  {i + 1} {i + 4} 100 {v:.6f} {s} 1 1 1 1 1\n" for i, (s, v) in enumerate(zip(R.STRUCTURES, volumes)))
    with tarfile.open(folder / f"{name}.tar.gz", "w:gz") as t:
        for k, v in files.items(): m = tarfile.TarInfo(f"{name}/{k}"); m.size = len(v.encode()); t.addfile(m, io.BytesIO(v.encode()))


if __name__ == "__main__":
    rng, good = np.random.default_rng(20261224), []
    # 1. scores, flags, shares and intervals against the plan done by hand
    y, sc, age, male = made_up(rng, (14, 10, 12, 10, 14), 4); X = A.design(age, male)
    for how in ({}, dict(spread=False), dict(average=False, spread=False)):
        good.append(close(f"scores {how or 'main'}", abs(A.scores(y, sc, X, **how) - brute(y, sc, age, male, **how)).max(), 1e-9))
    z = A.scores(y, sc, X); f = A.quantile_flags(z); good.append(close("flags, number that differ", np.sum(f != brute_flags(z)), 0))
    m, d = A.counts(f); by_hand = [[2 * sum(f[0, i, k] == f[1, i, k] != 0 for k in range(4)), sum(f[v, i, k] != 0 for v in (0, 1) for k in range(4))] for i in range(len(age))]
    good.append(close("counts", abs(np.column_stack([m, d]) - by_hand).max(), 0))
    good.append(close("interval, against the simulation code", abs(np.array(A.interval(m, d)) - P.interval(m, d)).max(), 1e-12))
    S = np.array([[np.std(np.delete(z[:, :, k], i, 1), ddof=1) for k in range(4)] for i in range(len(age))]); sd = np.array([[np.sqrt(np.sum((x := np.delete(z[:, :, k], i, 1).ravel()) ** 2) / (len(x) - 1) - len(x) / (len(x) - 1) * x.mean() ** 2) for k in range(4)] for i in range(len(age))])
    good.append(close("standard scores", max(abs(A.standard_scores(z) - z / S).max(), abs(S - sd).max()), 1e-9))
    # 2. the same scores as the simulation code when every pair is scanned in one order
    y1, sc1, age1, male1 = made_up(rng); order = np.argsort(sc1, 1); y1 = np.take_along_axis(y1, order.T[:, :, None], 0); sc1 = np.sort(sc1, 1); a = (age1 - 40) / 10
    good.append(close("scores, against the simulation code", abs(A.scores(y1, sc1, A.design(age1, male1)) - P.scores(y1, sc1, np.column_stack([np.ones(len(a)), a, a ** 2, male1]))).max(), 1e-9))
    # 3. intraclass correlation: Shrout and Fleiss (1979) form by a two-way analysis of variance
    x = rng.standard_normal((40, 1)) + .5 * rng.standard_normal((40, 2)) + [0, .3]; n = 40; ss = lambda e: (e ** 2).sum()
    total, r_, c_ = ss(x - x.mean()), 2 * ss(x.mean(1) - x.mean()), n * ss(x.mean(0) - x.mean()); mr, mc, me = r_ / (n - 1), c_, (total - r_ - c_) / (n - 1)
    good.append(close("intraclass correlation", abs(A.icc_a1(x.T) - (mr - me) / (mr + me + 2 * (mc - me) / n)), 1e-12))
    big = rng.standard_normal((400000, 1)) * np.sqrt(.8) + rng.standard_normal((400000, 2)) * np.sqrt(.2); good.append(close("intraclass correlation, true value 0.8", abs(A.icc_a1(big.T) - .8), 3e-3))
    c = 1.959964; good.append(close("share from measurement error alone", abs(A.expected_share(big.T[:, :, None]) - (((big > c).all(1) | (big < -c).all(1)).mean() / (abs(big) > c).mean())), .01))
    # 4. files to results: made-up FreeSurfer files, one region missing in one scan, two poor scans, one person without a second scan
    y, sc, age, male = made_up(rng); n = len(age); regions = [f"region{j:02d}" for j in range(34)]; holes = rng.integers(5, 40, (2, n, 2)); holes[0, 3] = holes[1, 100] = 400
    area, vol, etiv = 1000 * np.exp(.1 * (y - 2.5)), 4000 + 500 * (y[:, :, :16] - 2.5), 1.5e6 + 1.3e5 * rng.standard_normal((2, n))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); (tmp / "stats").mkdir()
        with open(tmp / "participants.tsv", "w") as f:
            f.write("participant_id\tsex\tage\tscanner_ses-1\tscanner_ses-2\n")
            for i in range(n + 1): j = min(i, n - 1); f.write(f"sub-{i:03d}\t{'M' if male[j] else 'F'}\t{age[j]:.0f}\t{'ABCO'[sc[j, 0]]}\t{'ABCO'[sc[j, 1]]}\n")
        for i in range(n):
            for v in (0, 1): fake_scan(tmp / "stats", f"sub-{i:03d}_ses-{v + 1}_rec-norm", y[v, i].reshape(2, 34), area[v, i].reshape(2, 34), vol[v, i], etiv[v, i], holes[v, i], regions, {(0, 5)} if (i, v) == (7, 1) else ())
        got = R.read(tmp / "stats", tmp / "participants.tsv")
    want = y.copy(); want[1, 7, 5] = np.nan
    good += [close("thickness read back", np.nanmax(abs(got["thickness"] - want)) + (np.isnan(got["thickness"]) != np.isnan(want)).sum(), 1e-8), close("volumes and head size read back", abs(got["volume"] - vol[:, :, np.argsort(R.STRUCTURES)]).max() + abs(got["head"].T - etiv).max(), 1e-5),
             close("scanners, ages, quality read back", abs(got["scanner"] - sc).max() + abs(got["age"] - age).max() + abs(got["quality"].T - (2 - 2 * holes.mean(2))).max(), 0),
             close("poor scans found: people 3 and 100", len({3, 100} ^ set(np.where(A.poor_quality(got["quality"], got["scanner"]).any(1))[0])), 0)]
    got["thickness_names"] = np.array([x.replace("region04", "entorhinal") for x in got["thickness_names"]])
    rows = A.analyze(got); table = {(r[0], r[1]): r for r in rows}
    o = np.array([i for i in range(n) if i not in (3, 100)]); parts = np.zeros((2, n), int); keep = np.array([i for i in o if i != 7])
    for cols, who in ((np.array([k for k in range(68) if k != 5]), o), (np.array([5]), keep)):
        fl = brute_flags(A.scores(y[:, who][:, :, cols], sc[who], A.design(age[who], male[who]))); mm, dd = A.counts(fl); parts[0, who] += mm; parts[1, who] += dd
    for g, w in zip(A.GROUPS, (sc[o, 0] == sc[o, 1], sc[o, 0] != sc[o, 1])):
        good.append(close(f"whole run, {g}", abs(np.array(table["main", g][2:5]) - P.interval(parts[0, o][w], parts[1, o][w])).max(), 1e-9))
    print("\n".join("\t".join(f"{x:.3f}" if isinstance(x, float) else str(x) for x in r) for r in rows)); print(sum(good), "of", len(good), "checks passed"); sys.exit(not all(good))
