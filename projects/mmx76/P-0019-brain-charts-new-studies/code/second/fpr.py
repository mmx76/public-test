"""H1 and H2. usage: fpr.py part nreps"""
import sys,time
from common import *
part,R=int(sys.argv[1]),int(sys.argv[2])
d,M=load(); sites=sorted(d.site.unique(),key=lambda s:-min(400,(d.site==s).sum()))
out=[]
def rank_p(Z,g):              # Z people x cols, g people x cols: Wilcoxon, normal approximation, continuity correction (scipy/R default)
    n=Z.shape[0]; r=ranks(Z)
    n1=g.sum(0); n0=n-n1; U=(r*g).sum(0)-n1*(n1+1)/2; s=np.sqrt(n1*n0*(n+1)/12)
    return 2*stats.norm.sf(np.maximum(abs(U-n1*n0/2)-.5,0)/s)
def welch(Z,g):
    n1=g.sum(0); n0=(~g).sum(0); m1=(Z*g).sum(0)/n1; m0=(Z*~g).sum(0)/n0
    v1=((Z-m1)**2*g).sum(0)/(n1-1)/n1; v0=((Z-m0)**2*~g).sum(0)/(n0-1)/n0
    return 2*stats.t.sf(abs(m1-m0)/np.sqrt(v1+v0),(v1+v0)**2/(v1**2/(n1-1)+v0**2/(n0-1)))
def corr_p(A,B):
    n=A.shape[0]; A=A-A.mean(0); B=B-B.mean(0); r=(A*B).sum(0)/np.sqrt((A*A).sum(0)*(B*B).sum(0))
    return 2*stats.t.sf(abs(r)*np.sqrt((n-2)/(1-r*r)),n-2)
def ranks(X):
    r=np.empty(X.shape); np.put_along_axis(r,X.argsort(0),np.arange(1.,X.shape[0]+1).reshape((-1,)+(1,)*(X.ndim-1)),0); return r
def adjusted_z(L,ls,nu,use,sc):
    """one study: L people x measures; offsets fitted to rows in `use`, per scanner (fewer than 5: controls of both)"""
    z=np.empty(L.shape)
    for s in np.unique(sc):
        f=use&(sc==s); f=f if f.sum()>=5 else use
        a,b=fit(L[f],ls[f],nu); k=sc==s; z[k]=zscore(L[k],ls[k],nu,a,b)
    return z
for si,s in enumerate(sites):
    if si%2!=part: continue
    t0=time.time(); x=d[d.site==s]; age=x.age.values; male=x.male.values; ly=np.log(x[M].values); sc=pd.factorize(x.scanner)[0]
    n=min(400,len(x))//2*2; no=min(400,len(x)); rng=np.random.default_rng([777,si]); w,gap=find_w(age,n,rng)
    C={c:chart(c,M,age,male) for c in CHARTS}; hit={c:np.zeros((4,len(M))) for c in C}; gaps=[]
    B=1 if sc.max()>0 else 10     # studies done together where there is one scanner
    for r0 in range(0,R,B):
        st=[assign(age,n,w,rng) for _ in range(B)]; I=np.array([a for a,_ in st]).T; G=np.array([g for _,g in st]).T   # people x B
        gaps+=[(age[i][g].mean()-age[i][~g].mean())/age.std(ddof=1) for i,g in st]
        I2=np.array([rng.choice(len(age),no,replace=False) for _ in range(B)]).T
        y=.5*(age[I2]-age.mean())/age.std(ddof=1)+np.sqrt(.75)*rng.standard_normal(I2.shape)
        for c,(lm,ls,nu) in C.items():
            L=ly-lm; g=np.broadcast_to(G[:,:,None],(n,B,len(M)))
            if B>1:
                oc=np.argsort(G,0,kind="stable")[:n//2]; ic=np.take_along_axis(I,oc,0)      # controls
                a,b=fit(L[ic],ls[ic],nu); z=zscore(L[I],ls[I],nu,a,b)
                a,b=fit(L[I2],ls[I2],nu); z2=zscore(L[I2],ls[I2],nu,a,b)
            else:
                i=I[:,0]; z=adjusted_z(L[i],ls[i],nu,~G[:,0],sc[i])[:,None]
                i=I2[:,0]; z2=adjusted_z(L[i],ls[i],nu,np.ones(no,bool),sc[i])[:,None]
            P=[rank_p(z,g),welch(z,g),corr_p(ranks(z2),ranks(y)[:,:,None]),corr_p(z2,y[:,:,None])]
            if r0==0 and si<2 or (r0==0 and B==1):   # check against scipy
                q=G[:,0]
                for j in (0,60): 
                    e=[stats.mannwhitneyu(stats.norm.cdf(z[q,0,j]),stats.norm.cdf(z[~q,0,j]),method="asymptotic")[1],stats.ttest_ind(z[q,0,j],z[~q,0,j],equal_var=False)[1],stats.spearmanr(z2[:,0,j],y[:,0])[1],stats.pearsonr(z2[:,0,j],y[:,0])[1]]
                    assert np.allclose([p[0,j] for p in P],e,atol=1e-7),(e,[p[0,j] for p in P])
            for k in range(4): hit[c][k]+=(P[k]<.05).sum(0)
    reps=r0+B
    for c in C:
        for k,(h,q) in enumerate([("H1","centiles, Wilcoxon"),("H1","z-scores, Welch"),("H2","centiles, Spearman"),("H2","z-scores, Pearson")]):
            for j,m in enumerate(M): out.append((h,c,q,x.cohort.iloc[0],s,m,hit[c][k][j]/reps,reps))
    pd.DataFrame(out,columns="hypothesis chart score cohort site measure rate reps".split()).to_csv(f"fpr_{part}.csv",index=False)
    print(s,n,"w",round(w,3),"gap",round(np.mean(gaps),3),"sec",round(time.time()-t0),flush=True)
