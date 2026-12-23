/* A second, separate version of the NHANES streams, written from the plan's text and not from learn.py or nhanes.py.
   Written by AI (Claude). Every quantity is found by direct counting or summing, without the shortcuts of learn.py. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static uint64_t st;
static double unif(void) {                                     /* splitmix64, in (0, 1) */
    uint64_t z = (st += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; z ^= z >> 31;
    return ((z >> 11) + 0.5) / 9007199254740992.0;
}
static double qnormal(double p) {                              /* bisection on erfc */
    double a = -9, b = 9;
    for (int i = 0; i < 60; i++) { double m = (a + b) / 2; if (0.5 * erfc(-m / sqrt(2)) < p) a = m; else b = m; }
    return (a + b) / 2;
}
static int up(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
/* one group in one cycle: y - L, y - U and position for each person, cumulative weights in the order given, and
   sorted copies with cumulative weights for the two tails */
typedef struct { int n; const double *a, *b, *s, *cum, *as, *aw, *bs, *bw; } group;
static int pick(const group *g) { double u = unif(); int lo = 0, hi = g->n - 1; while (lo < hi) { int m = (lo + hi) / 2; if (g->cum[m] > u) hi = m; else lo = m + 1; } return lo; }
static double below(const double *x, const double *cw, int n, double c, int equal) {   /* weight of x < c, or x <= c */
    int lo = 0, hi = n; while (lo < hi) { int m = (lo + hi) / 2; if (equal ? x[m] <= c : x[m] < c) lo = m + 1; else hi = m; }
    return lo ? cw[lo - 1] : 0;
}
static void put(double *v, int n, double x) { int i = n; while (i > 0 && v[i - 1] > x) { v[i] = v[i - 1]; i--; } v[i] = x; }
static void cut(double *v, int n, double x) { int i = 0; while (v[i] != x) i++; memmove(v + i, v + i + 1, (n - i - 1) * sizeof(double)); }

/* rule 0 never, 1 all, 2 last 79, 3 restart. G: healthy then unhealthy group for each state.
   out: 6 sums over streams at each t = 0..n: rate, doubled, |rate - 5%|, unhealthy flagged, lower tail, width added */
void run(const group *G, int states, const int *size, double share, int rule, int reps, uint64_t seed, double *out, double *alarms) {
    int n = 0; for (int i = 0; i < states; i++) n += size[i];
    double *a = malloc(n * 8), *b = malloc(n * 8), *s = malloc(n * 8), *A = malloc((n + 1) * 8), *B = malloc((n + 1) * 8), *S = malloc((n + 1) * 8);
    double (*cum)[4] = malloc((n + 1) * sizeof *cum); const double k = log(1.5);
    st = seed * 7919 + 13;
    for (int r = 0; r < reps; r++) {
        int t = 0;
        for (int q = 0; q < states; q++) for (int i = 0; i < size[q]; i++, t++) {
            const group *g = &G[2 * q + (share > 0 && unif() < share)]; int j = pick(g);
            a[t] = g->a[j]; b[t] = g->b[j]; s[t] = g->s[j];
        }
        double cL = 0, cU = 0; int from = 0, m = 0, seg = 0;    /* kept: from..t-1, m of them; seg steps seen by the monitor */
        for (t = 0; t <= n; t++) {
            int q = 0, e = size[0]; while (q < states - 1 && t >= e) e += size[++q];
            const group *h = &G[2 * q], *w = h + 1;
            double low = below(h->as, h->aw, h->n, cL, 0), high = 1 - below(h->bs, h->bw, h->n, cU, 1), f = low + high;
            double *o = out + 6 * t;
            o[0] += f; o[1] += f > 0.10; o[2] += fabs(f - 0.05); o[4] += low; o[5] += cU - cL;
            if (w->n) o[3] += below(w->as, w->aw, w->n, cL, 0) + 1 - below(w->bs, w->bw, w->n, cU, 1);
            if (t == n) break;
            if (rule == 0) continue;
            int ring = 0;
            if (rule == 3) {
                int less = 0, same = 0; for (int i = 0; i < m; i++) { less += S[i] < s[t]; same += S[i] == s[t]; }
                double z = qnormal((less + unif() * (same + 1)) / (m + 1)), total = 0;
                double g[4] = { z - .5, -z - .5, -k + z * z / 2 * (1 - 1 / 2.25), k + z * z / 2 * (1 - 2.25) };
                if (!seg) for (int c = 0; c < 4; c++) cum[0][c] = 0;
                for (int c = 0; c < 4; c++) cum[seg + 1][c] = cum[seg][c] + g[c];
                seg++;
                double lead = -1; int bet = 0;
                for (int c = 0; c < 4; c++) { double R = 0; for (int i = 0; i < seg; i++) R += exp(cum[seg][c] - cum[i][c]); total += R; if (R > lead) { lead = R; bet = c; } }
                if (total / 4 >= 1000) {
                    int best = seg - 1; for (int i = seg - 1; i >= 0; i--) if (cum[i][bet] < cum[best][bet]) best = i;
                    ring = seg - best; if (ring < 20) ring = 20;
                }
            }
            put(A, m, a[t]); put(B, m, b[t]); put(S, m, s[t]); m++;
            if (rule == 2 && m > 79) { cut(A, m, a[from]); cut(B, m, b[from]); cut(S, m, s[from]); m--; from++; }
            if (ring) {
                alarms[t]++; if (ring > m) ring = m;
                from = t + 1 - ring; m = ring; seg = 0;
                memcpy(A, a + from, m * 8); memcpy(B, b + from, m * 8); memcpy(S, s + from, m * 8);
                qsort(A, m, 8, up); qsort(B, m, 8, up); qsort(S, m, 8, up);
            }
            if (m >= 20) {
                int c = (39 * (m + 1) + 39) / 40; if (c > m) c = m;
                cU = B[c - 1]; cL = A[m - c];
            }
        }
    }
    free(a); free(b); free(s); free(A); free(B); free(S); free(cum);
}
