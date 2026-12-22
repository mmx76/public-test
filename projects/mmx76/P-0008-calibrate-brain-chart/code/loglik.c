/* Log-likelihood sums for the GG and BCT refits, same formulas as gg_ll and bct_ll in dist.py. Build: see fastll.py */
#include <math.h>
/* continued fraction for the incomplete beta function (modified Lentz) */
static double cf(double a, double b, double x) {
  double c = 1, d = 1 - (a + b) * x / (a + 1); if (fabs(d) < 1e-300) d = 1e-300; d = 1 / d; double h = d;
  for (int m = 1; m < 1000; m++) { double m2 = 2 * m, q = m * (b - m) * x / ((a + m2 - 1) * (a + m2));
    d = 1 + q * d; if (fabs(d) < 1e-300) d = 1e-300; c = 1 + q / c; if (fabs(c) < 1e-300) c = 1e-300; d = 1 / d; h *= d * c;
    q = -(a + m) * (a + b + m) * x / ((a + m2) * (a + m2 + 1));
    d = 1 + q * d; if (fabs(d) < 1e-300) d = 1e-300; c = 1 + q / c; if (fabs(c) < 1e-300) c = 1e-300; d = 1 / d; double e = d * c; h *= e; if (fabs(e - 1) < 1e-15) break; }
  return h;
}
/* log P(T <= b) for b > 0 and v degrees of freedom; lbeta = log Beta(v/2, 1/2) */
static double log_t_cdf(double b, double v, double lbeta) {
  double x = v / (v + b * b), a = v / 2, y = b * b / (v + b * b), l = a * log(x) + .5 * log(y) - lbeta;
  if (l < -40) return 0;
  double front = exp(l), I = x < (a + 1) / (a + 2.5) ? front * cf(a, .5, x) / a : 1 - front * cf(.5, a, y) / .5;
  return log1p(-.5 * I);
}
/* D = log(y / mu), ls = log(sigma), both B x n; off: B x 4; nu0, tau0: B; ly: sum of log y per row */
void gg(int B, int n, const double *D, const double *ls, const double *nu0, const double *ly, const double *off, double *out) {
  for (int i = 0; i < B; i++) { double nu = nu0[i] + off[4*i+2]; if (fabs(nu) < 1e-3) nu = 1e-3; double s = 0, ln = log(fabs(nu)); int sg;
    for (int j = 0; j < n; j++) { double lth = -2 * (ls[(long)i*n+j] + off[4*i+1] + ln), th = exp(lth), lz = nu * (D[(long)i*n+j] - off[4*i]);
      s += ln + th * (lth + lz - exp(lz)) - lgamma_r(th, &sg); }
    out[i] = s - ly[i]; } }
/* is0 = 1 / sigma, B x n. The truncation term log P(T <= b) is smooth in log(sigma), so its sum over a row is taken from K Chebyshev
   points: pt (B x K, log sigma at the points) and wt (B x K, summed interpolation weights). K = 0: computed person by person. */
void bct(int B, int n, int K, const double *D, const double *is0, const double *sls, const double *pt, const double *wt, const double *nu0, const double *tau0, const double *ly, const double *off, double *out) {
  int sg; for (int i = 0; i < B; i++) { double nu = nu0[i] + off[4*i+2]; if (fabs(nu) < 1e-3) nu = 1e-3; double tau = tau0[i] * exp(off[4*i+3]), s = 0, a = off[4*i], eb = exp(-off[4*i+1]), r = eb / nu;
    double lb = lgamma_r(tau / 2, &sg) + lgamma_r(.5, &sg) - lgamma_r((tau + 1) / 2, &sg), k0 = -lb - .5 * log(tau), sl = 0, sq = 0; const double *d = D + (long)i * n, *q = is0 + (long)i * n;
    _Pragma("omp simd reduction(+:sl,sq)")
    for (int j = 0; j < n; j++) { double l = d[j] - a, z = expm1(nu * l) * r * q[j]; sl += l; sq += log1p(z * z / tau); }
    s = nu * sl - sls[i] - n * off[4*i+1] + n * k0 - (tau + 1) / 2 * sq;
    if (K) for (int k = 0; k < K; k++) s -= wt[(long)i*K+k] * log_t_cdf(exp(-pt[(long)i*K+k]) * eb / fabs(nu), tau, lb);
    else for (int j = 0; j < n; j++) s -= log_t_cdf(q[j] * eb / fabs(nu), tau, lb);
    out[i] = s - ly[i]; } }
