# Sites like the chart's own: averages and pooled bands of location alone, adjusted and empirical Bayes at chosen n
import warnings; warnings.filterwarnings("ignore")
import numpy as np; from multiprocessing import Pool; from refit import *; from ebayes import *
P={"GG":(1.,.09,1.5),"BCT":(1.,.09,.8,12.)}; B=4000; T=np.array([.054,.112])
def job(a):
    fam,n=a; g=np.random.default_rng([n,7]); par=P[fam]; site=np.zeros((B,4)); site[:,:2]=g.normal(0,T,(B,2)); y=quant(g.random((B,n)),par,site[:,None],fam)
    R=lambda o,c:(lambda q:cdf(quant(1-q,par,o,fam),par,site,fam)+1-cdf(quant(q,par,o,fam),par,site,fam))(norm.cdf(c)); f=lambda p:tuple(np.round(100*np.array([p.mean(),*np.percentile(p,[5,95])]),1).tolist())
    m=refit(y,par,fam,2); o,nd,w=eb_fit(y,par,fam,T); return fam,n,"location",f(R(refit(y,par,fam,1),1.96)),"plain",f(R(m,1.96)),"adjusted",f(R(m,cut(n,1))),"eb",f(R(o,eb_cut(o,nd,w,par,fam))),"none",f(R(np.zeros((B,4)),1.96))
if __name__=="__main__":
    with Pool(4) as p:
        for x in p.imap(job,[(f,n) for f in P for n in (5,10,50)]): print(*x)
