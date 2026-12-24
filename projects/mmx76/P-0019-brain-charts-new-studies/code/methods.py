"""All methods of the plan on a batch of made-up studies. Returns, for each measure: rejections and squared errors.

Methods, by name:  <what>|<age and sex terms>
  centile|rank        centiles, Wilcoxon or Spearman (H1, H2)          z|plain        z-scores, Welch or Pearson
  centile|plain       raw centiles, Welch or Pearson                   chart|none     the chart alone (H3)
  chart|lin, chart|spl  chart with linear or non-linear local adjustments ("the offset")
  none|lin, none|spl    no chart                                        centile, crank, z |lin, |spl   with age and sex
  chart|spl|robust, chart/spread|spl   section 7                        centile_raw|rank, z_raw|plain, centile_pen|rank, z_pen|plain   no adjustment to the site, and the 2022 code's penalty"""
import numpy as np
from scipy import special as sc
from engine import Study, offsets, ranks

def run_batch(site, charts, ly_all, idx, x, group, delta=None, extra=True, cent=True, shift_rng=None):
    """site: dict with age, male, scan, sd (SD of each log measure given age and sex). charts: name -> Chart. ly_all: people x measures (log), or a function of the batch giving (studies, people, measures).
    idx, x: studies x people. delta: (small, large) shift of patients in SDs. Returns {(chart, effect, method): (rejected, squared error, error)} with one array per measure (nan where a chart has no such measure)."""
    S, n = idx.shape; Y0 = ly_all[idx] if not callable(ly_all) else ly_all(idx); M = Y0.shape[2]; age, male = site["age"][idx], site["male"][idx].astype(float); scan = site["scan"]; one = len(np.unique(scan)) == 1
    st = Study(x, age, male, np.zeros_like(idx) if one else scan[idx], group); out = {}; ctl = (x == 0) if group else np.ones((S, n), bool); sd = site["sd"]; effects = [("null", None)]
    if delta is not None and group:
        sign = np.where(np.arange(S) % 2 == 0, -1., 1.)[:, None]; few = np.zeros((S, n)); r = shift_rng.random((S, n)); r[x == 0] = np.inf; k = int(round(.2 * x[0].sum())); np.put_along_axis(few, np.argsort(r, 1)[:, :k], 1., 1)
        effects += [("everyone", (sign * delta * x)), ("a few", (sign * 5 * delta * few))]
    def put(chart, eff, method, res, cols, scale=None, truth=0.):
        b, p = res if isinstance(res, tuple) else (None, res); rej, se, er = (np.full(M, np.nan) for _ in range(3)); rej[cols] = (p < .05).mean(0)
        if b is not None and scale is not None: e = b / scale - truth; se[cols], er[cols] = (e ** 2).mean(0), e.mean(0)
        out[chart, eff, method] = (rej, se, er)
    offs, base = {}, {}
    for name, ch in charts.items():
        if cent:
            L = Y0[:, :, ch.cols]; offs[name] = offsets(ch, L, idx, ctl, scan if not one else np.zeros(len(scan), int))
            if extra: offs[name, "pen"] = offsets(ch, L, idx, ctl, scan if not one else np.zeros(len(scan), int), penal=True)
    for eff, add in effects:
        Y = Y0 if add is None else Y0 + add[:, :, None] * sd; moved = None if add is None else add != 0; allm = np.arange(M)
        for t in ("lin", "spl"): put("no chart", eff, f"none|{t}", st.lm(Y, t), allm, sd)
        for name, ch in charts.items():
            c = ch.cols; L = Y[:, :, c]; D = L - ch.lmu[idx]; s = sd[c]
            put(name, eff, "chart|none", st.plain(D), c, s)
            for t in ("lin", "spl"): put(name, eff, f"chart|{t}", st.lm(D, t), c, s)
            if extra: put(name, eff, "chart|spl|robust", st.lm(D, "spl", robust=True), c, s); put(name, eff, "chart/spread|spl", st.lm(D / np.exp(ch.lsig[idx]), "spl"), c)
            if not cent: continue
            def score(tag, o):                                                   # only the shifted patients need a new score
                z = ch.z(L, idx, o) if moved is None else ch.z(L, idx, o, moved, base[name, tag])
                if moved is None: base[name, tag] = z
                return z
            z = score("ml", offs[name]); C = sc.ndtr(z); K = ranks(z); put(name, eff, "centile|rank", st.ranktest(K), c); put(name, eff, "z|plain", st.raw(z), c, 1.); put(name, eff, "centile|plain", st.raw(C), c)
            for t in ("lin", "spl"): put(name, eff, f"centile|{t}", st.lm(C, t), c); put(name, eff, f"crank|{t}", st.lm(K, t), c); put(name, eff, f"z|{t}", st.lm(z, t), c, 1.)
            if extra:
                for tag, o in (("raw", None), ("pen", offs[name, "pen"])): z2 = score(tag, o); put(name, eff, f"centile_{tag}|rank", st.ranktest(ranks(z2)), c); put(name, eff, f"z_{tag}|plain", st.raw(z2), c, 1.)
            if eff == "null":                                                    # users check the chart first: the rates only where the controls' centiles show no link with age
                if group: ka, kz = ranks(np.where(ctl, age, 1e6 + np.arange(n))[:, :, None]), ranks(np.where(ctl[:, :, None], z, 1e6 + np.arange(n)[None, :, None])); w = ctl[:, :, None]; m = ctl.sum(1)[:, None]
                else: ka, kz, w, m = ranks(age[:, :, None]), K, np.ones((S, n, 1)), np.full((S, 1), n)
                f = lambda k: (k - (m[:, None] + 1) / 2) * w; A, B = f(ka), f(kz); r = (A * B).sum(1) / np.sqrt((A ** 2).sum(1) * (B ** 2).sum(1)); passed = 2 * sc.stdtr(m - 2, -np.abs(r * np.sqrt((m - 2) / (1 - r ** 2)))) > .05
                q = np.full(M, np.nan); q[c] = passed.mean(0); v = np.full(M, np.nan); v[c] = (passed & (st.ranktest(K) < .05)).mean(0); out[name, eff, "check: share passing"] = (q, q * np.nan, q * np.nan); out[name, eff, "check: passing and rejected"] = (v, q * np.nan, q * np.nan)
                v = np.full(M, np.nan); v[c] = (passed & (st.raw(z)[1] < .05)).mean(0); out[name, eff, "check: passing and rejected, z"] = (v, q * np.nan, q * np.nan)
    return out
