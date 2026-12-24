from common import *; import glob
o=pd.concat([pd.read_csv(f) for f in sorted(glob.glob("h3_seed*.csv"))])
def ci(o,a):
    r=np.log(o.mse_chart/o["mse_"+a]); return r.groupby([o.cohort,o.site]).mean().groupby("cohort").mean()
for (u,c),x in o.groupby(["unit","chart"]):
    for a in("linear","spline"):
        print(u,c,a,"seeds:",[tuple(np.exp(tint(ci(y,a))).round(4)) for _,y in x.groupby("seed")])
        p=x.groupby(["cohort","site","n"])[["mse_chart","mse_"+a]].mean().reset_index(); v=ci(p,a); print("    pooled",np.exp(tint(v)).round(4),"leave one out upper:",{k:round(float(np.exp(tint(v.drop(k))[2])),3) for k in v.index})
x=o[o.unit=="spline"]; print(x.groupby(["chart","n","cohort","site"]).fpr.mean().groupby(["chart","n","cohort"]).mean().groupby(["chart","n"]).mean().round(4)); 
