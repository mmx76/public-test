"""The main numbers again, from the plan alone, by a second AI agent that saw neither analyze.py nor its results.

Run: python3 recheck.py DATA_FOLDER OUT.tsv
"""
import numpy as np,pandas as pd
from scipy import stats,optimize,integrate,special
import nibabel as nib,sys
from pathlib import Path
from multiprocessing import Pool
R=sys.argv[1].rstrip('/')+'/'
def part(d): return pd.read_csv(R+d+'/participants.tsv',sep='\t',na_values=['n/a']).set_index('participant_id')
def fs(d):
    o=[]
    for h in 'lr':
        for m in ('area','thickness'):
            t=pd.read_csv(R+f'{d}/derivatives/fs_stats/data-cortical_type-aparc_measure-{m}_hemi-{h}h.tsv',sep='\t',index_col=0)
            o.append(t.drop(columns=['BrainSegVolNotVent','eTIV']))
    a=pd.read_csv(R+f'{d}/derivatives/fs_stats/data-subcortical_type-aseg_measure-volume_hemi-both.tsv',sep='\t',index_col=0)
    return pd.concat(o+[a],axis=1)
def scan4(f):
    la,ra=f['lh_WhiteSurfArea_area'],f['rh_WhiteSurfArea_area']
    return pd.DataFrame({'area':la+ra,'thick':(la*f['lh_MeanThickness_thickness']+ra*f['rh_MeanThickness_thickness'])/(la+ra),'sgv':f['SubCortGrayVol'],'wmv':f['CerebralWhiteMatterVol']})
def rich(f):
    c=[x for x in f if x.startswith(('lh_','rh_')) and x.endswith(('_area','_thickness')) and 'WhiteSurf' not in x and 'MeanThick' not in x]
    assert len(c)==136,len(c)
    o=f[c].copy()
    for s in ['Thalamus-Proper','Caudate','Putamen','Pallidum','Hippocampus','Amygdala','Accumbens-area']: o[s]=f['Left-'+s]+f['Right-'+s]
    return o
def aomic():
    p=part('ds003097'); f=fs('ds003097').reindex(p.index)
    B=pd.DataFrame({'age':p.age,'male':(p.sex=='male')*1.,'edM':(p.education_level=='medium')*1.,'edH':(p.education_level=='high')*1.,'ses':p.background_SES,'bmi':p.BMI.where(p.BMI>0)})
    B.loc[p.education_level.isna()|p.sex.isna()]=np.nan
    Q=p[['NEO_N','NEO_E','NEO_O','NEO_A','NEO_C','STAI_T']]
    S=scan4(f); y=p.IST_intelligence_total; r=rich(f)
    k=pd.concat([y,B,Q,S],axis=1).notna().all(axis=1)
    return y[k],B[k],Q[k],S[k],r[k],p[k],f[k]
def piop(d):
    p=part(d); f=fs(d).reindex(p.index)
    B=pd.DataFrame({'age':p.age,'male':(p.sex=='M')*1.,'acad':(p.education_category=='academic')*1.,'bmi':p.BMI.where(p.BMI>0)})
    B.loc[p.sex.isna()|p.education_category.isna()]=np.nan
    C=pd.concat([B,p[['NEO_N','NEO_E','NEO_O','NEO_A','NEO_C']]],axis=1); S=scan4(f); y=p.raven_score
    k=pd.concat([y,C,S],axis=1).notna().all(axis=1); return y[k],C[k],S[k]
def cc(f): im=nib.load(f); return (np.asanyarray(im.dataobj)>0).sum()*np.prod(im.header.get_zooms()[:3],dtype=float)/1000
def volumes():
    f=sorted(Path(R).glob('ds004889/derivatives/lesion_masks/*/dwi/*desc-lesionAcute_mask.nii.gz'))
    with Pool(4) as P: return pd.Series(P.map(cc,f,chunksize=16),[x.parts[-3] for x in f])
def soop():
    p=part('ds004889'); v=volumes().reindex(p.index)
    age=pd.to_numeric(p.age.astype(str).str.replace('+','',regex=False),errors='coerce')
    d=pd.DataFrame({'y':p.gs_rankin_6isdeath,'age':age,'male':(p.sex=='M')*1.,'nihss':p.nihss,'v':v,'lv':np.log1p(v),'ageraw':p.age})
    d.loc[p.sex.isna(),'male']=np.nan; return d
def rss(y,X,w=None):
    # QR on standardised columns
    X=np.asarray(X,float).reshape(len(y),-1); y=np.asarray(y,float); w=np.ones(len(y)) if w is None else np.asarray(w)
    m=np.average(X,axis=0,weights=w); s=np.sqrt(np.average((X-m)**2,axis=0,weights=w)); s[s==0]=1
    r=np.sqrt(w)[:,None]; Q,_=np.linalg.qr(np.c_[np.ones(len(y)),(X-m)/s]*r); e=y*r[:,0]; e=e-Q@(Q.T@e); return e@e
def shares(y,C,S,w=None):
    y=np.asarray(y,float);n=len(y);C=np.asarray(C,float);S=np.asarray(S,float).reshape(n,-1);p=C.shape[1];q=S.shape[1]
    t=np.sum((1 if w is None else w)*(y-np.average(y,weights=w))**2);a=rss(y,C,w);b=rss(y,np.c_[C,S],w)
    return dict(n=n,p=p,q=q,sraw=1-b/a,s=1-(b/(n-p-q-1))/(a/(n-p-1)),R2c=1-(a/(n-p-1))/(t/(n-1)),R2b=1-(b/(n-p-q-1))/(t/(n-1)))
# route A: chi2-mixture cdf of sample R2 (N people,q predictors,random normal), by conditioning on noncentrality
def cdf_mix(r2,rho2,N,q):
    # noncentrality = th*chi2_{N-1}; integrate over chi2 quantiles
    th=rho2/(1-rho2); F=r2/(1-r2)*(N-q-1)/q
    x,w=np.polynomial.legendre.leggauss(400); u=(x+1)/2; w=w/2
    return float(np.sum(w*stats.ncf.cdf(F,q,N-q-1,np.maximum(th*stats.chi2.ppf(u,N-1),1e-12))))
# route B: Fisher's 1928 density integrated numerically
def cdf_fisher(r2,rho2,N,q):
    import mpmath as mp
    a=(N-1)/2.;b=q/2.;c=(N-q-1)/2.
    # 2F1 by its series, on a log scale (positive terms)
    J=np.arange(0,4000)
    lt=2*(special.gammaln(a+J)-special.gammaln(a))-special.gammaln(b+J)+special.gammaln(b)-special.gammaln(J+1)
    lc=special.gammaln(a)-special.gammaln(b)-special.gammaln(c)+a*np.log1p(-rho2)
    def dens2(t):
        # sub x=t^2 to tame the end at 0
        x=t*t
        if x==0: return 0. if q>1 else 2*np.exp(lc)
        lz=np.log(rho2*x) if rho2>0 else -np.inf
        lf=special.logsumexp(lt+np.where(J>0,J*lz,0)) if rho2>0 else 0.
        return 2*np.exp(lc+(2*b-1)*np.log(t)+(c-1)*np.log1p(-x)+lf)
    return integrate.quad(dens2,0,np.sqrt(r2),epsabs=1e-10,limit=400)[0]
def ci(r2,n,p,q,cdf=cdf_mix,lv=.95):
    N=n-p; al=(1-lv)/2
    def inv(t): 
        g=lambda r:cdf(r2,r,N,q)-t
        return 0. if g(1e-9)<0 else optimize.brentq(g,1e-9,.95,xtol=1e-9)
    return inv(1-al),inv(al)
def k(n,p): return (n+1)*(n-2)/(n*(n-p-2))
def line(B,p,q,a=450,s=325,whole=True):
    f=np.floor if whole else (lambda x:x)
    return 1-k(f(B/a),p)/k(f(B/(a+s)),p+q)
def irls(Z,t):
    Z=np.c_[np.ones(len(t)),(Z-Z.mean(0))/Z.std(0)]; b=np.zeros(Z.shape[1])
    for _ in range(25):
        p=1/(1+np.exp(-Z@b)); st=np.linalg.solve((Z*(p*(1-p))[:,None]).T@Z,Z.T@(t-p)); b+=st
        if abs(st).max()<1e-10: break
    return 1/(1+np.exp(-Z@b)),b
def est(X,y,o):
    p,b=irls(X,o.astype(float)); w=1/p[o]; s=shares(y[o],X[o][:,:3],X[o][:,3],w); return s,w,b
G=np.logspace(-3,6,181)
def fit(X,yy,Xt,ridge):
    m=X.mean(0);s=X.std(0);s[s==0]=1;Z=(X-m)/s;Zt=(Xt-m)/s;c=yy.mean()
    U,d,V=np.linalg.svd(Z,full_matrices=False);keep=d>1e-9*d[0];U,d,V=U[:,keep],d[keep],V[keep]
    a=U.T@(yy-c)
    if not ridge: lam=0
    else:
        h=d[:,None]**2/(d[:,None]**2+G); e0=((yy-c)**2).sum()-(a**2).sum()
        rs=e0+(((1-h)*a[:,None])**2).sum(0); N=len(yy); lam=G[np.argmin(rs/N/((N-1-h.sum(0))/N)**2)]
    return c+Zt@(V.T@(d*a/(d**2+lam))),lam
def r2(yt,f,ref): return 1-((yt-f)**2).sum()/((yt-ref)**2).sum()

if __name__=='__main__':
    out=[]
    def rec(name,v,kind='plan'): out.append((name,v,kind)); print(f'{name}\t{v:.6g}\t{kind}',flush=True)
    def share(name,y,C,S,kind='plan',both=False):
        a=shares(y,C,S); lo,hi=ci(a['sraw'],a['n'],a['p'],a['q'],cdf_fisher)
        for x,v in (('people',a['n']),('share',a['s']),('low',lo),('high',hi),('r2_cheap',a['R2c']),('r2_both',a['R2b'])): rec(f'{name}_{x}',v,kind)
        return a,lo,hi
    def pay(s,p,q): return optimize.brentq(lambda B:line(B,p,q,whole=False)-s,(p+q+4)*775,1e12)
    y,B,Q,S,r,p,_=aomic(); C=pd.concat([B,Q],axis=1); d=soop(); g=d.dropna(subset=['y','age','male','nihss','lv'])
    for name,Y,X,Z in (('intelligence',y,C,S),('stroke',g.y,g[['age','male','nihss']],g.lv)):
        a,lo,hi=share(name,Y,X,Z)
        for b in (1e5,1e6): rec(f'{name}_line_{int(b)}',line(b,a['p'],a['q']))
        for x,v in (('estimate',a['s']),('low',hi),('high',lo)): rec(f'{name}_budget_{x}',pay(v,a['p'],a['q']))
    F,_,_=share('forms_on_basics',y,B,Q); Z,_,_=share('scan_on_basics',y,B,S)
    for name,R2,cost,m in (('basics',F['R2c'],425,6),('forms',F['R2b'],450,12),('scan',Z['R2b'],750,10)):
        for b in (1e5,1e6): rec(f'r2_new_people_{name}_{int(b)}',1-(1-R2)*k(b//cost,m))
    pi=[piop(x) for x in ('ds002785','ds002790')]
    for name,x in zip(('PIOP1','PIOP2'),pi): share(name,*x)
    # small studies: the 129 scanned are drawn from the 222, and all are tested on the same 695 people
    u=np.random.default_rng(90210); c,s4,r,Y=(np.asarray(x,float) for x in (C,S,r,y)); D={}
    for i in range(1000):
        o=u.permutation(len(Y)); T=o[222:]
        for name,X,n,rd in (('cheap_ordinary',c,222,0),('cheap_ridge',c,222,1),('simple_ordinary',np.c_[c,s4],129,0),('simple_ridge',np.c_[c,s4],129,1),('rich_ridge',np.c_[c,r],129,1)):
            D.setdefault(name,[]).append(r2(Y[T],fit(X[o[:n]],Y[o[:n]],X[T],rd)[0],Y[T].mean()))
    for name,v in D.items(): rec(f'draws_{name}_mean',np.mean(v)); rec(f'draws_{name}_median',np.median(v))
    for m in ('ordinary','ridge'): rec(f'draws_scan_wins_{m}',np.mean(np.array(D['simple_'+m])>np.array(D['cheap_'+m])))
    e=d.dropna(subset=['age','male','nihss','lv']); X=e[['age','male','nihss','lv']].to_numpy(float); t=e.y.to_numpy(float); h=~np.isnan(t)
    rec('stroke_weighted_share',est(X,t,h)[0]['s']); bs=[est(X[i],t[i],h[i])[0]['s'] for i in (u.integers(0,len(t),len(t)) for _ in range(2000))]
    rec('stroke_weighted_low',np.quantile(bs,.025)); rec('stroke_weighted_high',np.quantile(bs,.975))
    # Not in the plan
    x='not in the plan'
    a,_,_=share('both_PIOP',np.concatenate([q[0] for q in pi]),np.r_[np.c_[pi[0][1],np.zeros(208)],np.c_[pi[1][1],np.ones(224)]],np.r_[pi[0][2],pi[1][2]],x)
    for v in (.0456,.0229): rec(f'chance_of_both_PIOP_this_low_if_share_is_{v}',cdf_mix(a['sraw'],v,432-10,4),x)
    share('intelligence_with_PIOP_measures',y,C[['age','male','edH','bmi','NEO_N','NEO_E','NEO_O','NEO_A','NEO_C']],S,x)
    bs=[shares(Y[i],c[i],s4[i])['s'] for i in (u.integers(0,917,917) for _ in range(2000))]
    rec('intelligence_bootstrap_low',np.quantile(bs,.025),x); rec('intelligence_bootstrap_high',np.quantile(bs,.975),x)
    one=[shares(np.delete(Y,i),np.delete(c,i,0),np.delete(s4,i,0))['s'] for i in range(917)]
    rec('intelligence_leave_one_out_low',min(one),x); rec('intelligence_leave_one_out_high',max(one),x)
    for q in S: share(f'intelligence_{q}_alone',y,C,S[q],x)
    pd.DataFrame(out,columns=['number','value','kind']).to_csv(sys.argv[2],sep='\t',index=False,float_format='%.6g')
