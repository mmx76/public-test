"""The simulated streams of section 5. Written by AI (Claude).

This is the study itself, so it refuses to run until the plan is merged:
    python3 simulate.py --plan-merged --out <folder outside the repository>
"""
import argparse, os, sys
from multiprocessing import Pool
import numpy as np
import learn
from truth import AgeSex, Normal, size_of_change

SEED, REPS, REPS_REFIT = 20261223, 10_000, 2_000
UNWELL = 2.0
TRUTHS = ["no_covariates", "normal", "skewed"]      # the last two have age and sex


def make_truth(name, slope=0.2):
    return Normal() if name == "no_covariates" else AgeSex(name, slope)

# name: samples before, samples after, and what happens
CASES = {
    "healthy": dict(before=1000, after=0),
    "contaminated_20": dict(before=1000, after=0, share=.20),
    "contaminated_05": dict(before=1000, after=0, share=.05),
    "contaminated_10": dict(before=1000, after=0, share=.10),
    "contaminated_50": dict(before=1000, after=0, share=.50),
    "contaminated_20_both_ways": dict(before=1000, after=0, share=.20, both=True),
    "change_20": dict(before=200, after=500, kind="shift", rate=.20),
    "change_15": dict(before=200, after=500, kind="shift", rate=.15),
    "change_40": dict(before=200, after=500, kind="shift", rate=.40),
    "spread_up": dict(before=200, after=500, kind="spread", rate=.20),
    "spread_down": dict(before=200, after=500, kind="spread", size=.75),
    "change_20_gradual": dict(before=200, after=500, kind="shift", rate=.20, over=200),
    "change_20_late": dict(before=500, after=500, kind="shift", rate=.20),
}
METHODS = {
    "fixed": dict(rule="fixed"),
    "conformal_all": dict(rule="all"),
    "conformal_window": dict(rule="window"),
    "conformal_restart": dict(rule="restart"),
    "refit_all": dict(rule="all", how="refit"),
    "refit_window": dict(rule="window", how="refit"),
    "refit_restart": dict(rule="restart", how="refit"),
    "window_39": dict(rule="window", window=39),
    "window_119": dict(rule="window", window=119),
    "window_199": dict(rule="window", window=199),
    "restart_200": dict(rule="restart", alarm=200.0),
    "restart_5000": dict(rule="restart", alarm=5000.0),
    "drop_all": dict(rule="all", drop_flagged=True),
    "drop_window": dict(rule="window", drop_flagged=True),
    "drop_restart": dict(rule="restart", drop_flagged=True),
}


def states(case, truth):
    """Shift and spread that apply to each sample; one more entry for the person after the last sample."""
    n = case["before"] + case["after"]
    shift, spread = np.zeros(n + 1), np.ones(n + 1)
    if "kind" in case:
        size = case.get("size") or size_of_change(case["rate"], case["kind"], truth)
        t = np.arange(n + 1) - case["before"]
        part = np.clip((t + 1) / case["over"], 0, 1) if "over" in case else (t >= 0).astype(float)
        if case["kind"] == "shift":
            shift = size * part
        else:
            spread = 1 + (size - 1) * part
    return shift, spread


def unwell_moves(case, rng, n):
    if "share" not in case:
        return np.zeros(n)
    side = np.where(rng.random(n) < .5, -1, 1) if case.get("both") else 1
    return UNWELL * side * (rng.random(n) < case["share"])


def draw(case, truth, rng, full=False):
    shift, spread = states_cached(case, truth)
    n = len(shift) - 1
    move = unwell_moves(case, rng, n)
    if isinstance(truth, Normal):
        return truth.draw(rng, n, shift[:-1] + move, spread[:-1])
    return truth.draw(rng, n, shift[:-1], spread[:-1], move, full=full)


_cache = {}
def states_cached(case, truth):
    key = (repr(case), id(truth))
    if key not in _cache:
        _cache[key] = states(case, truth)
    return _cache[key]


def tails(case, truth, c, unwell=0.0):
    """Exact shares below and above, for the person who comes after t samples. c is (..., n + 1, 2)."""
    shift, spread = states_cached(case, truth)
    if isinstance(truth, Normal):
        return truth.outside(c, shift + unwell, spread)
    lo, hi = np.empty(c.shape[:-1]), np.empty(c.shape[:-1])
    pairs = np.column_stack([shift, spread])
    for pair in np.unique(pairs, axis=0):
        at = np.all(pairs == pair, axis=1)
        key = ("table", id(truth), *pair, unwell)
        if key not in _cache:
            _cache[key] = truth.table(pair[0], pair[1], unwell)
        lo[..., at], hi[..., at] = _cache[key](c[..., at, :])
    return lo, hi


def one_stream(case, truth, rng, methods):
    """The corrections of every method along one stream, and what the monitors did."""
    lo, hi, score = draw(case, truth, rng)
    v = rng.random(len(lo))
    start = truth.start
    out, alarms = {}, {}
    for name in methods:
        if name == "track":
            out[name] = learn.track(lo, hi, start, learn.STEP * truth.step_sd)
        else:
            kw = METHODS[name] if name != "known" else dict(rule="all", known=case["before"])
            out[name], alarms[name], _ = learn.run_stream(lo, hi, score, v, start=start, **kw)
    return out, alarms


# ---- refitted quantiles with age and sex: refitted on every 10th sample ----------------------------
def refit_grid(n):
    return np.unique(np.concatenate([[learn.MIN_N], np.arange(30, n + 1, 10)]))


def one_refit_stream(case, truth, rng, rules=("all", "window", "restart")):
    """Limits on the age and sex grid after each sample count in refit_grid, by rule. Also conformal ones."""
    lo, hi, score, age, sex, y = draw(case, truth, rng, full=True)
    v = rng.random(len(lo))
    X, G = learn.design(age, sex), learn.design(truth.gx, truth.gs)
    grid = refit_grid(len(lo))
    out = {}
    for rule in rules:
        c, _, first = learn.run_stream(lo, hi, score, v, rule, truth.start)
        fit = np.empty((len(grid), 2, len(G)))
        for i, t in enumerate(grid):
            idx = slice(first[t], t)
            for j, tau in enumerate((.025, .975)):
                fit[i, j] = G @ learn.quantile_regression(X[idx], y[idx], tau)
        out["refit_xy_" + rule], out["conformal_" + rule] = fit, c[grid]
    return grid, out


# ---- summaries -----------------------------------------------------------------------------------
def summarise(lo, hi):
    """lo, hi: streams by position. Averages, the band that holds 90% of streams, and the distance from 5%."""
    r = lo + hi
    q = np.quantile(r, [.05, .95], axis=0)
    return dict(average=r.mean(0), average_se=r.std(0) / np.sqrt(len(r)), band_low=q[0], band_high=q[1], distance=np.abs(r - .05).mean(0),
                doubled=(r > learn.TOO_HIGH).mean(0),
                below=lo.mean(0), above=hi.mean(0))


def close_from(average, cutoff=learn.TOO_HIGH):
    """Smallest index from which the average stays at or below the cutoff; None if it never does."""
    bad = np.flatnonzero(np.asarray(average) > cutoff)
    if len(bad) == 0:
        return 0
    return None if bad[-1] == len(average) - 1 else int(bad[-1] + 1)


def close_range(average, average_se, grid):
    """Sample count at which the average rate gets close, with the counts for the two ends of its 95% interval."""
    at = [close_from(np.asarray(average) + z * np.asarray(average_se)) for z in (0, -1.96, 1.96)]
    return tuple(None if i is None else int(grid[i]) for i in at)


def _work(a):
    case_name, truth_name, seed, reps = a
    truth = make_truth(truth_name)
    case, rng = CASES[case_name], np.random.default_rng(seed)
    names = list(METHODS) + ["track"] + (["known"] if "kind" in case else [])
    if truth_name != "no_covariates":           # with age and sex, refitting is quantile regression, run separately
        names = [m for m in names if not m.startswith("refit")]
    keep = {m: [] for m in names}
    log = []
    for r in range(reps):
        c, al = one_stream(case, truth, rng, names)
        for m in names:
            keep[m].append(c[m])
        log += [(m, *a) for m, x in al.items() for a in x]
    return {m: np.array(x, np.float32) for m, x in keep.items()}, log


def _work_refit(a):
    """Quantile regression with age and sex. Returns exact shares below and above, by stream and grid point."""
    case_name, noise, seed, reps = a
    truth = AgeSex(noise, slope=0.4 if case_name == "other_slope" else 0.2)
    case, rng = CASES["healthy" if case_name == "other_slope" else case_name], np.random.default_rng(seed)
    shift, spread = states_cached(case, truth)
    L, U = truth.borrowed(truth.gx, truth.gs)
    groups = {"": None}
    if case_name == "other_slope":
        groups.update({"/age_20_40": truth.gx < 40, "/age_40_60": (truth.gx >= 40) & (truth.gx < 60),
                       "/age_60_80": truth.gx >= 60})
    out = {}
    for _ in range(reps):
        grid, res = one_refit_stream(case, truth, rng)
        for rule, x in res.items():
            if rule.startswith("conformal"):
                x = np.stack([x[:, :1] + L, x[:, 1:] + U], axis=1)
            for g, where in groups.items():
                out.setdefault(rule + g, []).append(
                    [truth.outside_xy(x[i, 0], x[i, 1], shift[t], spread[t], where=where) for i, t in enumerate(grid)])
    return grid, {k: np.array(x) for k, x in out.items()}


def main_refit(a):
    chunks = 100
    names = list(CASES) + ["other_slope"]
    seeds = np.random.SeedSequence([SEED, 1000 + names.index(a.case), TRUTHS.index(a.truth)]).spawn(chunks)
    with Pool() as pool:
        parts = pool.map(_work_refit, [(a.case, a.truth, s, REPS_REFIT // chunks) for s in seeds], chunksize=1)
    res = {"grid": parts[0][0]}
    for k in parts[0][1]:
        x = np.concatenate([p[1][k] for p in parts])
        res.update({f"{k}/{n}": v for n, v in summarise(x[..., 0], x[..., 1]).items()})
    np.savez_compressed(os.path.join(a.out, f"{a.case}_{a.truth}_refit.npz"), **res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true", help="the pre-registration is merged and locked")
    ap.add_argument("--out", required=True)
    ap.add_argument("--case", choices=list(CASES) + ["other_slope"], required=True)
    ap.add_argument("--truth", choices=TRUTHS, required=True)
    ap.add_argument("--refit", action="store_true", help="refitted quantiles with age and sex, on every 10th sample")
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    os.makedirs(a.out, exist_ok=True)
    if a.refit or a.case == "other_slope":
        if a.truth == "no_covariates":
            sys.exit("Quantile regression with age and sex needs --truth normal or skewed.")
        return main_refit(a)
    chunks = 100
    seeds = np.random.SeedSequence([SEED, list(CASES).index(a.case), TRUTHS.index(a.truth)]).spawn(chunks)
    with Pool() as pool:
        parts = pool.map(_work, [(a.case, a.truth, s, REPS // chunks) for s in seeds], chunksize=1)
    truth = make_truth(a.truth)
    case, res = CASES[a.case], {}
    for m in parts[0][0]:
        c = np.concatenate([p[0][m] for p in parts])
        for k, x in summarise(*tails(case, truth, c)).items():
            res[f"{m}/{k}"] = x
        res[f"{m}/limits"] = c.mean(0)
        if "share" in case:
            sides = (-UNWELL, UNWELL) if case.get("both") else (UNWELL,)
            res[f"{m}/unwell_flagged"] = np.mean([sum(tails(case, truth, c, s)).mean(0) for s in sides], axis=0)
    log = [x for p in parts for x in p[1]]
    np.savez_compressed(os.path.join(a.out, f"{a.case}_{a.truth}.npz"), alarms=np.array(log, dtype=object).astype(str), **res)


if __name__ == "__main__":
    main()
