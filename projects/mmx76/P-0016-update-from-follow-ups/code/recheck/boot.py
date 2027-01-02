import os
os.environ['OMP_NUM_THREADS']='1'
from re_lib import *
from multiprocessing import Pool
B=1000
def setup():
    G={}
    for nm,fn in (('diabetes',diabetes),('iron',iron)):
        G[nm]=(jitter(fn('D'),101),jitter(pool(fn,'EF'),102),strata('D'),strata('EF'))
    return G
G=setup()
def one(a):
    nm,b=a; r,n,S0,S1=G[nm]; rng=np.random.default_rng([77,b,len(nm)])
    lim,T,o=study(r,n,raowu(r,S0,rng),raowu(n,S1,rng),200,rng)
    return [lim,o['loss'],o['gap'],o['rec']]+[T[k][0] for k in RULES]+[T[k][1] for k in RULES]
if __name__=='__main__':
    for nm in G:
        print(nm,'strata/PSU ref',len(G[nm][2]),sum(map(len,G[nm][2].values())),'main',len(G[nm][3]),sum(map(len,G[nm][3].values())))
        with Pool(4) as p: R=np.array(p.map(one,[(nm,b) for b in range(B)],chunksize=10))
        print(nm,'nan',np.isnan(R).sum())
        for j,l in enumerate(['limit','loss','gap','rec']+['sick_'+r for r in RULES]+['healthy_'+r for r in RULES]):
            print('  %-18s %.4f %.4f  (sd %.4f median %.4f)'%(l,*np.percentile(R[:,j],[2.5,97.5]),R[:,j].std(),np.median(R[:,j])))
        half=[np.percentile(R[i::2,1:4],[2.5,97.5],axis=0).round(4).tolist() for i in (0,1)]; print('  split halves loss/gap/rec',half)
        print('  share loss>.2 %.3f, rec>.5 %.3f'%((R[:,1]>.2).mean(),(R[:,3]>.5).mean()))
