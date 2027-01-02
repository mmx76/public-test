import os, numpy as np, pandas as pd
D=os.environ['NHANES']+'/'   # folder with the downloaded files
CYC='DEFGHI'
def rd(f,c): return pd.read_sas(f'{D}{f}_{c}.xpt').set_index('SEQN')
def near0(x): return x.where(x.abs()>1e-10,0)
# --- harmonisation (documentation). Common scales: glucose = Roche ModP/C501 (2007-2014); ferritin = E170 (2009-2010)
def glucose(x,c,scale='ModP'):
    if scale=='none': return x
    if scale=='ModP': return x+1.148 if c=='D' else (0.9776*x+0.4994 if c=='I' else x)
    if scale=='911':  return x if c=='D' else ((0.9776*x+0.4994 if c=='I' else x)-1.139)
def ferritin(x,c,scale='E170'):
    if scale=='none': return x
    if scale=='E170': return 10**(0.989*np.log10(x)+0.049) if c in 'DE' else (-0.2079+0.9271*x if c=='I' else x)
    if scale=='912':
        if c in 'DE': return x
        y=-0.2079+0.9271*x if c=='I' else x
        return 10**((np.log10(y)-0.049)/0.989)
def design(c):
    d=rd('DEMO',c); d=d[d.WTMEC2YR>0]
    return d
def diabetes(c,scale='ModP',preg=True,log=None):
    d=design(c).join(rd('GHB',c)[['LBXGH']]).join(rd('GLU',c)[['LBXGLU']]).join(rd('OGTT',c)[['WTSOG2YR','LBXGLT']])
    q=rd('DIQ',c); pill='DID070' if 'DID070' in q else 'DIQ070'
    d=d.join(q[['DIQ010','DIQ050',pill]].rename(columns={pill:'PILL'}))
    for v in ['DIQ010','DIQ050','PILL','RIDEXPRG']: d[v]=d[v].round()
    d=d[d.RIDAGEYR.between(20,79)]
    full=d[['LBXGH','LBXGLU','LBXGLT']].notna().all(axis=1)
    dq=d.DIQ010.isin([2,3]); med=(d.DIQ050==1)|(d.PILL==1); pr=d.RIDEXPRG==1
    k=full&dq&~med&(d.WTSOG2YR>1e-6)&(~pr if preg else True)
    if log is not None:
        log.append(dict(c=c,dq79=int((full&d.DIQ010.isin([7,9])).sum()),dqna=int((full&d.DIQ010.isna()).sum()),med_only=int((full&dq&med).sum()),
          preg=int((full&dq&~med&pr).sum()),w0=int((full&dq&~med&~pr&~(d.WTSOG2YR>1e-6)).sum()),n=int(k.sum())))
    d=d[k]; g=glucose(d.LBXGLU,c,scale); o=glucose(d.LBXGLT,c,scale)
    fu=(g>=126-1e-9).values
    return pd.DataFrame(dict(x=d.LBXGH.values,w=d.WTSOG2YR.values,fu=fu,sick=fu|(o>=200-1e-9).values,st=d.SDMVSTRA.values,psu=d.SDMVPSU.values,c=c))
def iron(c,scale='E170',log=None):
    d=design(c).join(rd('CBC',c)[['LBXHGB']]).join(rd('FERTIN',c)[['LBXFER']])
    d=d[(d.RIAGENDR==2)&d.RIDAGEYR.between(20,49)]
    full=d[['LBXHGB','LBXFER']].notna().all(axis=1); pr=d.RIDEXPRG.round()==1
    if log is not None: log.append(dict(c=c,preg=int((full&pr).sum()),n=int((full&~pr).sum())))
    d=d[full&~pr]; fu=(ferritin(d.LBXFER,c,scale)<15).values
    return pd.DataFrame(dict(x=-d.LBXHGB.values,w=d.WTMEC2YR.values,fu=fu,sick=fu,st=d.SDMVSTRA.values,psu=d.SDMVPSU.values,c=c))
def pool(fn,cs,**k): return pd.concat([fn(c,**k) for c in cs],ignore_index=True)
def jitter(df,seed):
    df=df.copy(); df['x']=df.x+np.random.default_rng(seed).uniform(-.05,.05,len(df)); return df
def strata(cs):
    "all PSUs in the full examined sample"
    d=pd.concat([design(c)[['SDMVSTRA','SDMVPSU']] for c in cs]).drop_duplicates()
    return {s:np.sort(g.SDMVPSU.values) for s,g in d.groupby('SDMVSTRA')}
def raowu(df,S,rng):
    f=np.zeros(len(df)); st=df.st.values; ps=df.psu.values
    for s,p in S.items():
        n=len(p); cnt=np.bincount(rng.integers(0,n,n-1),minlength=n)*n/(n-1)
        for q,m in zip(p,cnt):
            if m: f[(st==s)&(ps==q)]=m
    return df.w.values*f
def wq(x,w,q=.975):
    o=np.argsort(x,kind='stable'); cw=np.cumsum(w[o]); return x[o][np.searchsorted(cw,q*cw[-1]*(1-1e-12))]
RULES=['never','everyone','unflagged','followup','fu_random','truth']
TOP=32
def run(x,fu,sick,w,lim0,streams,rng,N=1000,marks=(1000,)):
    """x oriented so larger = more abnormal; flagged if x>limit. Returns limits at marks and cumulative tests"""
    c=np.cumsum(w); idx=np.searchsorted(c,rng.random((streams,N))*c[-1],side='right'); idx=np.minimum(idx,len(w)-1)
    X=x[idx];F=fu[idx];S=sick[idx];R=rng.random((streams,N))<.05
    out={}
    for r in RULES:
        L=np.full(streams,lim0); n=np.zeros(streams,int); top=np.full((streams,TOP),-np.inf); tests=np.zeros(streams); res={}
        for b in range(0,N,10):
            xb=X[:,b:b+10]; fl=xb>L[:,None]; fb=F[:,b:b+10]; t=fl
            if r=='never': keep=np.zeros_like(fl)
            elif r=='everyone': keep=np.ones_like(fl)
            elif r=='unflagged': keep=~fl
            elif r=='followup': keep=~(fl&fb)
            elif r=='fu_random': t=fl|R[:,b:b+10]; keep=~(t&fb)
            else: keep=~S[:,b:b+10]
            tests+=t.sum(1); n+=keep.sum(1)
            top=-np.partition(-np.concatenate([top,np.where(keep,xb,-np.inf)],1),TOP-1,axis=1)[:,:TOP]
            k=(39*(n+1)+39)//40; m=n-k+1; ok=n>=39
            if ok.any():
                s=-np.sort(-top,axis=1); L=np.where(ok,s[np.arange(streams),np.maximum(m,1)-1],L)
            if b+10 in marks: res[b+10]=(L.copy(),tests*100/(b+10))
        out[r]=res
    return out
def evalr(x,sick,w,L):
    o=np.argsort(x); xs=x[o]
    def sh(m):
        cw=np.concatenate([[0],np.cumsum((w*m)[o])]); return 1-cw[np.searchsorted(xs,L,side='right')]/cw[-1]
    return sh(sick),sh(~sick)
def study(ref,new,w0,w1,streams,rng):
    h=~ref.sick.values&(w0>0); lim=wq(ref.x.values[h],w0[h])
    p=w1>0; x=new.x.values[p];s=new.sick.values[p];w=w1[p]
    o=run(x,new.fu.values[p],s,w,lim,streams,rng)
    T={}
    for r in RULES:
        L,t=o[r][1000]; a,b=evalr(x,s,w,L); T[r]=(a.mean(),b.mean(),t.mean(),L.mean(),a.std()/np.sqrt(streams))
    se=T['everyone'][0];sc=T['truth'][0];sf=T['followup'][0];gap=sc-se
    return lim,T,dict(loss=gap/sc,gap=gap,rec=(sf-se)/gap if gap else np.nan)
