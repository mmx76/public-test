import sys
import numpy as np, pandas as pd, core as c, pickle
from main import *
D=pickle.load(open('scores.pkl','rb')); o=D['o']; rows=[]
def add(a,g,r,n=None,verd=False):
    rows.append((a,g,r.get('p'),r.get('lo'),r.get('hi'),r.get('n') if n is None else n,r.get('d')))
    print(f"{a:38s}{g:12s} p={r['p']:.4f} [{r.get('lo',np.nan):.4f},{r.get('hi',np.nan):.4f}] n={rows[-1][5]} flags={r.get('d')} hold={r.get('m')}", c.verdict(r) if verd else '')
def val(a,g,v,lo=None,hi=None,n=None,f=None):
    rows.append((a,g,v,lo,hi,n,f)); print(f'{a:38s}{g:12s} {v:.4f} {lo} {hi} {n} {f}')
sc=scan[good]; same=sc[:,0]==sc[:,1]; lab=np.array([''.join(sorted((c.SC[a]+c.SC[b]))) for a,b in sc]); G={'same':same,'other':~same}
sca=scan; samea=sca[:,0]==sca[:,1]
F,Z=c.flag_all(o['main']); print('missing scores',np.isnan(o['main']).sum(),'flag rate',(F!=0).mean())
M={}
for g,k in G.items(): M[g]=c.share(*c.count(F[k])); add('main',g,M[g],verd=True)
for q in('BB','CC','AB','AC','BO'): add('pairing',q,c.share(*c.count(F[lab==q])),verd=True)
# 1
for g,k in G.items():
    r=[np.corrcoef(o['main'][k][:,0,j],o['main'][k][:,1,j])[0,1] for j in range(68)]
    val('est1 error alone',g,np.mean([c.normal_share(x) for x in r]),n=int(k.sum())); print('   median r',np.median(r),min(r),max(r),' gap obs-exp',M[g]['p']-rows[-1][2])
# 2
df=M['same']['p']-M['other']['p']; se=np.hypot(M['same']['se'],M['other']['se']); val('est2 same minus other','difference',df,df-1.96*se,df+1.96*se,len(F))
# 3
Fr,_=c.flag_all(o['raw']); r=c.share(*c.count(Fr[~same])); add('est3 shared reference','other',r,verd=True); add('est3 shared reference (extra)','same',c.share(*c.count(Fr[same])))
print('   raw flag rate by scanner',[round((Fr!=0)[sc==s].mean(),4) for s in range(4)])
sg=np.array([f['sigma'] for f in D['fits']['thick']]); of=np.array([f['off'] for f in D['fits']['thick']])
for s in range(4): val('est3 sigma, median over regions',c.SC[s],np.median(sg[:,s])); print('    IQR',np.percentile(sg[:,s],[25,75]),'range',sg[:,s].min(),sg[:,s].max(),'median offset mm',np.median(of[:,s]))
# 4
az=np.abs(Z)
for nm,kp in(('under 2.5',az<2.5),('2.5 to 3',(az>=2.5)&(az<=3)),('above 3',az>3)):
    for g,k in G.items(): add('est4 '+nm,g,c.share(*c.count(F[k],keep=kp[k])))
# 5
for nm,s in(('thin',-1),('thick',1)):
    for g,k in G.items(): add('est5 '+nm,g,c.share(*c.count(F[k],side=s)))
# 6
for g,k in G.items():
    d,m=c.count(F[k]); a=(d>0).sum(); val('est6 people with any flag',g,a/len(d),n=len(d)); val('est6 of those, a flag again',g,(m>0).sum()/a,n=int(a)); print('    counts',a,(m>0).sum(),' any flag at visit 1/2:',(F[k]!=0).any(2).mean(0))
# 7
FF={}
for nm in('area','vol'):
    FF[nm]=c.flag_all(o[nm])[0]
    for g,k in G.items(): add('est7 '+nm,g,c.share(*c.count(FF[nm][k])))
noV=[i for i,x in enumerate(D['vn']) if 'Ventricle' not in x]
# 8
for nm in('main','area','vol'):
    for g,k in G.items():
        ic=np.array([c.icc_a1(o[nm][k][:,:,j]) for j in range(o[nm].shape[2])]); n_={'main':'tn','area':'an','vol':'vn'}[nm]
        val('est8 ICC '+{'main':'thickness','area':'area','vol':'volume'}[nm]+', median (low/high=lowest/highest region)',g,np.median(ic),ic.min(),ic.max(),int(k.sum())); print('    lowest',D[n_][ic.argmin()],'highest',D[n_][ic.argmax()])
# 9
for nm,FX,names in(('thick_lh_entorhinal',F,D['tn']),('thick_rh_entorhinal',F,D['tn']),('vol_Left-Hippocampus',FF['vol'],D['vn']),('vol_Right-Hippocampus',FF['vol'],D['vn'])):
    j=names.index(nm)
    for g,k in G.items():
        r=c.share(*c.count(FX[k][:,:,[j]])); r.update(lo=np.nan,hi=np.nan); add('est9 '+nm,g,r)
# sensitivity
F1,_=c.flag_all(o['s1']); 
for g,k in(('same',samea),('other',~samea)): add('sens1 keep poor scans',g,c.share(*c.count(F1[k])),verd=True)
F2,_=c.flag_all(o['main'],'z'); print('z rule flag rate',(F2!=0).mean())
for g,k in G.items(): add('sens2 |z|>1.96',g,c.share(*c.count(F2[k])),verd=True)
for g,k in G.items(): add('sens3 people equal',g,c.share_person(*c.count(F[k])))
F4,_=c.flag_all(o['s4'])
for g,k in G.items(): add('sens4 averages only',g,c.share(*c.count(F4[k])),verd=True)
for s in range(4): val('scores flagged, main',c.SC[s],(F!=0)[sc==s].mean(),n=int((sc==s).any(1).sum()),f=int((F!=0)[sc==s].sum()))
for s in range(4): val('scores flagged, averages only',c.SC[s],(F4!=0)[sc==s].mean(),n=int((sc==s).any(1).sum()),f=int((F4!=0)[sc==s].sum()))
pd.DataFrame(rows,columns=['analysis','group','share','low','high','people','flags']).to_csv('second.tsv',sep='\t',index=False,float_format='%.4f')
# ---- oddities
print('\nODD'); S=o['main']; su=subs[good]
for g,k in G.items():
    d,m=c.count(F[k]); i=np.argsort(-d)[:6]; print(g,'top people d,m',[(su[k][j],int(d[j]),int(m[j])) for j in i],'top10% share of flags',np.sort(d)[::-1][:max(1,len(d)//10)].sum()/d.sum())
    loo=[(c.share(np.delete(d,j),np.delete(m,j))['p'],su[k][j]) for j in range(len(d))]; print('   leave-one-person-out p',min(loo),max(loo), 'verdicts', {c.verdict(c.share(np.delete(d,j),np.delete(m,j))) for j in range(len(d))})
fs=(F!=0).sum(2); i=np.argwhere(fs>=20); print('scans with >=20 flags',[(su[a],b+1,c.SC[sc[a,b]],int(fs[a,b]),'thin',int((F[a,b]==-1).sum()),'other visit',int(fs[a,1-b]),'Q',(A if b==0 else B).Q.values[good][a]) for a,b in i])
# same person check
T,_=col('thick_');X=T[good]; X=(X-X.mean((0,1)))/X.std((0,1)); AA=col('area_')[0][good]; AA=(AA-AA.mean((0,1)))/AA.std((0,1))
C=np.corrcoef(AA[:,0],AA[:,1])[:len(AA),len(AA):]; print('area profile: best match is self',(C.argmax(1)==np.arange(len(C))).sum(),'of',len(C),'lowest self r',np.sort(np.diag(C))[:5])
print('identical visits',(T[:,0]==T[:,1]).all(1).sum(),'thickness range',T.min(),T.max(),'max |z|',np.abs(Z).max(), 'n |z|>5',(np.abs(Z)>5).sum())
for s in range(4): print(c.SC[s],'mean thickness',T[good][sc==s].mean().round(3))
ht=head[good]; rr=ht[:,1]/ht[:,0]; print('eTIV ratio visit2/1 extremes',np.sort(rr)[:4],np.sort(rr)[-4:],'eTIV range',ht.min(),ht.max()); i=np.argsort(-abs(np.log(rr)))[:5]; print([(su[j],lab[j],ht[j].round(0)) for j in i])
ad=[c.share(*c.count(FF['vol'][k][:,:,noV]))['p'] for k in G.values()]; print('volume without ventricles',ad)
# direction of spread per pair, noise per scanner
for q in('BB','CC','AB','AC','BO'): k=lab==q; print(q,'within-person SD of scores (median region)',np.median((S[k][:,0]-S[k][:,1]).std(0,ddof=1)/np.sqrt(2)), 'median r',np.median([np.corrcoef(S[k][:,0,j],S[k][:,1,j])[0,1] for j in range(68)]))
e=S*1
for s in range(4): print(c.SC[s],'score SD median',np.median(S[sc==s].std(0)), 'mean score median',np.median(S[sc==s].mean(0)/S[sc==s].std(0)))
