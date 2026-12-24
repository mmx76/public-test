"""H3: squared errors of the group difference in small studies"""
from common import *
import time
R=1000; d,M=load(); out=[]
for si,s in enumerate(sorted(d.site.unique())):
    t0=time.time(); x=d[d.site==s]; age=x.age.values; male=x.male.values.astype(float); ly=np.log(x[M].values); two=x.scanner.nunique()>1; sc=(pd.factorize(x.scanner)[0]).astype(float)
    def cov(i,a):   # intercept, age terms, sex, scanner
        k=[np.ones(len(i))[:,None],a,male[i][:,None]]+([sc[i][:,None]] if two else []); return np.hstack(k)
    I=np.arange(len(x)); X=cov(I,natspline(age)); res=ly-X@np.linalg.lstsq(X,ly,rcond=None)[0]; sd=np.sqrt((res**2).sum(0)/(len(x)-np.linalg.matrix_rank(X)))
    Y={}
    for c in CHARTS:
        lm,ls,nu=chart(c,M,age,male); t=np.exp(-2*ls)/nu**2
        Y[c]=(ly-lm)/sd; Y[c+" (minus E log y)"]=(ly-lm-(special.digamma(t)-np.log(t))/nu)/sd
    keys=list(Y); A=np.hstack([Y[k] for k in keys]); yn=ly/sd
    for n in (15,25,50):
        rng=np.random.default_rng([888,si,n]); w,gap=find_w(age,2*n,rng)
        se=np.zeros(A.shape[1]); sl=np.zeros(len(M)); ss=sl.copy(); bad=0
        for r in range(R):
            i,g=assign(age,2*n,w,rng); g=g[:,None].astype(float)
            def b(X,Y): 
                q=np.linalg.lstsq(np.hstack([g,X]),Y,rcond=1e-9); return q[0][0]
            one=np.ones((2*n,1)); X0=np.hstack([one,sc[i][:,None]]) if two else one
            se+=b(X0,A[i])**2; sl+=b(cov(i,((age[i]-age.mean())/age.std())[:,None]),yn[i])**2; ss+=b(cov(i,natspline(age[i])),yn[i])**2
        se=se.reshape(len(keys),-1).mean(1)/R
        for k,e in zip(keys,se): out.append((k,x.cohort.iloc[0],s,n,e,sl.mean()/R,ss.mean()/R,gap))
    print(s,round(time.time()-t0),flush=True)
o=pd.DataFrame(out,columns="chart cohort site n mse_chart mse_linear mse_spline gap".split()); o.to_csv("h3.csv",index=False)
