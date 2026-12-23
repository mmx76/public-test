# How well would about 10 sites pin down the answer for the plain refit, at a limit of 10%?
import numpy as np
from multiprocessing import Pool
from scipy.stats import t
sizes=[95,105,116,136,140,176,212,233,300,300]; grid=[5,8,10,12,15,20,25,30,40,50]; M=6; S=300
def one(seed):
    g=np.random.default_rng(seed); out=np.zeros((2,len(grid),len(sizes)))
    for s,N in enumerate(sizes):
        Y=np.sqrt(.3)*g.standard_normal((N,1))+np.sqrt(.7)*g.standard_normal((N,M)); Y=np.sinh((np.arcsinh(Y)+g.normal(0,.05,M))/np.exp(g.normal(0,.05,M)))
        o=np.argsort(g.random((S,N)),1)
        for i,n in enumerate(grid):
            y=Y[o]; c=y[:,:n]; mu=c.mean(1,keepdims=True); sd=c.std(1,keepdims=True); r=np.abs(y[:,n:]-mu)/sd
            for a,k in enumerate((1.96,t.ppf(.975,n-1)*np.sqrt((n+1)/(n-1)))): out[a,i,s]=(r>k).mean()
    return out.mean(2)
if __name__=="__main__":
    with Pool(4) as p: R=np.array(p.map(one,range(60)))
    print("SD of mean rate at n=10,40:",R[:,0,2].std().round(4),R[:,0,8].std().round(4))
    for a,nm in enumerate(("plain","adjusted")):
        for T in (.10,):
            A=[]
            for r in R[:,a]:
                b=np.where(r>T)[0]; j=0 if not len(b) else b[-1]+1; A.append(grid[j] if j<len(grid) else 999)
            print(nm,T,"5th, median, 95th percentile of answer (999 = more than 50):",np.percentile(A,[5,50,95],method="nearest"))
