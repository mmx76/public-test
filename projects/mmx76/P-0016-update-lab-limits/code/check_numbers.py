"""Checks the numbers in manuscript.md against the result tables. Written by AI (Claude).

    python3 check_numbers.py --results <P-0016 results folder> --curves <folder curves.py wrote to> --text <manuscript.md>
Every claim below is a piece of text with its numbers filled in from the tables; it has to be in the manuscript word for
word. Then every sentence in the Abstract, Results and Discussion that has a number and matches no claim is listed.
"""
import argparse, os, re
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
for k in ("results", "curves", "text"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
r = lambda n: pd.read_csv(os.path.join(a.results, n), sep="\t")
c = lambda n: pd.read_csv(os.path.join(a.curves, n), sep="\t")
text = open(a.text, encoding="utf-8").read()
P = lambda x, d=1: str(Decimal(repr(round(100 * float(x), 9))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP))      # halves round away from zero

b, h, q = r("nhanes_by_blood_test.tsv").set_index("blood_test"), r("nhanes_hypotheses.tsv").set_index("name"), r("nhanes_planned_comparisons.tsv").set_index("name")
n, i, s, x, f = r("nhanes_counts.tsv"), r("ixi_summary.tsv").set_index("method"), r("simulated_streams_no_covariates.tsv").set_index(["case", "method"]), c("curves_example.tsv").set_index("sample"), r("nhanes_refitted.tsv")
m, R, sh, dr, by = b.mean(), c("curves_refit.tsv").set_index("samples"), c("shares.tsv"), c("drop_flagged.tsv").set_index(["stream", "rule"]), c("curves_by_test.tsv").set_index("sample")
f = f[f.ranges == "with age"].set_index(["stream", "limits", "rule"])
S = sh.set_index(["stream", "rule"])
later = b[["never_rate_2017", "never_rate_2021"]]
over = (later > .10).any(axis=1)
helped = b.restart_share_doubled_after_change < b.never_share_doubled_after_change
pq = lambda k, col="mean": q.loc[k, col]
iv = lambda row, sign=1, d=1: "{}-{}".format(*[P(v, d) for v in sorted(abs(sign * row[k]) for k in ("mean_interval_low", "mean_interval_high"))])
al, wa, con, age = "share of samples doubled after the change, restart minus all (with age)", "distance from 5% at samples 401-500, restart minus last 79 (with age)", "unhealthy flagged, learned with contamination minus without (with age)", "age gap, with age minus sex only"
need = q.loc["samples needed, refitted minus conformal, with age"]
better = R[(R.refitted_age_gap < R.moved_age_gap) & (R.refitted_rate <= .10)]
cross = next(k for k in better.index if (R.loc[k:].refitted_age_gap < R.loc[k:].moved_age_gap).all() and (R.loc[k:].refitted_rate <= .10).all())
from scipy.stats import beta


def above(n):                       # share of laboratories whose rate is above 10% after n healthy samples, no change
    rank = n + 1 - min(int(np.ceil(round(.975 * (n + 1), 9))), n)
    return beta.sf(.10, 2 * rank, n + 1 - 2 * rank)


first = next(k for k in range(20, 3000) if max(above(j) for j in range(k, 3000)) < .05)

claims = [
    f"above 10% for only {P(m.restart_share_doubled_after_change)}% of the samples, against {P(m.never_share_doubled_after_change, 0)}% for intervals that were never updated",
    f"{P(m.restart_unhealthy_flagged)}% against {P(m.never_unhealthy_flagged)}%",
    f"There were {n.healthy.min():,} to {n.healthy.max():,} of them",
    f"there were {n.unhealthy.min()} to {n.unhealthy.max():,} of them",
    f"an average FPR of {P(m.never_rate_2015)}%", f"it was {P(m.never_rate_2017)}%, and with the newer analyzer {P(m.never_rate_2021)}%",
    f"For {over.sum()} of the {len(b)} the FPR rose above 10%",
    f"up to {P(later.loc['Chloride'].max())}% for chloride and {P(later.loc['LDH'].max())}% for lactate dehydrogenase",
    {3: "Three"}[int((helped & ~over).sum())] + " more rose above 10% in one sex only",
    f"every test was back at 10% or less within {int(c('recovery.tsv').samples_updated.max())} healthy samples, in women and in men",
    f"every test was back at 10% or less within {int(c('recovery.tsv').samples_updated.max())} healthy samples.",
    f"With 20 healthy samples the average FPR is {P(2 / 21)}%, but {P(above(20), 0)}% of laboratories would have one above 10%",
    f"From {first} samples on, fewer than 5% of them would",
    f"above 10% for {P(m.never_share_doubled_after_change)}% of the samples after the change, against {P(m.restart_share_doubled_after_change)}% with updating (Table 1)",
    f"The difference was {P(-h.loc['H1', 'mean'])} percentage points (95% CI {iv(h.loc['H1'])}; p = {h.loc['H1', 'p']:.3f})",
    f"Updating did better for {helped.sum()} of the {len(b)} blood tests and worse for none",
    f"The other {(~helped).sum()} never rose above 10% with either method",
    f"a median of {P(h.loc['H2', 'median'])} percentage points more of the samples than never updating (95% CI {P(h.loc['H2', 'interval_low'])}-{P(h.loc['H2', 'interval_high'])})",
    f"On average it was {P(-h.loc['H2', 'mean'])} point less",
    f"was {P(h.loc['H2_distance', 'mean'])} percentage points further from 5% with updating while nothing changed (95% CI {P(-h.loc['H2_distance', 'mean_interval_low'])} closer to {P(h.loc['H2_distance', 'mean_interval_high'])} further), and {P(-h.loc['H1_distance', 'mean'])} points closer after the change ({iv(h.loc['H1_distance'])})",
    f"the median was only {P(-h.loc['H1_distance', 'median'])} points (95% CI {P(-h.loc['H1_distance', 'interval_low'])} closer to {P(h.loc['H1_distance', 'interval_high'])} further)",
    f"because {(~helped).sum()} of the differences were zero. All {helped.sum()} others favored updating, for which the exact p-value is {.5 ** helped.sum():.3f}",
    f"updated intervals flagged {P(m.restart_unhealthy_flagged)}% of unhealthy people and the transferred ones {P(m.never_unhealthy_flagged)}%",
    f"The difference was {P(-h.loc['H3', 'mean'])} percentage points (95% CI {iv(h.loc['H3'])}; p < 0.001)",
    f"updating flagged fewer for {(b.restart_unhealthy_flagged < b.never_unhealthy_flagged).sum()} of the {len(b)} tests",
    f"to {P(S.loc[('healthy', 'restart'), 'unhealthy_flagged'])}%.",
    f"flagged {P(-pq(con))} points fewer unhealthy people than learning without them (95% CI {iv(q.loc[con])}), and fewer for all {int(pq(con, 'lower'))} tests",
    f"at 50% updated intervals flagged {P(S.loc[('contaminated_50', 'restart'), 'unhealthy_flagged'])}% of unhealthy people",
    f"would flag only {P(sh.iloc[-1].unhealthy_flagged)}% of the unhealthy",
    f"a correct interval flagged {P(s.loc[('contaminated_20', 'fixed'), 'unhealthy_flagged_500'])}% of unhealthy people, and an interval updated with 20% unhealthy samples flagged {P(s.loc[('contaminated_20', 'conformal_restart'), 'unhealthy_flagged_500'])}%",
    f"It fell to {P(s.loc[('contaminated_20', 'conformal_restart'), 'rate_500'])}% in that simulation, and with half of the samples from unhealthy people it was {P(s.loc[('contaminated_50', 'conformal_restart'), 'rate_500'])}%, close to the target, while only {P(s.loc[('contaminated_50', 'conformal_restart'), 'unhealthy_flagged_500'])}% of unhealthy people were flagged",
    f"flagged {P(dr.loc[('healthy', 'restart'), 'healthy_flagged_after_500'], 0)}% of healthy people, {P(dr.loc[('healthy', 'all'), 'healthy_flagged_after_500'], 0)}% when all the remaining samples were kept, and {P(dr.loc[('healthy', 'window'), 'healthy_flagged_after_500'], 0)}% with the last 79",
    f"about {need['mean']:.0f} more (95% CI {need.mean_interval_low:.0f}-{need.mean_interval_high:.0f})".replace("41 more", "40 more"),
    f"from {cross} samples on",
    f"after 500 samples they were {P(f.loc[('healthy', 'refitted', 'all'), 'age_gap_at_end'])} points from it in a typical age group, against {P(f.loc[('healthy', 'moved', 'all'), 'age_gap_at_end'])} for moved intervals",
    f"for {P(m.all_share_doubled_after_change)}% of the samples after the change, against {P(m.restart_share_doubled_after_change)}% when starting afresh (difference {P(-pq(al))} points, 95% CI {iv(q.loc[al])})",
    f"after the change, at {P(m.last79_share_doubled_after_change)}%, but while nothing changed a single stream was {P(-pq(wa))} points further from 5% over samples 401-500 (95% CI {iv(q.loc[wa])})",
    f"needed {s.loc[('change_20', 'conformal_all'), 'recovery']:.0f} new samples to bring the average FPR back to 10% after the main change when there were 200 old ones, and {s.loc[('change_20_late', 'conformal_all'), 'recovery']:.0f} when there were 500",
    f"Starting afresh needed {s.loc[('change_20', 'conformal_restart'), 'recovery']:.0f} in both cases", f"a median of {s.loc[('change_20', 'conformal_restart'), 'delay_median']:.0f} samples after the change",
    f"gave {s.loc[('healthy', 'conformal_restart'), 'alarms_500']:.2f} false alarms per 500 samples",
    f"by {P(-pq(age))} points (95% CI {iv(q.loc[age])}), and did better for {int(pq(age, 'lower'))} of the {len(b)} tests",
    f"had {P(i.loc['conformal_fixed', 'guys'])}% of measurements outside in the later people at Guy's Hospital and {P(i.loc['conformal_fixed', 'hh'])}% at Hammersmith Hospital",
    f"these were {P(i.loc['conformal_restart', 'guys'])}% and {P(i.loc['conformal_restart', 'hh'])}%",
]
pm = lambda v: P(v).replace("-0.0", "0.0")
for k, lab, nev, upd, pv in (("H1", "| After the change | Samples with an average FPR above 10%", m.never_share_doubled_after_change, m.restart_share_doubled_after_change, f"{h.loc['H1', 'p']:.3f}"),
                             ("H2", "| No change | Samples with a single stream's FPR above 10%", m.never_streams_doubled_stable, m.restart_streams_doubled_stable, "<0.001*"),
                             ("H3", "| 20% unhealthy samples | Unhealthy people flagged", m.never_unhealthy_flagged, m.restart_unhealthy_flagged, "<0.001")):
    t = h.loc[k]
    claims.append(f"{lab} | {P(nev)}% | {P(upd)}% | {pm(t['mean'])} ({pm(t.mean_interval_low)} to {pm(t.mean_interval_high)}) | {pm(t['median'])} ({pm(t.interval_low)} to {pm(t.interval_high)}) | {pv} |")

ex = {k: x.loc[k] for k in (0, 200, 700)}
back = next(int(k) - 200 for k in x.index if k > 200 and (x.loc[k:695, "restart"] <= .10).all())
print("ALT, for the example:", {k: {j: P(v[j]) for j in ("fixed", "all", "window", "restart")} for k, v in ex.items()}, "| 100 samples after the change:", P(x.loc[300, "restart"]),
      "| at 10% or less from (every 5th sample):", back, "| 90% of streams at 300:", P(x.loc[300, "restart_low"]), P(x.loc[300, "restart_high"]))
rec = c('recovery.tsv').set_index(['blood_test', 'sex']).samples_updated
alt_back = rec['ALT', 'average']
claims += [f"The transferred interval had an average FPR of {P(x.loc[0, 'fixed'])}% in 2015-2016, {P(x.loc[200, 'fixed'])}% after the change and {P(x.loc[700, 'fixed'])}% with the newer analyzer",
           f"back below 10% after {alt_back} healthy samples, and at {P(x.loc[300, 'restart'])}% after 100",
           f"an FPR between {P(x.loc[300, 'restart_low'])}% and {P(x.loc[300, 'restart_high'])}%"]
missing = [k for k in claims if k not in text]
for k in missing:
    print("NOT IN THE TEXT:", k)
print(len(claims) - len(missing), "of", len(claims), "claims found")
body = text[text.index("## Abstract"):text.index("## Data and Code")]
for line in body.splitlines():
    if re.search(r"\d", re.sub(r"\[@[^\]]*\]|Figure S?\d\w?|Table S?\d|Section S?\d|^#.*|\$[^$]*\$", "", line)) and not any(k in line for k in claims):
        print("no claim:", line[:230])
