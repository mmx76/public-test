# width of ReForm vs adjusted refit, and location-only by spread ratio (normal case)
import numpy as np
from scipy.stats import norm
from refit import cut,k_reform
g=np.random.default_rng(2)
for n in(20,40,50,60,70,80):
    y=np.sort(g.standard_normal((20000,n)),1);k=k_reform(n);w=(y[:,k-1]-y[:,n-k]).mean();print(n,"width/true: reform",round(w/3.92,3),"adj",round((2*cut(n,1)*y.std(1)).mean()/3.92,3),"plain",round((2*cut(n,0)*y.std(1)).mean()/3.92,3))
for r in(.85,1,1.15,1.2,1.3):print(r,round(2*norm.sf(1.96/r),3))
