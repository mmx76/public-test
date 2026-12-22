# (a) average rate at small n under GG and BCT; (b) does the beta-binomial fit recover the 5th-95th percentile band?
import warnings; warnings.filterwarnings("ignore")
from refit import *; from betabin import fit
from scipy.stats import beta
from multiprocessing import Pool
P={"GG":(1.,.09,1.5),"BCT":(1.,.09,.8,12.)}; Z=np.zeros(4)
def arms(cal,par,fam,n,with1=False):
    L,U=quant(.025,par,Z,fam),quant(.975,par,Z,fam); b={}; o=refit(cal,par,fam,2)
    for a,nm in ((0,"plain"),(1,"adjusted")):
        c=norm.cdf(cut(n,a)); b[nm]=(quant(1-c,par,o,fam),quant(c,par,o,fam))
    if with1: o=refit(cal,par,fam,1); b["location"]=(quant(.025,par,o,fam),quant(.975,par,o,fam))
    k=k_reform(n); b["reform"]=(L-np.sort(L-cal,1)[:,k-1],U+np.sort(cal-U,1)[:,k-1]); return b
def A(a):
    fam,r,n=a; g=np.random.default_rng([1,n]); par=P[fam]; site=np.array([.04,np.log(r),0,0]); y=quant(g.random((3000,n)),par,site,fam)
    return fam,r,n,{k:round(100*float(np.mean(cdf(lo,par,site,fam)+1-cdf(hi,par,site,fam))),1) for k,(lo,hi) in arms(y,par,fam,n,True).items()}
def Bnd(a):
    N,n=a; g=np.random.default_rng([2,N,n]); fam="GG"; par=P[fam]; site=np.array([.04,np.log(1.15),0,0]); est={}
    y=quant(g.random((6000,n)),par,site,fam); tr={k:np.percentile(cdf(lo,par,site,fam)+1-cdf(hi,par,site,fam),[5,95]) for k,(lo,hi) in arms(y,par,fam,n).items()}; tr["reform"]=beta.ppf([.05,.95],2*(n+1-k_reform(n)),n+1-2*(n+1-k_reform(n)))
    for _ in range(30):
        ys=quant(g.random(N),par,site,fam)[np.argsort(g.random((400,N)),1)]; te=ys[:,n:]
        for k,(lo,hi) in arms(ys[:,:n],par,fam,n).items():
            m,s=fit(((te<lo[:,None])|(te>hi[:,None])).sum(1),N-n); est.setdefault(k,[]).append(beta.ppf([.05,.95],m*s,(1-m)*s))
    return N,n,{k:(np.round(100*tr[k],1).tolist(),np.round(100*np.mean(est[k],0),1).tolist()) for k in est}
if __name__=="__main__":
    with Pool(4) as p:
        for x in p.imap(A,[(f,r,n) for f in P for r in (1.,1.15) for n in (5,8,10,12,15,20,50)]): print(*x)
