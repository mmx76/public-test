"""H3 again with other random draws, other SD units, and the false positive rate of the chart alone"""
from common import *; import sys
seed=int(sys.argv[1]); R=2000; d,M=load(); out=[]
for si,s in enumerate(sorted(d.site.unique())):
    x=d[d.site==s]; age=x.age.values; male=x.male.values.astype(float); ly=np.log(x[M].values); two=x.scanner.nunique()>1; sc=pd.factorize(x.scanner)[0].astype(float); az=((age-age.mean())/age.std())[:,None]
    cov=lambda i,a: np.hstack([np.ones((len(i),1)),a,male[i][:,None]]+([sc[i][:,None]] if two else []))
    I=np.arange(len(x)); sds={}
    for k,a in (("spline",natspline(age)),("linear",az)):
        X=cov(I,a); res=ly-X@np.linalg.lstsq(X,ly,rcond=None)[0]; sds[k]=np.sqrt((res**2).sum(0)/(len(x)-np.linalg.matrix_rank(X)))
    sds["raw"]=ly.std(0,ddof=1)
    A=np.hstack([ly-chart(c,M,age,male)[0] for c in CHARTS])
    for n in (15,25,50):
        rng=np.random.default_rng([seed,si,n]); w,_=find_w(age,2*n,rng); se=np.zeros(202); sl=np.zeros(101); ss=sl.copy(); fp=np.zeros(202)
        for r in range(R):
            i,g=assign(age,2*n,w,rng); gg=g[:,None].astype(float); b=lambda X,Y:np.linalg.lstsq(np.hstack([gg,X]),Y,rcond=1e-9)[0]
            one=np.ones((2*n,1)); Y=A[i]
            if two:
                X=np.hstack([gg,one,sc[i][:,None]]); q=np.linalg.pinv(X); B=q@Y; df=2*n-np.linalg.matrix_rank(X); s2=((Y-X@B)**2).sum(0)/df; e=B[0]; p=2*stats.t.sf(abs(e)/np.sqrt(s2*(q[0]@q[0])),df)
            else:
                e=Y[g].mean(0)-Y[~g].mean(0); p=stats.ttest_ind(Y[g],Y[~g],equal_var=False)[1]
            se+=e**2; fp+=p<.05; sl+=b(cov(i,az[i]),ly[i])[0]**2; ss+=b(cov(i,natspline(age[i])),ly[i])[0]**2
        for u,sd in sds.items():
            for k,c in enumerate(CHARTS):
                j=slice(101*k,101*k+101); out.append((seed,u,c,x.cohort.iloc[0],s,n,(se[j]/sd**2).mean(),(sl/sd**2).mean(),(ss/sd**2).mean(),fp[j].mean()/R))
pd.DataFrame(out,columns="seed unit chart cohort site n mse_chart mse_linear mse_spline fpr".split()).to_csv(f"h3_seed{seed}.csv",index=False)
