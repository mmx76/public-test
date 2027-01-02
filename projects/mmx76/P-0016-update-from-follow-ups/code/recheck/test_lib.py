import numpy as np, math
from re_lib import *
# slow plain version on made-up people, same draws
rng=np.random.default_rng(5); M=900
sick=rng.random(M)<.1; x=rng.normal(size=M)+1.6*sick; fu=sick&(rng.random(M)<.6); w=rng.gamma(2,size=M)
st=25; a=run(x,fu,sick,w,1.5,st,np.random.default_rng(9),marks=(100,500,1000))
g=np.random.default_rng(9); c=np.cumsum(w); idx=np.minimum(np.searchsorted(c,g.random((st,1000))*c[-1],side='right'),M-1); R=g.random((st,1000))<.05
bad=0
for r in RULES:
  for i in range(st):
    kept=[];L=1.5;tests=0
    for j in range(1000):
        p=idx[i,j]; flag=x[p]>L; tested=flag or (r=='fu_random' and R[i,j]); tests+=tested
        if r=='everyone' or (r=='unflagged' and not flag) or (r in('followup','fu_random') and not(tested and fu[p])) or (r=='truth' and not sick[p]): kept.append(x[p])
        if (j+1)%10==0:
            if len(kept)>=39: L=sorted(kept)[-(-39*(len(kept)+1)//40)-1]
            if j+1 in(100,500,1000):
                A,t=a[r][j+1]; bad+=abs(A[i]-L)>1e-12 or abs(t[i]-tests*100/(j+1))>1e-9
    aL=L
  s,h=evalr(x,sick,w,np.array([aL])); bad+=abs(s[0]-w[sick&(x>aL)].sum()/w[sick].sum())>1e-12; bad+=abs(h[0]-w[~sick&(x>aL)].sum()/w[~sick].sum())>1e-12
print('mismatches',bad)
