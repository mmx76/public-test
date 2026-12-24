/* Maximum likelihood offsets (a in log average, b in log spread) of a generalized gamma chart, by damped Newton with exact derivatives.
   Same likelihood as gg_ll in P-0008's dist.py; test_engine.py checks the answers against P-0008's refit().
   L (rows of n log values minus log average), G (log spread), nu (one per row), prior (SDs of a and b, or 0 for none). Build: see engine.py */
#include <math.h>
static void psi12(double x, double *p, double *q) {            /* digamma and trigamma, x > 0 */
  double s = 0, t = 0; while (x < 12) { s -= 1 / x; t += 1 / (x * x); x += 1; } double r = 1 / x, u = r * r;
  *p = s + log(x) - .5 * r - u * (1. / 12 - u * (1. / 120 - u * (1. / 252 - u * (1. / 240 - u / 132)))); *q = t + r + .5 * u + r * u * (1. / 6 - u * (1. / 30 - u * (1. / 42 - u * (1. / 30 - u * 5 / 66)))); }
static double eval(int n, const double *D, const double *G, double nu, double a, double b, double pa, double pb, double *g, double *h) {
  double f = 0, ln = log(fabs(nu)); int sg; if (g) g[0] = g[1] = h[0] = h[1] = h[2] = 0;
  for (int j = 0; j < n; j++) { double lth = -2 * (G[j] + b + ln), th = exp(lth), lz = nu * (D[j] - a), e = exp(lz); f += th * (lth + lz - e) - lgamma_r(th, &sg);
    if (g) { double p, q; psi12(th, &p, &q); double A = lth + lz - e + 1 - p, c = nu * th * (1 - e); g[0] -= c; g[1] -= 2 * th * A; h[0] -= nu * nu * th * e; h[1] += 2 * c; h[2] += 4 * th * A + 4 * th * (1 - th * q); } }
  if (pa > 0) { f -= .5 * a * a / (pa * pa); if (g) { g[0] -= a / (pa * pa); h[0] -= 1 / (pa * pa); } } if (pb > 0) { f -= .5 * b * b / (pb * pb); if (g) { g[1] -= b / (pb * pb); h[2] -= 1 / (pb * pb); } } return f; }
int ggfit(int B, int n, const double *D, const double *G, const double *nu0, const double *prior, double *out) {
  int bad = 0; for (int i = 0; i < B; i++) { const double *d = D + (long)i * n, *s = G + (long)i * n; double nu = fabs(nu0[i]) < 1e-3 ? 1e-3 : nu0[i], a = 0, b = 0, g[2], h[3], pa = prior[2*i], pb = prior[2*i+1]; int k, done = 0;
    double f = eval(n, d, s, nu, a, b, pa, pb, g, h);
    for (k = 0; k < 100 && !done; k++) { double A = -h[0], C = -h[1], E = -h[2], m = 0; while (A + m <= 0 || (A + m) * (E + m) - C * C <= 1e-12 * (A + m) * (E + m)) m = m ? m * 4 : 1e-3 * (fabs(A) + fabs(E)) + 1e-9;
      double det = (A + m) * (E + m) - C * C, da = ((E + m) * g[0] - C * g[1]) / det, db = ((A + m) * g[1] - C * g[0]) / det, big = fmax(fabs(da), fabs(db)); if (big > 1) { da /= big; db /= big; } double t = 1, fn = 0; int ok = 0;
      for (int r = 0; r < 50; r++) { fn = eval(n, d, s, nu, a + t * da, b + t * db, pa, pb, 0, 0); if (isfinite(fn) && fn >= f - 1e-10 * fabs(f)) { ok = 1; break; } t *= .5; }
      if (!ok) { done = fabs(da) + fabs(db) < 1e-5; break; } a += t * da; b += t * db; if (a > 2) a = 2; if (a < -2) a = -2; if (b > 2) b = 2; if (b < -2) b = -2; done = fabs(t * da) < 1e-7 && fabs(t * db) < 1e-7; f = eval(n, d, s, nu, a, b, pa, pb, g, h); }
    out[2*i] = a; out[2*i+1] = b; bad += !done; } return bad; }
