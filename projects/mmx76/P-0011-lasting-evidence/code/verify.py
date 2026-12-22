"""Second computation of the registered coefficients, written apart from the registered code. Written by AI (Claude).

python3 verify.py <folder with .xpt files> <results folder>. Needs numpy and pandas.
Reads the files with pandas, recodes them again, and gets the standard errors from a jackknife over clusters. The first run of this
script counted diastolic readings of zero as real, because pandas reads them as 5e-79; the registered code was right.
The second half compares the two, and adds exploratory checks: one outcome left out, plain shifts, and change by steps apart."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from multiprocessing import Pool
D=str(Path(sys.argv[1]))+'/'; S=['','_B','_C','_D','_E','_F','_G','_H','_I','_J']
def cyc(i):
    s=S[i]; rd=lambda f: pd.read_sas(D+f+'.xpt',format='xport')
    d=rd('DEMO'+s)[['SEQN','RIDAGEYR','RIAGENDR','RIDRETH1','DMDEDUC2','INDFMPIR','RIDEXPRG','WTMEC2YR','SDMVSTRA','SDMVPSU']]
    cbc,ch=(('LAB25','L25_B','L25_C')[i],('LAB13','L13_B','L13_C')[i]) if i<3 else ('CBC'+s,'TCHOL'+s)
    gh=('LAB10','L10_B','L10_C')[i] if i<3 else 'GHB'+s
    h={0:'LBDHDL',1:'LBDHDL',2:'LBXHDD'}.get(i,'LBDHDD')
    c=rd(cbc)[['SEQN','LBDLYMNO','LBDMONO','LBDNENO','LBDEONO','LBXRBCSI','LBXHGB','LBXMCVSI','LBXRDW','LBXPLTSI','LBXMPSI']]
    lip=rd(ch)[['SEQN','LBXTC']+([h] if i<3 else [])]
    if i>=3: lip=lip.merge(rd('HDL'+s)[['SEQN',h]],on='SEQN',how='outer')
    lip=lip.rename(columns={h:'HDL'})
    b=rd('BPX'+s); 
    for k in ('SY','DI'):
        r=b[[f'BPX{k}{j}' for j in range(1,5)]].copy(); r=r.where(r>1)
        def m(v):
            v=v[~np.isnan(v)]; return np.nan if len(v)==0 else v[0] if len(v)==1 else v[1:].mean()
        b['m'+k]=[m(v) for v in r.to_numpy()]
    d=d.merge(c,on='SEQN',how='left').merge(lip,on='SEQN',how='left').merge(rd(gh)[['SEQN','LBXGH']],on='SEQN',how='left')\
       .merge(b[['SEQN','mSY','mDI','BPXPLS']],on='SEQN',how='left').merge(rd('BMX'+s)[['SEQN','BMXBMI']],on='SEQN',how='left').merge(rd('SMQ'+s)[['SEQN','SMQ020','SMQ040']],on='SEQN',how='left')
    d=d[d.RIDAGEYR.between(20,79)&(d.WTMEC2YR>0)&(d.RIDEXPRG!=1)].copy()
    d['smoking']=np.select([d.SMQ020==2,(d.SMQ020==1)&d.SMQ040.isin([1,2]),(d.SMQ020==1)&(d.SMQ040==3)],[0,1,0],np.nan)
    d['female']=(d.RIAGENDR==2)*1.
    for k in (1,2,4,5): d[f'r{k}']=(d.RIDRETH1==k)*1.
    d.loc[~d.DMDEDUC2.isin([1,2,3,4,5]),'DMDEDUC2']=np.nan
    d['e1']=np.where(d.DMDEDUC2.isna(),np.nan,d.DMDEDUC2<=2); d['e3']=np.where(d.DMDEDUC2.isna(),np.nan,d.DMDEDUC2>=4)
    d['cycle']=i; return d
Y=dict(zip("LBDLYMNO LBDMONO LBDNENO LBDEONO LBXRBCSI LBXHGB LBXMCVSI LBXRDW LBXPLTSI LBXMPSI LBXTC HDL LBXGH mSY mDI BPXPLS".split(),
 ["lymphocytes","monocytes","neutrophils","eosinophils","red cells","hemoglobin","cell volume","red cell width","platelets","platelet volume","total cholesterol","HDL","HbA1c","systolic","diastolic","pulse"]))
X={'BMXBMI':'BMI','smoking':'smoking','INDFMPIR':'income'}
def fit(d,cols,y):
    """cross-products by cluster, so each jackknife refit is a sum"""
    k=d.cl.to_numpy(); C=int(d.cl.max())+1; cy=d.cycle.to_numpy()
    A=np.column_stack([d[c].to_numpy(float) for c in cols]+[(cy==i)*1. for i in np.unique(cy)]); w=d.WTMEC2YR.to_numpy(float)
    return A,d[y].to_numpy(float),w,k,cy
def coef(A,y,w,k,cy,ncl,strat):
    P=A.shape[1]; Z=np.column_stack([A,y]); G=np.zeros((ncl,P+1,P+1)); W=np.zeros(ncl); 
    o=np.argsort(k,kind='stable'); Z,w2,k2=Z[o],w[o],k[o]; b=np.searchsorted(k2,np.arange(ncl+1))
    for j in range(ncl):
        z=Z[b[j]:b[j+1]]; ww=w2[b[j]:b[j+1]]; G[j]=(z*ww[:,None]).T@z; W[j]=ww.sum()
    c_of=np.zeros(ncl,int); c_of[k]=cy
    def solve(f):
        tot=np.bincount(c_of,W*f,10); s=np.where(tot[c_of]>0,1/np.where(tot[c_of]>0,tot[c_of],1),0)
        M=np.einsum('j,jab->ab',f*s,G); return np.linalg.lstsq(M[:P,:P],M[:P,P],rcond=1e-12)[0][0]
    full=solve(np.ones(ncl)); jk=np.zeros(ncl); f0=np.zeros(ncl)
    for j in range(ncl):
        same=np.flatnonzero(strat==strat[j]); f=np.ones(ncl); f[same]=len(same)/(len(same)-1); f[j]=0; jk[j]=solve(f)
        f0[j]=(len(same)-1)/len(same)
    return full,jk-full,f0
def job(a):
    y,x,d=a; dem=['RIDAGEYR','female']; full=dem+['r1','r2','r4','r5','e1','e3']+[q for q in X if q!=x]
    d=d.dropna(subset=[y,x]+full).copy()
    u=d[['SDMVSTRA','SDMVPSU']].drop_duplicates().sort_values(['SDMVSTRA','SDMVPSU']).reset_index(drop=True); u['cl']=np.arange(len(u))
    d=d.merge(u,on=['SDMVSTRA','SDMVPSU']); strat=u.SDMVSTRA.to_numpy(); out=[]
    old=d.RIDAGEYR>=60; f=d.female==1; late=d.cycle>=5
    for name,(p,q) in {'time':((d[~late],dem),(d[late],dem)),'age group':((d[~old],dem),(d[old],dem)),'sex':((d[~f],dem[:1]),(d[f],dem[:1])),'adjustment':((d,dem),(d,full))}.items():
        r=[coef(*fit(s,[x]+c,y),len(u),strat) for s,c in (p,q)]
        out.append((Y[y],X[x],name,r[0][0],r[1][0],(r[0][2]*r[0][1]**2).sum(),(r[1][2]*r[1][1]**2).sum(),(r[0][2]*r[0][1]*r[1][1]).sum(),len(d)))
    return out
if __name__=='__main__':
    import shift as sh, analysis as an
    out=Path(sys.argv[2])
    with Pool(4) as p:
        T=pd.concat(p.map(cyc,range(10)),ignore_index=True)
        R=[r for q in p.imap(job,[(y,x,T) for y in Y for x in X]) for r in q]
    b=pd.DataFrame(R,columns='outcome exposure change old new var_old var_new cov n'.split())
    a=pd.read_csv(out/'shifts.tsv',sep='\t'); m=a.merge(b,on=['outcome','exposure','change'],suffixes=('','_2'))
    print('largest difference in standard errors',((m.old-m.old_2)/m.var_old**.5).abs().max(),((m.new-m.new_2)/m.var_new**.5).abs().max())
    for v in('var_old','var_new'): print(v,'SE ratio',np.sqrt(m[v+'_2']/m[v]).describe()[['min','50%','max']].round(3).to_dict())
    for c in ('time','age group','sex','adjustment'):
        q=m[(m.change==c)&(abs(m.old_2)>=3.2415*np.sqrt(m.var_old_2))]
        s=sh.summarise(q[['old_2','new_2']].to_numpy(),[[[r.var_old_2,r.cov_2],[r.cov_2,r.var_new_2]] for r in q.itertuples()],q.outcome.to_numpy(),seed=99)
        print(c,{k:round(s[k],3) for k in('pairs','kept','kept_low','kept_high','enough')})
        q=m[(m.change==c)&(abs(m.z_old)>=3.2415)]; g=q.new/q.old-1
        print('   plain shifts: grew',(g>0).sum(),'shrank',(g<0).sum(),'sign flipped',(g<-1).sum(),'median |g|',round(g.abs().median(),3),'; clear sign flips:',[(r.outcome,r.exposure,round(r.old/r.var_old**.5,1),round(r.new/r.var_new**.5,1)) for r in q.itertuples() if r.old*r.new<0 and abs(r.z_new)>3.24])
        # leave one outcome out
        k=[]
        for o in q.outcome.unique():
            w=q[q.outcome!=o]; L=sh.likelihood(w[['old','new']].to_numpy(),[[[r.var_old,r.cov],[r.cov,r.var_new]] for r in w.itertuples()]); k.append((sh.mixture(L,np.ones((1,len(w))))@sh.kept(sh.GRID))[0])
        print('   without one outcome:',round(min(k),3),'to',round(max(k),3))
    s=pd.read_csv(out/'cycles.tsv',sep='\t').to_dict('records')
    q=[r for r in s if abs(r['all'])>=sh.CLEAR*r['var_all']**.5]
    for o in [None]+sorted({r['outcome'] for r in q}):
        g=an.build_up([r for r in s if r['outcome']!=o]); print('H4 without',o,{k:round(g[k],4) for k in('near','far','grows','grows_low','grows_high')}) if o is None or g['grows_low']<.008 else None
    # by steps apart (exploratory), same weights
    W=np.array([1/((np.mean([r[f'v{c}'] for c in an.CYCLES])/r['all']**2+sh.TYPICAL**2)**2) for r in q]); W/=W.sum()
    B=np.array([[r[f'b{c}'] for c in an.CYCLES] for r in q]); V=np.array([[r[f'v{c}'] for c in an.CYCLES] for r in q]); A=np.array([r['all'] for r in q])
    print('mean squared shift by steps',[round(float(W@(np.mean([(B[:,i]-B[:,i+L])**2-V[:,i]-V[:,i+L] for i in range(10-L)],0)/A**2)),4) for L in range(1,10)])
