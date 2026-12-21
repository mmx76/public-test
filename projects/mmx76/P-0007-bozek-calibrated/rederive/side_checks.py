"""Descriptive side checks (not the primary): (1) arm A with 5 other fixed age draws;
(2) arm B with fresh reference ages in every replicate. Streams use spawn_key 7 and 8."""
import math, time, numpy as np, rederive as R
from multiprocessing import Pool
t0=time.time()
w=R.weights("M")
def armA_alt(seedkey):
    res={}
    for i,n in enumerate(R.N_GRID):
        _,E2,_=R.armA_cell((i,n,R.REPS_A[n],"ii","M",R.P,seedkey))
        res[n]=E2
    binf=res[50000].mean(0)
    eq=[np.mean(np.abs(res[n]-binf)) for n in R.N_GRID]
    pt=[np.mean(np.abs(res[n]-binf),axis=0)@w for n in R.N_GRID]
    a=R.nstar(R.N_GRID,eq,R.TAU); b=R.nstar(R.N_GRID,pt,R.TAU)
    return seedkey,a[0],b[0],b[0]/a[0]
with Pool(3) as p:
    for k,ne,npart,r in p.map(armA_alt,[70,71,72,73,74]):
        print(f"arm A, other age draw key {k}: N*_eq {ne:.1f}  N*_part {npart:.1f}  ratio {r:.4f}")
# arm B with fresh reference ages per replicate: monkeypatch reference-age stream per batch
orig=R.rng_for
def armB_fresh(args):
    nref_idx,nref,b_idx,nb,key0=args
    out=[]
    for r in range(nb):
        # one replicate at a time, reference ages from a per-replicate stream
        def rf(*key, _r=r):
            if key[:1]==(key0,) and len(key)==3 and key[1]==0:
                return orig(8,0,nref_idx,b_idx,_r)
            if key[:1]==(key0,) and key[1]==1:
                return orig(8,1,nref_idx,b_idx,_r)
            return orig(*key)
        R.rng_for=rf
        res=R.armB_batch((nref_idx,nref,b_idx,1,key0))
        out.append(np.stack(res[2:],axis=1))
    R.rng_for=orig
    return nref,b_idx,np.concatenate(out)
tasks=[(i,nref,b,50,2) for i,nref in enumerate(R.NREF) for b in range(20)]
with Pool(3) as p: res=p.map(armB_fresh,tasks)
B={n:np.concatenate([r[2] for r in sorted(res,key=lambda r:r[1]) if r[0]==n]) for n in R.NREF}
rb=R.rng_for(8,9)
for c,t in [(0,"young"),(1,"old")]:
    w5,w50=R.width(B[500][:,c]),R.width(B[50000][:,c])
    ci=R.boot_ratio(B[500][:,c],B[50000][:,c],rb)
    print(f"arm B fresh reference ages each replicate, {t}: ratio {w5/w50:.4f} [{ci[0]:.4f}, {ci[1]:.4f}] widths {100*w5:.4f} / {100*w50:.4f} pp")
print(f"side checks {time.time()-t0:.1f} s")
