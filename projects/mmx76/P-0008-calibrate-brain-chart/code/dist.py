import numpy as np
from scipy.special import gammaln,gammainc,gammaincinv,stdtr,stdtrit
# gamlss.dist parameterisations, arrays broadcast
def gg_cdf(y,mu,sg,nu):
    z=(y/mu)**nu; th=1/(sg*sg*nu*nu); g=gammainc(th,z*th); return np.where(nu>0,g,1-g)
def gg_q(p,mu,sg,nu):
    th=1/(sg*sg*nu*nu); p=np.where(nu>0,p,1-p); return mu*(gammaincinv(th,p)/th)**(1/nu)
def gg_ll(y,mu,sg,nu):
    th=1/(sg*sg*nu*nu); lz=nu*np.log(y/mu)
    return np.log(np.abs(nu))-np.log(y)+th*np.log(th)+th*lz-th*np.exp(lz)-gammaln(th)
def t_logpdf(z,v):
    return gammaln((v+1)/2)-gammaln(v/2)-.5*np.log(np.pi*v)-(v+1)/2*np.log1p(z*z/v)
def bct_z(y,mu,sg,nu):
    l=np.log(y/mu); return np.where(np.abs(nu)<1e-6,l,np.expm1(nu*l)/np.where(np.abs(nu)<1e-6,1,nu))/sg
def bct_cdf(y,mu,sg,nu,tau):
    z=bct_z(y,mu,sg,nu); b=1/(sg*np.maximum(np.abs(nu),1e-9)); lo=np.where(nu>0,stdtr(tau,-b),0); c=stdtr(tau,b)
    return (stdtr(tau,z)-lo)/c
def bct_q(p,mu,sg,nu,tau):
    b=1/(sg*np.maximum(np.abs(nu),1e-9)); lo=np.where(nu>0,stdtr(tau,-b),0); c=stdtr(tau,b)
    z=stdtrit(tau,lo+p*c); return mu*(1+nu*sg*z)**(1/nu)
def bct_ll(y,mu,sg,nu,tau):
    z=bct_z(y,mu,sg,nu); b=1/(sg*np.maximum(np.abs(nu),1e-9))
    return (nu-1)*np.log(y)-nu*np.log(mu)-np.log(sg)+t_logpdf(z,tau)-np.log(stdtr(tau,b))
