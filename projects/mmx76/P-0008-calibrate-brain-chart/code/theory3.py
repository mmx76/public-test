# Smallest n with an average rate at most double the target, normal case, ML offsets; and what spread puts location alone at 10%
import numpy as np
from scipy.stats import norm,t
def pl(n,al): return 2*t.sf(norm.ppf(1-al/2)*np.sqrt((n-1)/(n+1)),n-1)
def rf(n,al): inv=round(2/al); return 2*(n+1-min(n+1-(n+1)//inv,n))/(n+1)
for al in (.1,.05,.01):
    b={nm:max([n for n in range(3,3000) if f(n,al)>2*al+1e-12])+1 for nm,f in (("plain",pl),("reform",rf))}; print(al,2*al,b)
print({n:(round(100*pl(n,.05),1),round(100*rf(n,.05),1)) for n in (5,8,10,12,15,20,25,30,40,50)}); print("spread ratio for 10%:",1.959964/norm.ppf(.95)); print("one tail, plain at", [ (n,round(50*pl(n,.05),1)) for n in (10,12,15)])
s=np.random.default_rng(0).normal(0,.11,200000); print("location alone, spread SD 11%:",(2*norm.sf(1.96/np.exp(s))).mean().round(4),"share of sites above 10%",(s>np.log(1.1915)).mean().round(3))
for b in (.25,.375): print(b,(norm.cdf(-1.96+b)+norm.cdf(-1.96-b)).round(4))
