"""Not in the plan: does H2's verdict on blood tests depend on which 200 sets of local people were drawn? Written by AI (Claude).
    python3 more_draws.py D sets [output.json]
Draws further sets (numbers 200 and up), and applies the plan's comparison to all of them together. Conformal's false alarm rate in the
further sets is measured in 300 other people a set instead of everyone, which is much faster and just as precise over many sets."""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import study as T
import panel as P, panels as Q, real as R, report as Z


def job(a):
    D, s, draws = a; f = D / "more_draws" / f"{s}_{draws[0]}.pkl"
    if f.exists(): return
    site = T.CACHE.setdefault(s, T.load(D / "sites_blood_BCT.pkl")[s]); ch, m = site["chart"], len(site["tests"]); W = [T.who(site, 39, d, 320) for d in draws]
    off = ch.offsets([w[0] for w in W]); out = []
    for (local, new, _), o in zip(W, off):
        x = R.Scored(ch, new[:20], local, o); a, c = Q.one_draw(x, new[:20], local, [np.arange(m)], [site["cut"]["c"]], strict=T.STEPS)
        zn, zl = ch.signed([ch.x[new[20:]]], new[20:], local); zn, cut = np.abs(zn[0]).max(1), Q.kth(np.abs(zl[0]).max(2), 2)
        up, lo = ch.tails(ch.x[new[20:]], new[20:], o); top = P.z_of(np.minimum(2 * np.minimum(up, lo), 1).min(1)); b = P.z_of(np.float64(site["cut"]["c"]))
        out.append(dict(shared=c[3., "shared"].ravel(), conformal=c[3., "conformal"].ravel(), rate_c=np.array([(zn > cut * k).mean() for k in T.STEPS]), rate_b=np.array([(top >= b * k).mean() for k in T.STEPS])))
    T.save(out, f)


if __name__ == "__main__":
    D, n = Path(sys.argv[1]), int(sys.argv[2]); (D / "more_draws").mkdir(exist_ok=True); S = list(T.load(D / "sites_blood_BCT.pkl"))
    with Pool(4) as pool: pool.map(job, [(D, s, range(b, b + 25)) for b in range(200, n, 25) for s in S], chunksize=1)
    old, E = Z.draws(D, "blood", "BCT", 39), Z.everyone(D, "BCT", 39); res = {}
    new = {s: sum([T.load(D / "more_draws" / f"{s}_{b}.pkl") for b in range(200, n, 25)], []) for s in S}
    got = {s: dict(shared=np.array([np.ravel(r["catch"][3., "shared"]) for r in old[s]] + [r["shared"] for r in new[s]]), conformal=np.array([np.ravel(r["catch"][3., "conformal"]) for r in old[s]] + [r["conformal"] for r in new[s]]),
                  rate_c=np.array([r["conformal"] for r in E[s]["rates"]] + [r["rate_c"] for r in new[s]]), rate_b=np.array([r["shared"] for r in E[s]["rates"]] + [r["rate_b"] for r in new[s]])) for s in S}
    for name, k in (("first 200 sets", slice(0, 200)), ("further sets", slice(200, None)), ("all sets", slice(None))):
        g = {s: {q: v[k] for q, v in got[s].items()} for s in S}; step = lambda q: int(np.argmax(np.mean([g[s][q].mean(0) for s in S], 0) <= .05)); a, b = step("rate_b"), step("rate_c")
        d = [g[s]["shared"][:, a] - g[s]["conformal"][:, b] for s in S]; se = np.sqrt(sum(x.var(ddof=1) / len(x) for x in d)) / len(S)
        res[name] = dict(sets_per_round=len(d[0]), conformal_false_alarms=np.mean([g[s]["rate_c"][:, 0].mean() for s in S]), borrowed_false_alarms=np.mean([g[s]["rate_b"][:, 0].mean() for s in S]), raise_borrowed=T.STEPS[a] - 1, raise_conformal=T.STEPS[b] - 1,
                         difference=np.mean([x.mean() for x in d]), noise_of_the_draws=se, without_the_fair_step=np.mean([(g[s]["shared"][:, 0] - g[s]["conformal"][:, 0]).mean() for s in S]), by_round={s: float(x.mean()) for s, x in zip(S, d)})
        print(name, json.dumps(res[name], default=float))
    if len(sys.argv) > 3: Path(sys.argv[3]).write_text(json.dumps(res, indent=1, default=float))
