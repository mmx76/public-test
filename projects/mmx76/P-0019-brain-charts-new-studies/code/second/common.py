"""Second calculation for P-0019, written from the plan only."""
import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import numpy as np, pandas as pd
from scipy import special, stats
D=os.environ["DATA"]+"/"        # the folder with tests.csv and charts/; output goes to the current folder
CHARTS={"OpenBHB":D+"charts/openbhb/%s.GG.100.csv","2022":D+"charts/c2022/%s.2022.csv"}

def load():
    d=pd.read_csv(D+"tests.csv")
    d=d[d.group.isin(["all","control"])&d.age.between(5.9,88.0)]
    d=d[d.groupby("site").age.transform("size")>=80].reset_index(drop=True)
    m=[c for c in d.columns if c[:3] in("CT_","SA_","GV_")]
    assert len(m)==101 and d.site.nunique()==11 and d.cohort.nunique()==8
    assert (d[m]>0).all().all()
    return d,m

def chart(name,meas,age,male):
    """log mu, log sigma (people x measures), nu (measures)"""
    lm=np.empty((len(age),len(meas))); ls=lm.copy(); nu=np.empty(len(meas))
    for j,k in enumerate(meas):
        g=pd.read_csv(CHARTS[name]%k)
        assert g.nu.nunique()==1 or g.nu.std()<1e-8
        nu[j]=g.nu.iloc[0]
        for s in (0,1):
            h=g[g.male==s].sort_values("age"); i=male==s
            assert h.age.is_unique and h.age.min()<=age.min()+1e-9 and h.age.max()>=age.max()-1e-9
            lm[i,j]=np.interp(age[i],h.age,np.log(h.mu)); ls[i,j]=np.interp(age[i],h.age,np.log(h.sigma))
    return lm,ls,nu

def loglik(L,lsig,nu,a,b):
    """L=log y-log mu, summed over axis 0"""
    t=np.exp(-2*(lsig+b))/nu**2; q=nu*(L-a)
    return (np.log(abs(nu))+t*np.log(t)-special.gammaln(t)+t*(q-np.exp(q))).sum(0)

def fit(L,lsig,nu,tol=1e-7,maxit=200):
    """ML offsets a (log mu) and b (log sigma). L,lsig: (people, ...columns); Fisher scoring."""
    n=L.shape[0]
    w=np.exp(-2*lsig); a=(w*L).sum(0)/w.sum(0); b=.5*np.log((w*(L-a)**2).mean(0))
    for it in range(maxit):
        t=np.exp(-2*(lsig+b))/nu**2; q=nu*(L-a); u=np.exp(q)
        da=(t*nu*(u-1)).sum(0)/(t*nu**2).sum(0)
        lg=np.log(t)-special.digamma(t)
        db=(-2*t*(lg+1+q-u)).sum(0)/(2*n)
        da=np.clip(da,-.3,.3); db=np.clip(db,-.3,.3)
        a=a+da; b=b+db
        if max(abs(da).max(),abs(db).max())<tol: return a,b
    print("fit: not converged for",int(((abs(da)>tol)|(abs(db)>tol)).sum()),"of",a.size,flush=True)
    return a,b

def zscore(L,lsig,nu,a,b):
    t=np.exp(-2*(lsig+b))/nu**2; x=t*np.exp(nu*(L-a))
    lo=special.gammainc(t,x); hi=special.gammaincc(t,x)
    sg=np.where(nu>0,1.,-1.)
    p=np.maximum(np.minimum(lo,hi),1e-300)
    z=np.where(lo<hi,special.ndtri(p),-special.ndtri(p))
    return z*sg

def assign(age,n,w,rng):
    """draw n people, upper half of a mix of age and chance are patients. returns idx, group"""
    i=rng.choice(len(age),n,replace=False)
    r=w*(age[i]-age.mean())/age.std(ddof=1)+np.sqrt(1-w*w)*rng.standard_normal(n)
    g=np.zeros(n,bool); g[np.argsort(r)[n//2:]]=True
    return i,g

def find_w(age,n,rng,reps=3000):
    sd=age.std(ddof=1); lo,hi=0.,1.
    seed=int(rng.integers(2**31))
    def gap(w):
        r=np.random.default_rng(seed); s=0
        for _ in range(reps):
            i,g=assign(age,n,w,r); s+=age[i][g].mean()-age[i][~g].mean()
        return s/reps/sd
    for _ in range(12):
        m=(lo+hi)/2
        if gap(m)<.5: lo=m
        else: hi=m
    return m,gap(m)

def natspline(x):
    """natural cubic spline, 3 df, knots as in R ns(): tertiles and the range"""
    k=np.unique(np.quantile(x,[0,1/3,2/3,1])); u=(x-k[0])/(k[-1]-k[0]); k=(k-k[0])/(k[-1]-k[0])
    d=lambda j:(np.maximum(u-k[j],0)**3-np.maximum(u-k[-1],0)**3)/(k[-1]-k[j])
    return np.column_stack([u]+[d(j)-d(len(k)-2) for j in range(len(k)-2)])

def tint(v):
    v=np.asarray(v); m=v.mean(); h=stats.t.ppf(.975,len(v)-1)*v.std(ddof=1)/np.sqrt(len(v)); return m,m-h,m+h
