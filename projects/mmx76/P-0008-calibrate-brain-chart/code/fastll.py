"""Compiled log-likelihoods for refit.py. Compiles loglik.c with gcc on first use, in the user's cache folder."""
import ctypes, hashlib, os, subprocess
import numpy as np
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loglik.c"); d = os.path.expanduser("~/.cache/p0008"); os.makedirs(d, exist_ok=True)
so = f"{d}/loglik-{hashlib.sha256(open(src, 'rb').read()).hexdigest()[:12]}-simd.so"
if not os.path.exists(so): subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp-simd", "-fPIC", "-shared", src, "-o", f"{so}.{os.getpid()}", "-lm"], check=True); os.replace(f"{so}.{os.getpid()}", so)
C = ctypes.CDLL(so); P = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double))

def cheb(K):
    x = np.cos(np.pi * (np.arange(K) + .5) / K); M = np.cos(np.arange(K)[:, None] * np.arccos(x)) * 2 / K; M[0] /= 2; return x, M
CH = {K: cheb(K) for K in (6, 12)}                               # 6 points when sigma varies little within a site, otherwise 12

class Data:
    """Calibration samples (B, n) with their chart parameters; nu and tau are constant within a site."""
    def __init__(s, y=None, par=None, fam=None):
        if y is None: return
        B, n = y.shape; row = lambda p: np.ascontiguousarray(np.broadcast_to(p, (B, n))[:, 0], float); L = np.log(y); ls = np.ascontiguousarray(np.broadcast_to(np.log(par[1]), (B, n)), float)
        s.fam = fam; s.a = dict(D=np.ascontiguousarray(L - np.log(par[0]), float), ly=L.sum(1), nu=row(par[2]))
        if fam == "GG": s.a["ls"] = ls; return
        s.a.update(tau=row(par[3]), is0=np.exp(-ls), sls=ls.sum(1), pt=np.zeros((B, 1)), wt=np.zeros((B, 1)))
        half = (ls.max() - ls.min()) / 2; K = 6 if half < .2 else 12; s.K = K if n > K else 0
        if s.K:
            NOD, TM = CH[K]; mid, h = (ls.max(1) + ls.min(1))[:, None] / 2, np.maximum((ls.max(1) - ls.min(1)) / 2, 1e-6)[:, None]; x = np.arccos(np.clip((ls - mid) / h, -1, 1))
            s.a["pt"] = mid + h * NOD; s.a["wt"] = np.ascontiguousarray(np.stack([np.cos(m * x).sum(1) for m in range(K)], 1) @ TM)
    def take(s, i):
        o = Data(); o.fam = s.fam; o.a = {k: v[i] for k, v in s.a.items()}; o.K = getattr(s, "K", 0); return o
    def ll(s, off, prior=None):
        a = s.a; B, n = a["D"].shape; off = np.ascontiguousarray(np.broadcast_to(off, (B, 4)), float); v = np.empty(B); p = lambda *k: [P(a[x]) for x in k]
        if s.fam == "GG": C.gg(B, n, *p("D", "ls", "nu", "ly"), P(off), P(v))
        else: C.bct(B, n, s.K, *p("D", "is0", "sls", "pt", "wt", "nu", "tau", "ly"), P(off), P(v))
        if prior is not None: v = v - .5 * ((off[:, :2] / prior) ** 2).sum(1)
        return np.where(np.isfinite(v), v, -1e12)
