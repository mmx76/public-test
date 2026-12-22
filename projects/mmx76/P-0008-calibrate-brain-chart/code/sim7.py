import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np; from multiprocessing import Pool; from refit import *; from ebayes import *
P={"GG":(1.,.09,1.5),"BCT":(1.,.09,.8,12.)}; B=2500; TB=.112
def job(a):
    fam,sc,za,n=a; g=np.random.default_rng([n,int(10*za),len(sc)]); par=P[fam]; ta=za*.09; t=np.array([ta,TB]); site=np.zeros((B,4))
    site[:,0]=g.normal(0,ta,B); site[:,1]=g.normal(0,TB,B); use=t.copy()
    if sc=="half": use=t/2
    if sc=="double": use=t*2
    if sc=="odd-location": site[:,0]=3*ta; site[:,1]=0
    if sc=="odd-spread": site[:,0]=0; site[:,1]=3*TB
    if sc=="zero": use=np.array([ta,1e-4])
    y=quant(g.random((B,n)),par,site[:,None],fam); R=lambda o,c:(lambda q:cdf(quant(1-q,par,o,fam),par,site,fam)+1-cdf(quant(q,par,o,fam),par,site,fam))(norm.cdf(c))
    o,nd,w=eb_fit(y,par,fam,use); c=eb_cut(o,nd,w,par,fam); m=refit(y,par,fam,2)
    f=lambda p:(round(100*p.mean(),1),*np.round(100*np.percentile(p,[5,95]),1))
    return fam,sc,za,n,"eb-plug",f(R(o,1.96)),"eb-pred",f(R(o,c)),"adjusted",f(R(m,cut(n,1))),"cut",round(np.median(c),2)
if __name__=="__main__":
    J=[(f,"right",z,n) for f in P for z in (.3,.6) for n in (5,10,20,30,50)]+[(f,s,.6,n) for f in P for s in ("half","double","odd-location","odd-spread","zero") for n in (10,30)]
    with Pool(4) as p:
        for x in p.imap(job,J): print(*[tuple(map(float,v)) if isinstance(v,tuple) else v for v in x],flush=True)
