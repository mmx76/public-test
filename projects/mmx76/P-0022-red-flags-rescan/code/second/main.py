import sys
import numpy as np, pandas as pd, core as c, pickle
from multiprocessing import Pool
d=pd.read_pickle('scans.pkl').sort_values(['sub','ses'])
subs=d['sub'].unique(); A=d[d.ses==1].set_index('sub').loc[subs]; B=d[d.ses==2].set_index('sub').loc[subs]
scan=np.array([[c.SC.index(x),c.SC.index(y)] for x,y in zip(A.scanner,B.scanner)])
age=A.age.values.astype(float); male=(A.sex=='M').values.astype(float)
good=~(A.poor.values|B.poor.values)
head=np.stack([A.EstimatedTotalIntraCranialVol,B.EstimatedTotalIntraCranialVol],1)
def col(pre):
    n=[x for x in d if x.startswith(pre)]; Y=np.stack([A[n].values,B[n].values],1).astype(float); Y[Y==0]=np.nan; return Y,n
def one(a): return c.leave_one_out_scores(*a)
def scores(pool,Y,k,hd=None,av=True,sp=True):
    return np.stack(pool.map(one,[(Y[k][:,:,r],scan[k],age[k],male[k],None if hd is None else hd[k],av,sp) for r in range(Y.shape[2])],chunksize=1),2)
if __name__=='__main__':
    T,tn=col('thick_');AR,an=col('area_');V,vn=col('vol_'); allp=np.ones(len(good),bool); o={}
    with Pool(4) as p:
        o['main']=scores(p,T,good); o['s1']=scores(p,T,allp); o['s4']=scores(p,T,good,sp=False); o['raw']=scores(p,T,good,av=False,sp=False)
        o['area']=scores(p,AR,good,head); o['vol']=scores(p,V,good,head)
    fits={k:[c.fit(Y[good][:,:,r],scan[good],age[good],male[good],list(range(good.sum())),h) for r in range(Y.shape[2])] for k,Y,h in(('thick',T,None),('area',AR,head[good]),('vol',V,head[good]))}
    pickle.dump(dict(o=o,fits=fits,tn=tn,an=an,vn=vn),open('scores.pkl','wb')); print('done')
