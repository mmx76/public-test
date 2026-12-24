from common import *
order="BHRC CCNP HBN NKI PNC CNP DLBS IDEAS".split(); rows=[]
import glob
f=pd.concat([pd.read_csv(x) for x in glob.glob("fpr_*.csv")])
print("sites",f.site.nunique(),"reps",f.reps.unique())
for (h,q,c),x in f.groupby(["hypothesis","score","chart"]):
    v=x.groupby(["cohort","site"]).rate.mean().groupby("cohort").mean().reindex(order)
    for k in order: rows.append((h,c,q,k,v[k],"","",""))
    m,l,u=tint(v); rows.append((h,c,q,"average",m,l,u,"supported" if l>.075 else "contradicted" if u<=.075 else "inconclusive"))
    if c=="2022" or 1: print(h,q,c,"worst measures",x.groupby("measure").rate.mean().nlargest(3).round(3).to_dict())
o=pd.read_csv("h3.csv")
for a in ("linear","spline"):
    o["r"]=np.log(o.mse_chart/o["mse_"+a])
    for c,x in o.groupby("chart"):
        v=x.groupby(["cohort","site"]).r.mean().groupby("cohort").mean().reindex(order)
        for k in order: rows.append(("H3",c,"chart alone / "+a,k,np.exp(v[k]),"","",""))
        m,l,u=np.exp(tint(v)); rows.append(("H3",c,"chart alone / "+a,"average",m,l,u,"chart better" if u<1 else "no chart better" if l>1 else "interval crosses 1"))
        s=x.groupby(["n","cohort","site"]).r.mean().groupby(["n","cohort"]).mean().groupby("n").mean(); print("H3",c,a,"by size",np.exp(s).round(3).to_dict())
S=pd.DataFrame(rows,columns="hypothesis chart score_or_comparison cohort estimate low high verdict".split())
A=S[S.cohort=="average"].set_index(["hypothesis","score_or_comparison","chart"])
def both(h,q):
    a=[A.loc[(h,q,c)] for c in CHARTS]; return [x.verdict for x in a]
for h,q in (("H1","centiles, Wilcoxon"),("H1","z-scores, Welch"),("H2","centiles, Spearman"),("H2","z-scores, Pearson")):
    v=both(h,q); print(h,q,v,"=>",v[0] if v[0]==v[1] else "depends on the chart"); S.loc[len(S)]=(h,"both",q,"average","","","",v[0] if v[0]==v[1] else "depends on the chart")
vv=[]
for c in CHARTS:
    x=[A.loc[("H3","chart alone / "+a,c)].verdict for a in("linear","spline")]
    vv.append("supported" if set(x)=={"chart better"} else "contradicted" if set(x)=={"no chart better"} else "inconclusive"); print("H3",c,x,vv[-1]); S.loc[len(S)]=("H3",c,"against both","average","","","",vv[-1])
S.loc[len(S)]=("H3","both","against both","average","","","",vv[0] if vv[0]==vv[1] else "depends on the chart"); print("H3 overall",S.verdict.iloc[-1])
S.to_csv("second-calculation.csv",index=False)
pd.set_option("display.width",250)
print(S[S.cohort=="average"].to_string())
print(S[(S.cohort!="average")].pivot(index=["hypothesis","score_or_comparison","chart"],columns="cohort",values="estimate")[order].astype(float).round(3).to_string())
