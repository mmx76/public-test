"""Supplementary Tables S1-S7, from the result tables. Written by AI (Claude).

    python3 supplement_tables.py --results <P-0016 results folder> --curves <folder curves.py wrote to> [--text manuscript.md]
Prints the tables. With --text, checks that every row is in the manuscript word for word.
"""
import argparse, os
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--results", required=True); ap.add_argument("--curves", required=True); ap.add_argument("--text")
args = ap.parse_args()
R, C = os.path.join(args.results, ""), os.path.join(args.curves, "")
rd=lambda p: pd.read_csv(p,sep='\t')
up=lambda v,d=1: str(Decimal(repr(round(float(v),9))).quantize(Decimal(1).scaleb(-d),ROUND_HALF_UP))      # halves round away from zero
p1=lambda x: up(100*x)
b=rd(R+'nhanes_by_blood_test.tsv')
def by_test(head, cols):
    t = "| Blood test | " + " | ".join(head) + " |\n|" + "-" * 24 + "|" + ("-" * 14 + "|") * len(cols) + "\n"
    for _, r in b.iterrows(): t += "| " + r.blood_test + " | " + " | ".join(p1(r[c]) for c in cols) + " |\n"
    return t + "| **Average** | " + " | ".join(p1(b[c].mean()) for c in cols) + " |\n"
T1a=by_test(["FPR, 2015-2016","FPR, 2017-2018","FPR, 2021-2023","Above 10% after the change, never updated","Above 10% after the change, updated"],
            ["never_rate_2015","never_rate_2017","never_rate_2021","never_share_doubled_after_change","restart_share_doubled_after_change"])
T1b=by_test(["Single stream above 10%, never updated","Single stream above 10%, updated","Unhealthy flagged, never updated","Unhealthy flagged, updated"],
            ["never_streams_doubled_stable","restart_streams_doubled_stable","never_unhealthy_flagged","restart_unhealthy_flagged"])
T1=T1a+"\n"+T1b
s=rd(C+'shares.tsv'); g=lambda st,ru,c: p1(s[(s.stream==st)&(s.rule==ru)][c].iloc[0])+"%"
T2="| Samples from unhealthy people | Unhealthy flagged, never updated | Unhealthy flagged, updated | Healthy flagged, never updated | Healthy flagged, updated |\n|---|---|---|---|---|\n"
for st,n in (('healthy','None'),('contaminated_05','5%'),('contaminated_10','10%'),('contaminated_20','20%'),('contaminated_50','50%')):
    T2+=f"| {n} | "+" | ".join(g(st,ru,c) for c in('unhealthy_flagged','healthy_flagged') for ru in('fixed','restart'))+" |\n"
l=s.iloc[-1]; T2+=f"| Limits from all healthy people in the cycle | {p1(l.unhealthy_flagged)}% | | {p1(l.healthy_flagged)}% | |\n"
q=rd(R+'nhanes_planned_comparisons.tsv').set_index('name')
def ci(k,col='mean',scale=100,d=1):
    r=q.loc[k]; lo,hi=(r.mean_interval_low,r.mean_interval_high) if col=='mean' else (r.interval_low,r.interval_high)
    f=lambda x: up(scale*x,d).replace('-0.0','0.0')
    return f"{f(r[col])} ({f(lo)} to {f(hi)})"
rows=[("Refitting against moving the transferred interval","Samples until the average FPR stays at 10% or less","samples needed, refitted minus conformal, with age",1,0),
("Starting afresh against using all samples","Samples after the change with an average FPR above 10%","share of samples doubled after the change, restart minus all (with age)",100,1),
("The same, limits by sex only","As above","share of samples doubled after the change, restart minus all (sex only)",100,1),
("Starting afresh against the last 79","Distance of a single stream from 5%, samples 401-500, no change","distance from 5% at samples 401-500, restart minus last 79 (with age)",100,1),
("The same, limits by sex only","As above","distance from 5% at samples 401-500, restart minus last 79 (sex only)",100,1),
("20% unhealthy samples against none","Unhealthy people flagged after 500 samples, using all","unhealthy flagged, learned with contamination minus without (with age)",100,1),
("The same, limits by sex only","As above","unhealthy flagged, learned with contamination minus without (sex only)",100,1),
("Limits with age against limits by sex only","Distance from 5% in each age group after 500 samples","age gap, with age minus sex only",100,1)]
T3="| Comparison (first minus second) | Outcome | Mean difference | Median difference | Tests lower, higher, equal |\n|------------------|------------------|------------|------------|--------|\n"
for a,o,k,sc,d in rows:
    r=q.loc[k]; T3+=f"| {a} | {o} | {ci(k,'mean',sc,d)} | {ci(k,'median',sc,d)} | {int(r.lower)}, {int(r.higher)}, {int(r.zeros)} |\n"
a=rd(C+'by_age.tsv'); T4="| People and limits | 20-39 | 40-59 | 60-79 |\n|------------------------|------|------|------|\n"
for w in('healthy','unhealthy'):
    for k,n in(('with age','limits depend on age'),('sex only','limits for women and men only')):
        r=a[(a.limits==k)&(a.group==w)].iloc[0]; T4+=f"| {w.capitalize()}, {n} | "+" | ".join(p1(r[c])+"%" for c in('20-39','40-59','60-79'))+" |\n"
f=rd(R+'nhanes_refitted.tsv'); f=f[f.ranges=='with age']; z=lambda st,lim,ru,c: p1(f[(f.stream==st)&(f.limits==lim)&(f.rule==ru)][c].iloc[0])+"%"
T5="| Outcome | Moved, starting afresh | Refitted, all samples | Refitted, starting afresh | Refitted, last 79 |\n|--------------------|--------|--------|--------|--------|\n"
M=[('moved','restart'),('refitted','all'),('refitted','restart'),('refitted','window')]
for n,st,c in (("Sample counts after the change with an average FPR above 10%",'timeline','share_of_counts_over_10'),("Healthy people flagged after 500 samples, no change",'healthy','rate_at_end'),("Unhealthy people flagged after 500 samples, 20% unhealthy",'contaminated_20','unhealthy_flagged_at_end')):
    T5+=f"| {n} | "+" | ".join(z(st,*m,c) for m in M)+" |\n"
S={t:rd(R+f'simulated_streams_{t}.tsv').set_index(['case','method']) for t in('no_covariates','normal','skewed')}
T6="| Change | Values | All samples | Last 79 | Starting afresh |\n|--------------------|----------------|-------|-------|-------|\n"
for c,n in(('change_20','Values rise, after 200 samples (20% outside)'),('change_20_late','Values rise, after 500 samples (20% outside)'),('change_15','Smaller rise (15% outside)'),('change_40','Larger rise (40% outside)'),('spread_up','Values spread out (20% outside)')):
    for t,m in(('no_covariates','No age or sex'),('normal','With age and sex, normal'),('skewed','With age and sex, skewed')): T6+=f"| {n} | {m} | "+" | ".join(str(int(S[t].loc[(c,'conformal_'+k),'recovery'])) for k in('all','window','restart'))+" |\n"
i=rd(R+'ixi_summary.tsv').set_index('method'); T7="| Method | Rest of Guy's Hospital | Hammersmith Hospital |\n|--------------------|----------|----------|\n"
for k,n in(('conformal_fixed','Never updated'),('conformal_restart','Moved, starting afresh'),('conformal_window','Moved, last 79'),('conformal_all','Moved, all samples'),('conformal_known','Moved, starting afresh on the day of the change'),('refit_all','Refitted, all samples')): T7+=f"| {n} | {p1(i.loc[k,'guys'])}% | {p1(i.loc[k,'hh'])}% |\n"
TABLES = dict(S1=T1, S2=T2, S3=T3, S4=T4, S5=T7, S6=T5, S7=T6)
if args.text:
    text = open(args.text, encoding="utf-8").read()
    bad = [(n, row) for n, t in TABLES.items() for row in t.strip().splitlines() if row not in text]
    print(*bad, sep="\n"); print("rows not in the text:", len(bad))
else:
    for n, t in TABLES.items():
        print("Table", n); print(t)
