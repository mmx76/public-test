# Realized FPR of a split-conformal one-sided limit at level a from n exchangeable
# calibration controls: FPR = F(Y_(k)), k = floor(a(n+1)), distributed Beta(k, n+1-k).
# Quantiles by bisection on the exact binomial identity P(Beta(k,m)<=x)=P(Bin(k+m-1,x)>=k).
import math, sys
def beta_cdf(x,k,m):
    N=k+m-1; s=0.0
    # P(Bin(N,x)>=k) via log terms
    for j in range(k,N+1):
        s+=math.exp(math.lgamma(N+1)-math.lgamma(j+1)-math.lgamma(N-j+1)+j*math.log(x)+(N-j)*math.log1p(-x))
    return s
def q(p,k,m):
    lo,hi=0.0,1.0
    for _ in range(80):
        mid=(lo+hi)/2
        (lo,hi)=(mid,hi) if beta_cdf(mid,k,m)<p else (lo,mid)
    return lo
for a in (0.01,0.05):
    print(f"level {a}")
    for n in (39,99,119,199,299,499,999,1999,4999):
        k=math.floor(a*(n+1))
        if k<1: print(n,"no finite limit"); continue
        m=n+1-k
        print(f"  n={n:5d} k={k:3d} mean={k/(n+1):.4f} 2.5%={q(.025,k,m):.4f} 97.5%={q(.975,k,m):.4f}")
