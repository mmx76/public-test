import numpy as np
from scipy.special import gammaln,betaln
from scipy.stats import beta,norm
from scipy.optimize import minimize
def fit(x,m):
    """ML beta-binomial fit to counts x out of m over repeated calibration draws. Returns (mean, rho)."""
    c=np.bincount(x,minlength=m+1); k=np.nonzero(c)[0]; w=c[k]; mu0=np.clip(x.mean()/m,1e-3,.9)
    lc=gammaln(m+1)-gammaln(k+1)-gammaln(m-k+1)
    def nll(p):
        mu=1/(1+np.exp(-p[0])); s=np.exp(p[1]); return -(w*(lc+betaln(k+mu*s,m-k+(1-mu)*s)-betaln(mu*s,(1-mu)*s))).sum()/w.sum()
    r=minimize(nll,[np.log(mu0/(1-mu0)),3.],method="Nelder-Mead",options=dict(xatol=1e-3,fatol=1e-7)); mu=1/(1+np.exp(-r.x[0])); return mu,np.exp(min(r.x[1],12))
def chance(x,m,cut=.10):
    mu,s=fit(x,m); return beta.sf(cut,mu*s,(1-mu)*s)
