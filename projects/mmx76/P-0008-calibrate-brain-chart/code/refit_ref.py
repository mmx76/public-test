import numpy as np
from scipy.stats import norm,t as T
from dist import *
# offsets: (log mu, log sigma, nu [additive], log tau); npar = 1..4
LIM=np.array([2.,2.,15.,3.])
def shift(par,off):
    mu,sg,nu=par[0]*np.exp(off[...,0]),par[1]*np.exp(off[...,1]),par[2]+off[...,2]
    nu=np.where(np.abs(nu)<1e-3,1e-3,nu)
    return (mu,sg,nu)+((par[3]*np.exp(off[...,3]),) if len(par)==4 else ())
def ll(y,par,off,fam,prior=None):
    with np.errstate(all="ignore"):
        v=(gg_ll if fam=="GG" else bct_ll)(y,*shift(par,off[:,None,:])).sum(1)
    if prior is not None: v=v-.5*((off[:,:2]/prior)**2).sum(1)     # log prior for site offsets, N(0, SD^2)
    return np.where(np.isfinite(v),v,-1e12)
def refit(y,par,fam,npar,it=40,prior=None):
    """y: (B,n); par: tuple of chart parameters, scalars or (B,n). Damped Newton with numerical derivatives."""
    B=y.shape[0]; o=np.zeros((B,4)); f=ll(y,par,o,fam,prior); h=1e-3*np.array([1,1,3,3.]); lam=np.full(B,1e-3)
    if npar==0: return o
    act=np.ones(B,bool)
    for _ in range(it):
        i=np.where(act)[0]
        if not len(i): break
        yy=y[i]; pp=tuple(p if np.ndim(p)==0 else p[i] for p in par); oo=o[i]; F=lambda d: ll(yy,pp,oo+d,fam,prior); f0=f[i]
        E=np.eye(4)*h; g=np.zeros((len(i),npar)); H=np.zeros((len(i),npar,npar))
        P=[F(E[a]) for a in range(npar)]; M=[F(-E[a]) for a in range(npar)]
        for a in range(npar):
            g[:,a]=(P[a]-M[a])/(2*h[a]); H[:,a,a]=(P[a]+M[a]-2*f0)/h[a]**2
            for b in range(a):
                H[:,a,b]=H[:,b,a]=(F(E[a]+E[b])-P[a]-P[b]+2*f0-M[a]-M[b]+F(-E[a]-E[b]))/(2*h[a]*h[b])
        w,V=np.linalg.eigh(-np.nan_to_num(H)); w=np.maximum(np.abs(w),1e-2)+lam[i][:,None]*np.abs(w).max(1,keepdims=True)
        st=np.einsum("nij,nj,nkj,nk->ni",V,1/w,V,g)
        st=np.clip(st,-1,1); new=oo.copy(); new[:,:npar]+=st; new=np.clip(new,-LIM,LIM); fn=ll(yy,pp,new,fam,prior)
        ok=fn>=f0-1e-10; o[i[ok]]=new[ok]; f[i[ok]]=fn[ok]
        lam[i]=np.where(ok,lam[i]*.2,lam[i]*8+1e-3)
        done=(ok&(np.abs(fn-f0)<1e-7)&(np.abs(st).max(1)<1e-4))|(lam[i]>1e8); act[i[done]]=False
    return o
def cdf(y,par,off,fam): return (gg_cdf if fam=="GG" else bct_cdf)(y,*shift(par,off))
def quant(p,par,off,fam): return (gg_q if fam=="GG" else bct_q)(p,*shift(par,off))
def cut(n,adjust): return T.ppf(.975,n-1)*np.sqrt((n+1)/(n-1)) if adjust else norm.ppf(.975)
def k_reform(n): return min(n+1-(n+1)//40,n)
