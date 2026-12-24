"""Second derivation of the numbers in manuscript.md. Shares no code with the P-0007 project.

1. bounds:  sample sizes and rejection rates of Table S1 from the binomial distribution (the unbiased test by linear programming).
2. nhanes:  the 114 blood test transfers and the planned variations, rebuilt from the public files, with the conversion
            equations read from the NHANES web pages.
3. replay:  the sequential test on real people, run again one person at a time.
4. text:    every number in the manuscript that comes from a results table is formatted from that table and looked for in the
            text. Whatever digits are left are printed, to be read by eye.

Usage: python check_numbers.py text <results_dir> <manuscript.md>
       python check_numbers.py nhanes <results_dir> <folder with the .xpt files, BIOPRO_J.htm and BIOPRO_L.htm>
       python check_numbers.py replay <results_dir> <the same folder>
       python check_numbers.py bounds
"""
import html
import math
import re
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import beta, binom, t as student, wilcoxon

P0 = .05


# ---------------------------------------------------------------- bounds
def best_power(n, p, q=P0, alpha=.05):
    """Neyman-Pearson: spend the error budget on the most extreme counts first."""
    k = np.arange(n + 1); f0, f1 = binom.pmf(k, n, q), binom.pmf(k, n, p)
    left, power = alpha, 0.
    for i in (k[::-1] if p > q else k):
        if f0[i] > left:
            return power + left / f0[i] * f1[i]
        left -= f0[i]; power += f1[i]
    return power


def fixed(p, power=.8, q=P0, alpha=.05):
    n = 1
    while best_power(n, p, q, alpha) < power:
        n += 1
    return n


def fixed5(p, listed):
    """fixed(p), for a rate stored to five digits: near a step, the unrounded rate can need one person fewer."""
    return int(listed) if listed in (fixed(p), fixed(p + 5e-6), fixed(p - 5e-6)) else fixed(p)


def unbiased_power(n, p):
    k = np.arange(n + 1); f0, f1 = binom.pmf(k, n, P0), binom.pmf(k, n, p)
    return -linprog(-f1, A_eq=[f0, (k - n * P0) * f0], b_eq=[.05, 0], bounds=(0, 1), method="highs").fun


def unbiased(p):
    lo = fixed(p) - 1; hi = 2 * lo + 10                    # power rises with n for this randomized test
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if unbiased_power(m, p) >= .8 else (m, hi)
    return hi


def accepts(p):
    c = [math.comb(20, k) * p ** k * (1 - p) ** (20 - k) for k in range(5)]
    one = sum(c[:3])
    return one + (c[3] + c[4]) * one, one                  # two rounds, one round


def kl(a, b):
    return a * math.log(a / b) + (1 - a) * math.log((1 - a) / (1 - b))


# ---------------------------------------------------------------- blood tests
NAMES = dict(zip("ALT,Albumin,Alkaline phosphatase,AST,Bicarbonate,Blood urea nitrogen,Calcium,Chloride,Creatine phosphokinase,Creatinine,GGT,Iron,LDH,Phosphorus,Potassium,Sodium,Total bilirubin,Total protein,Uric acid".split(","),
                 "LBXSATSI LBXSAL LBXSAPSI LBXSASSI LBXSC3SI LBXSBU LBXSCA LBXSCLSI LBXSCK LBXSCR LBXSGTSI LBXSIR LBXSLDSI LBXSPH LBXSKSI LBXSNASI LBXSTB LBXSTP LBXSUA".split()))


def healthy(folder, s):
    def get(f):
        d = pd.read_sas(f"{folder}/{f}_{s}.xpt", format="xport"); d.columns = d.columns.str.upper(); return d
    m, b, bad = get("DEMO").set_index("SEQN"), get("BIOPRO").set_index("SEQN"), set()
    for f, cols in dict(DIQ=["DIQ010"], MCQ=["MCQ160" + c for c in "BCDEFGOP"] + ["MCQ220", "MCQ170L"], KIQ_U=["KIQ022"]).items():
        d = get(f)
        for c in set(cols) & set(d.columns):
            bad |= set(d.SEQN[d[c] == 1])
    h, r = get("HUQ"), get("RXQ_RX")
    bad |= set(h.SEQN[h.HUQ010.isin([4, 5])]) | set(m.index[m.RIDEXPRG == 1])
    med = next(c for c in ("RXDUSE", "RXQ033", "RXQ050") if c in r)
    x = m[["RIAGENDR", "RIDAGEYR", "SDMVSTRA", "SDMVPSU"]].join(b[list(NAMES.values()) + (["WTPH2YR"] if s == "L" else [])])
    x["w"] = x.WTPH2YR if s == "L" else m.WTMEC2YR
    x["med"] = x.index.isin(r.SEQN[r[med] == 1])
    return x[x.RIDAGEYR.between(20, 79) & ~x.index.isin(bad) & (x.w > 1e-6)]


def limit(v, w, a):
    s = pd.Series(w).groupby(v).sum().sort_index(); c = s.cumsum() / s.sum()
    return c.index[(c >= a - 1e-12).to_numpy().argmax()]


def korn_graubard(o, w, h, c):
    n, p = len(o), (o * w).sum() / w.sum()
    e = pd.Series(w * (o - p) / w.sum()).groupby([h, c]).sum(); var = df = 0
    for _, g in e.groupby(level=0):
        df += len(g) - 1; var += len(g) * g.var(ddof=1) if len(g) > 1 else 0
    ne = n if var == 0 else min(n, p * (1 - p) / var * (student.ppf(.975, n - 1) / student.ppf(.975, df)) ** 2)
    x = ne * p
    return p, beta.ppf(.025, x, ne - x + 1) if x > 0 else 0., beta.ppf(.975, x + 1, ne - x)


def equations(folder):
    """The forward equations, read from the tables of the two NHANES pages: {(step, variable): function}."""
    out, num = {}, r"(-?[\d.]+)"
    for step, page in ((1, "BIOPRO_J.htm"), (2, "BIOPRO_L.htm")):
        raw = open(f"{folder}/{page}", encoding="utf-8", errors="replace").read()
        for row in re.findall(r"<tr.*?</tr>", raw, re.S | re.I):
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", row))).strip()
            v = re.match(r"(LBX[A-Z]+\d?[A-Z]*)", t)
            if not v:
                continue
            v = next((x for x in NAMES.values() if v[1].startswith(x)), None)
            if step == 1:
                m = re.search(rf"X \(Cobas 6000\) = {num} \[.*?\] \* (?:Log10 )?Y \(DxC 660i\) ([+-]) {num}", t)
                m = m and (float(m[1]), float(m[2] + m[3]))
            else:
                m = re.search(rf"= {num} ?[\[(][^\]]*\] \+ {num} ", t)
                m = m and (float(m[2]), float(m[1]))
            if v and m:
                b, a = m
                out[step, v] = (lambda x, a=a, b=b: 10 ** (a + b * np.log10(x))) if "Log Deming" in t else (lambda x, a=a, b=b: a + b * x)
    return out


def rebuild(S, weighted=True, convert=None):
    rows = []
    for i in range(3):
        for name, v in NAMES.items():
            for sex, label in ((1, "male"), (2, "female")):
                a, b = (d[(d.RIAGENDR == sex) & d[v].notna()] for d in S[i:i + 2])
                wa, wb = (d.w.to_numpy() if weighted else np.ones(len(d)) for d in (a, b))
                lo, hi = (limit(a[v].to_numpy(), wa, z) for z in (.025, .975))
                if convert is not None:
                    if (i, v) not in convert:
                        continue
                    lo, hi = convert[i, v](lo), convert[i, v](hi)
                p, l, u = korn_graubard(((b[v] < lo) | (b[v] > hi)).to_numpy(float), wb, b.SDMVSTRA.to_numpy(), b.SDMVPSU.to_numpy())
                cls = "doubled" if p >= .1 and l > .05 else "halved" if p <= .025 and u < .05 else "close enough" if u < .1 else "undecided"
                rows.append((f"T{i + 1}", name, label, len(a), len(b), p, l, u, cls))
    return pd.DataFrame(rows, columns="transfer analyte sex n_source n_target total total_lo total_hi cls".split())


def nhanes(res, folder):
    S = [healthy(folder, s) for s in "HIJL"]; eq = equations(folder)
    print("equations found, by step:", [sum(k[0] == s for k in eq) for s in (1, 2)])
    runs = dict(transfers=rebuild(S), no_medicines=rebuild([d[~d.med] for d in S]), unweighted=rebuild(S, False), converted=rebuild(S, convert=eq))
    for name, r in runs.items():
        t = pd.read_csv(f"{res}/nhanes_{name}.tsv", sep="\t"); m = r.merge(t, on=["transfer", "analyte", "sex"], suffixes=("", "_t"))
        d = r[r.cls == "doubled"]; need = [fixed(p) for p in d.total]
        groups = [np.array(need, float)[(d.analyte == a).to_numpy()] for a in NAMES]; rng = np.random.default_rng(5)
        boot = [np.median(z) for z in (np.concatenate([groups[i] for i in rng.integers(19, size=19)]) for _ in range(10000)) if z.size]
        print(f"{name}: {len(r)} rows, {len(t)} in the table, largest difference {(m.total - m.total_t).abs().max():.1e}, same class {(m.cls == m.cls_t).sum()};",
              f"doubled {len(d)} in {d.analyte.nunique()} analytes, median people {np.median(need)}, 95% {np.percentile(boot, [2.5, 97.5])}")
        if name != "converted":
            g = r.assign(gap=(r.total - .05).abs()).groupby(["analyte", "transfer"]).gap.mean().unstack()
            print("   distance from 5%, T2 and T1:", g.T2.median(), g.T1.median(), " p", wilcoxon(g.T2, g.T1, alternative="greater").pvalue)
    r = runs["transfers"]; print("people per interval:", min(r.n_source.min(), r.n_target.min()), max(r.n_source.max(), r.n_target.max()))


# ---------------------------------------------------------------- text
def replay(res, folder, reps=3000):
    """The run on real people again, one person at a time, with the rule for 10% as Section S2 prints it."""
    x = healthy(folder, "J"); t = pd.read_csv(f"{res}/replay.tsv", sep="\t"); lim = pd.read_csv(f"{res}/nhanes_transfers.tsv", sep="\t")
    rng = np.random.default_rng(5); worst = {}
    for r in lim[lim.cls == "doubled"].itertuples():
        g = x[(x.RIAGENDR == (2 if r.sex == "female" else 1)) & x[NAMES[r.analyte]].notna()]
        v = g[NAMES[r.analyte]].to_numpy(); o = (v < r.lower - 1e-6) | (v > r.upper + 1e-6); w = g.w.to_numpy()
        groups = list(g.reset_index(drop=True).groupby(["SDMVSTRA", "SDMVPSU"]).groups.values()); gw = np.array([w[i].sum() for i in groups])
        for how in ("random", "by location"):
            size, rejected = [], 0
            for _ in range(reps):
                if how == "random":
                    line = iter(rng.choice(len(w), 500, replace=False, p=w / w.sum()))
                else:
                    line = (j for k in rng.choice(len(gw), len(gw), replace=False, p=gw / gw.sum())
                            for j in rng.choice(np.asarray(groups[k]), len(groups[k]), replace=False, p=w[groups[k]] / gw[k]))
                n = s = 0
                for j in line:
                    n += 1; s += o[j]
                    if s >= 3.48 + .0724 * n or s <= .0724 * n - 2.07:
                        rejected += s >= 3.48 + .0724 * n; break
                size.append(n)
            a = t[(t.analyte == r.analyte) & (t.sex == r.sex) & (t.rule == "10%") & (t.order == how)].iloc[0]
            print(f"{r.analyte:12s}{r.sex:7s}{how:12s} mean {np.mean(size):6.1f} against {a['mean']:6.1f}, rejected {rejected / reps:.3f} against {a.rejected:.3f}")
            worst.setdefault("mean", []).append(abs(np.mean(size) / a["mean"] - 1)); worst.setdefault("rejected", []).append(abs(rejected / reps - a.rejected))
    print({k: round(max(v), 3) for k, v in worst.items()})


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


def runs(p):
    """Sizes of the sequential procedure for 10% against 5%, from the rule as Section S2 prints it: chance of stopping at 1, 2, ..."""
    f, stop = {0: 1.0}, []
    for n in range(1, 3000):
        g = {}
        for k, w in f.items():
            g[k] = g.get(k, 0) + w * (1 - p); g[k + 1] = g.get(k + 1, 0) + w * p
        f = {k: w for k, w in g.items() if .0724 * n - 2.07 < k < 3.48 + .0724 * n}; stop.append(sum(g.values()) - sum(f.values()))
    return np.array(stop)


def expected(res):
    read = lambda f: pd.read_csv(f"{res}/{f}.tsv", sep="\t", dtype={"site": str})
    a, b, one, h3, h12 = read("nhanes_transfers"), read("openbhb_transfers"), read("one_tail"), read("openbhb_h3_checks"), read("nhanes_h1_h2")
    sq, conv, gam = read("sequential"), read("nhanes_converted"), read("openbhb_check_gamlss")
    B = b[b.family == "BCT"]; E = []; add = E.append
    A = a[a.cls == "doubled"]; C = B[B.cls == "doubled"]
    # Table S1, and its short form, Table 1
    q1 = {.01: 80, .025: 243, .075: 338, .10: 96, .125: 46, .15: 28, .20: 15}                 # from verify_bounds.sprt_exact
    q2 = {.01: 160, .025: 498, .075: 837, .10: 233, .125: 118, .15: 75, .20: 42}              # verify_bounds.walk; 12.5% is 117.997
    for p in q1:
        two, single = accepts(p); s = "**" if p == .10 else ""
        cells = [f"{100 * p:g}%", f"{fixed(p):,}", f"{fixed(p, .95):,}", f"{unbiased(p):,}", str(q1[p]), str(q2[p]), pct(1 - two) + "%", pct(1 - single) + "%"]
        add("| " + " | ".join(s + c + s for c in cells) + " |")
        if p in (.025, .075, .10, .15, .20):
            add("| " + " | ".join(s + cells[k] + s for k in (0, 1, 4, 6)) + " |")
    # Table S4
    med = lambda x, f="{:.0f}": f"{f.format(x.median())} ({f.format(x.min())}-{f.format(x.max())})"
    s1, s2 = sq[sq.data == "blood tests"], sq[(sq.data == "brain charts") & (sq.family == "BCT")]
    row = lambda name, x, y: add(f"| {name} | {x} | {y} |")
    row("Doubled intervals", f"{len(A)} of {len(a)}", f"{len(C)} of {len(B)}")
    row("Estimated FPR", *(f"{pct(d.total.median())}% ({pct(d.total.min())}-{pct(d.total.max())})" for d in (A, C)))
    for name, f in (("People needed, fixed, FPR specified", fixed), ("People needed, fixed, FPR specified, 95% power", lambda p: fixed(p, .95)), ("People needed, fixed, FPR not specified", unbiased)):
        row(name, *(med(d.total.map(f)) for d in (A, C)))
    row("Average people needed, sequential, FPR specified", med(s1.one_by_one_named_mean), med(s2.one_by_one_named_mean))
    row("Average people needed, sequential, FPR not specified", med(A.any_rate_mean), med(C.any_rate_mean))
    for i, name in enumerate(("two rounds", "one round")):
        row(f"Rejected by the 20-person procedure, {name}", *(f"{100 * np.mean([1 - accepts(p)[i] for p in d.total]):.0f}%" for d in (A, C)))
    # Tables S2, S3 and S5
    long = dict(ALT="Alanine aminotransferase", AST="Aspartate aminotransferase", LDH="Lactate dehydrogenase")
    ci = lambda r: f"{pct(r.total)}% ({pct(r.total_lo)}-{pct(r.total_hi)})"
    for r in A.itertuples():
        add(f"| {long.get(r.analyte, r.analyte)} | {dict(female='Women', male='Men')[r.sex]} | {r.lower:g}-{r.upper:g} | {ci(r)} | {fixed5(r.total, r.best_fixed_n)} | {100 * (1 - accepts(r.total)[0]):.0f}% |")
    what = dict(cortical_gmv="Gray matter volume", mean_thickness="Mean thickness")
    for r in B.itertuples():
        add(f"| {r.site} | {what.get(r.measure, 'Entorhinal thickness')} | {r.n} | {ci(r)} | {r.cls.capitalize()} | {fixed(r.total) if r.cls == 'doubled' else ''} |")
    for data, fam, nm in (("blood tests", None, "Blood tests"), ("brain charts", "BCT", "Brain charts")):
        for both, lab in ((True, "total also doubled"), (False, "one end only")):
            d = one[(one.data == data) & (one.total_also_doubled == both) & ((one.family == fam) if fam else True)]
            known, ends = (d.tail_share.map(lambda p, al=al: fixed(p, q=.025, alpha=al)) for al in (.05, .025))
            add(f"| {nm}, {lab} | {len(d)} | {med(known)} | {med(ends)} |")
    # sentences
    T = lambda k: a[a.transfer == k]; gap = a.assign(g=(a.total - .05).abs()).groupby(["analyte", "transfer"]).g.mean().unstack()
    H = lambda c, f: h3[(h3.check == c) & (h3.family == f)].iloc[0]; N = lambda v: h12[(h12.hypothesis == "H1") & (h12.version == v)].iloc[0]
    k = A.merge(conv, on=["transfer", "analyte", "sex"], suffixes=("", "_c")); alt = (a.transfer == "T3") & (a.analyte == "ALT") & (a.sex == "female")
    altc = conv[(conv.transfer == "T3") & (conv.analyte == "ALT") & (conv.sex == "female")].iloc[0]; ldh = A[(A.analyte == "LDH") & (A.sex == "female")].iloc[0]
    tail = lambda x: int((x.tail_doubled & (x.cls != "doubled")).sum())
    f10, u10 = fixed(.10), (lambda n: [int(np.argmax(binom.sf(np.arange(n + 1), n, .05) <= .05)) + 1, n])
    can = lambda n: binom.sf(u10(n)[0] - 1, n, .10) >= .8
    first = next(n for n in range(100, 400) if can(n)); stays = max(n for n in range(100, 400) if not can(n)) + 1
    words = {4: "Four", 8: "8"}
    stop = runs(.10); at = lambda q: int(np.searchsorted(np.cumsum(stop), q)) + 1
    tested = lambda p: 20 + 20 * (binom.pmf(3, 20, p) + binom.pmf(4, 20, p))
    E += [f"reaches 80% power with {(stop * np.arange(1, len(stop) + 1)).sum():.0f} people on average", f"the middle 80% of them require about {round(at(.1), -1)} to {round(at(.9), -1)} people", f"tests {tested(.1):.0f} people on average at an FPR of 10%, and {tested(.2):.0f} at 20%"]
    E += [f"at least {f10} are needed to detect an FPR of 10% with 80% power (Figure 1), and {fixed(.10, .95)} with 95% power", f"down to {fixed(.20)} at an FPR of 20% with a fixed size and {q1[.20]} on average",
          f"fewer than {next(n for n in range(1, 99) if min(1, .05 / .95 ** n) >= .8)} people", f"{pct(1 - accepts(.1)[0])}% of the time with two rounds and {pct(1 - accepts(.1)[1])}% with one",
          f"rejecting {pct(1 - accepts(.05)[1])}% of correct intervals against {pct(1 - accepts(.05)[0])}% with two rounds",
          f"the same rejection rate of {100 * (1 - accepts(.2)[0]):.0f}%", f"only {100 * best_power(20, .1):.0f}% of the time with 20 people and {100 * best_power(40, .1):.0f}% with 40", f"detects it {100 * (1 - accepts(.1)[0]):.0f}% of the time",
          f"rejects {100 * (1 - accepts(.1)[0]):.0f}% of intervals", f"None of the {len(a) - len(T('T2'))} intervals", f"{(T('T2').cls == 'doubled').sum()} of {len(T('T2'))} had",
          f"They covered {A.analyte.nunique()} of the {a.analyte.nunique()} analytes", f"Another {(a.cls == 'halved').sum()} of the {len(a)} had halved",
          f"a median of {pct(gap.T2.median())} percentage points against {pct(gap.T1.median())} in the step before (p = {wilcoxon(gap.T2, gap.T1, alternative='greater').pvalue:.3f})",
          f"was {ldh.lower:g}-{ldh.upper:g} U/L", f"Afterward, {pct(ldh.total)}% of", f"reject this interval {100 * (1 - accepts(ldh.total)[0]):.0f}% of the time",
          f"{len(k)} of the {len(A)} doubled intervals, and after conversion {(k.cls_c == 'close enough').sum()} had an FPR shown to be below 10%, {(k.cls_c == 'doubled').sum()} was still doubled and {(k.cls_c == 'undecided').sum()} was undecided",
          f"The other {len(A) - len(k)}, for bicarbonate and sodium", f"from {pct(a[alt].total.iloc[0])}% to {pct(altc.total)}%", f"from {a[alt].lower.iloc[0]:g} to {altc.lower:.1f}",
          f"{len(C)} of {len(B)} brain chart intervals had doubled their FPR, at {C.site.nunique()} of the {B.site.nunique()} sites", f"{words[(B.cls == 'close enough').sum()]} had an FPR shown to be below 10%, and {(B.cls == 'undecided').sum()} were undecided",
          f"{100 * np.mean([1 - accepts(p)[0] for p in A.total]):.0f}% of the time on average, and the doubled brain charts {100 * np.mean([1 - accepts(p)[0] for p in C.total]):.0f}%", f"it would reject {100 * np.mean([1 - accepts(p)[1] for p in A.total]):.0f}% and {100 * np.mean([1 - accepts(p)[1] for p in C.total]):.0f}%",
          f"a median of {N('as registered')['median']:.0f} people (CI {N('as registered').lo:.0f}-{N('as registered').hi:.0f})",
          *(f"({N(v)['median']:.0f}, CI {N(v).lo:.0f}-{math.floor(N(v).hi + .5)})" for v in ("no prescription medicines", "unweighted")),
          f"the median was {H('as registered', 'BCT')['median']:.0f} people (CI {H('as registered', 'BCT').lo:.0f}-{H('as registered', 'BCT').hi:.0f})", f"the median was {H('as registered', 'GG')['median']:.0f} (CI {H('as registered', 'GG').lo:.0f}-{H('as registered', 'GG').hi:.0f})",
          f"it was {H('a site in two studies counted as two', 'BCT')['median']:.0f} (CI {H('a site in two studies counted as two', 'BCT').lo:.0f}-{H('a site in two studies counted as two', 'BCT').hi:.0f})",
          f"left {B[B.site == '30'].n.iloc[0]} and {B[B.site == '41'].n.iloc[0]} people", f"a site with {B[B.site == '30'].n.iloc[0]} people left", f"Exactly {C.site.nunique()} sites",
          f"medians were {s1.one_by_one_named_mean.median():.0f} instead of {s1.fixed_named.median():.0f} for blood tests and {s2.one_by_one_named_mean.median():.0f} instead of {s2.fixed_named.median():.0f} for brain charts",
          f"{A.any_rate_mean.median():.0f} people instead of {A.total.map(unbiased).median():.0f} for blood tests and {C.any_rate_mean.median():.0f} instead of {C.total.map(unbiased).median():.0f}",
          f"at least a {math.floor(100 * min(A.any_rate_not5.min(), C.any_rate_not5.min()))}% chance", f"In {tail(a)} of the {len(a)} blood test intervals and {tail(B)} of the {len(B)} brain charts", f"requires at least {fixed(.05, q=.025)} people if the end is specified in advance, and {fixed(.05, q=.025, alpha=.025)}",
          f"for {(A.total.map(fixed) <= 40).sum()} of the {len(A)} incorrect blood test intervals but only {(C.total.map(fixed) <= 40).sum()} of the {len(C)} incorrect brain charts",
          f"first reaches 80% at {first} people, rejecting when {u10(first)[0]} or more fall outside, and stays above 80% from {stays} people, rejecting when {u10(stays)[0]} or more do",
          f"testing {stays} people and rejecting the interval when {u10(stays)[0]} or more", f"these floors are {kl(.8, .05) / kl(.1, .05):.0f} people if the interval is incorrect and {kl(.05, .8) / kl(.05, .1):.0f} if it is correct", f"or {math.log(20) / kl(.1, .05):.0f} people at 10%"]
    big = lambda x: x.best_fixed_n.fillna(np.inf); lab = lambda v: "no limit" if v == np.inf else f"{math.floor(v + .5):,}"
    cell = lambda x: f"{len(x)} | {f'{lab(big(x).median())} ({lab(big(x).min())}-{lab(big(x).max())})' if len(x) else ''}"
    E += [f"| {k.capitalize()} | {cell(a[a.cls == k])} | {cell(B[B.cls == k])} |" for k in ("doubled", "halved", "undecided", "close enough")]
    rp = read("replay"); m = rp.groupby(["rule", "order"])[["mean", "p10", "p90", "rejected"]].median(); ten, own = m.loc["10%"], m.loc["own rate"]
    assert round(ten["mean"]["random"]) == round(ten["mean"]["calculated"]) and round(own["mean"]["random"]) == round(own["mean"]["calculated"])
    few = rp[(rp.rule == "10%") & rp.analyte.isin(["Sodium", "Bicarbonate"])]; loc = few[few.order == "by location"].rejected; assert few[few.order == "random"].rejected.min() > .99
    assert rp[(rp.rule == "10%") & (rp.order == "by location") & ~rp.analyte.isin(["Sodium", "Bicarbonate"])].rejected.min() > .9
    E += [f"it tested {ten['mean']['random']:.0f} people on average, as calculated", f"tested {ten.p10['random']:.0f} to {ten.p90['random']:.0f} people, against {ten.p10['calculated']:.0f} to {ten.p90['calculated']:.0f} calculated",
          f"own FPR, it tested {own['mean']['random']:.0f} people", f"a median of {100 * ten.rejected['by location']:.0f}% of runs, against {100 * ten.rejected['random']:.0f}% in random order", f"rejected in {100 * loc.min():.0f}% to {100 * loc.max():.0f}% of runs"]
    near = [[1 - accepts(p)[i] for p in x.total[x.cls == "close enough"]] for i in (0, 1) for x in (a, B)]
    E += ["{:.1f}% of the time for blood tests and {:.1f}% for brain charts with two rounds, and {:.0f}% and {:.0f}% with one".format(*(100 * np.mean(v) for v in near)),
          f"median of {pct(a.source_total.median())}% of healthy individuals outside in its own cycle (range {pct(a.source_total.min())}-{pct(a.source_total.max())}%)",
          f"{((a.cls == 'halved') & (a.transfer != 'T2')).sum()} of them without a change of laboratory", f"({tail(b[b.family == 'GG'])} with generalized gamma charts"]
    g = gam.merge(B, on=["site", "measure"], suffixes=("_g", "")); d = gam[gam["class"] == "doubled"]
    E += [f"people needed was {d.people_needed.median():.0f} (CI", f"{(g['class'] == g.cls).sum()} of the {len(g)} intervals fell in the same class"]
    return E


def text(res, path):
    s = open(path, encoding="utf-8").read(); left = s; miss = 0
    for e in expected(res):
        if e not in s:
            miss += 1; print("NOT IN THE TEXT:", e)
        left = left.replace(e, "")
    print(miss, "expected strings missing\n\nLines with digits that no table accounts for:")
    body = left[left.index("## Abstract"):]
    for line in body.splitlines():
        t = re.sub(r"\[@[^\]]*\]|https?://\S+|\(figures/\S+\)", "", line)
        if re.search(r"\d", t):
            print(" ", t.strip()[:330])


if __name__ == "__main__":
    if sys.argv[1] == "bounds":
        for p in (.01, .025, .075, .10, .125, .15, .20):
            print(p, fixed(p), fixed(p, .95), unbiased(p), [round(1 - x, 4) for x in accepts(p)])
    else:
        dict(text=text, nhanes=nhanes, replay=replay)[sys.argv[1]](*sys.argv[2:4])
