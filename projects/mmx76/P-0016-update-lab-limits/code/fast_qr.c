/* Exact quantile regression by walking along edges, for data without ties. Written by AI (Claude).
   Minimises sum of tau*max(r,0) + (1-tau)*max(-r,0), r = y - X b. The solution passes through p points (the basis).
   From a vertex it leaves along the steepest edge and stops where the slope along that edge turns positive.
   Returns the number of pivots, or -1 if it didn't finish. basis[] holds the starting points and the final ones. */
#include <math.h>
#include <stdlib.h>
#define P 4
static int invert(double a[P][P], double inv[P][P]) {
    for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) inv[i][j] = i == j;
    for (int c = 0; c < P; c++) {
        int q = c;
        for (int r = c + 1; r < P; r++) if (fabs(a[r][c]) > fabs(a[q][c])) q = r;
        if (fabs(a[q][c]) < 1e-11) return 0;
        for (int j = 0; j < P; j++) { double t = a[c][j]; a[c][j] = a[q][j]; a[q][j] = t; t = inv[c][j]; inv[c][j] = inv[q][j]; inv[q][j] = t; }
        double d = a[c][c];
        for (int j = 0; j < P; j++) { a[c][j] /= d; inv[c][j] /= d; }
        for (int r = 0; r < P; r++) if (r != c) { double f = a[r][c]; if (f != 0) for (int j = 0; j < P; j++) { a[r][j] -= f * a[c][j]; inv[r][j] -= f * inv[c][j]; } }
    }
    return 1;
}
typedef struct { double t, w; int i; } step;
static int cmp(const void *a, const void *b) { double d = ((step *)a)->t - ((step *)b)->t; return (d > 0) - (d < 0); }

int fit(const double *X, const double *y, int n, double tau, int *basis, double *b) {
    double *r = malloc(n * sizeof(double)); char *in = calloc(n, 1); step *s = malloc(n * sizeof(step));
    int it, done = -1;
    for (it = 0; it < 20000; it++) {
        double A[P][P], V[P][P], g[P] = {0};
        for (int i = 0; i < n; i++) in[i] = 0;
        for (int k = 0; k < P; k++) { in[basis[k]] = 1; for (int j = 0; j < P; j++) A[k][j] = X[basis[k] * P + j]; }
        if (!invert(A, V)) break;
        for (int j = 0; j < P; j++) { b[j] = 0; for (int k = 0; k < P; k++) b[j] += V[j][k] * y[basis[k]]; }
        for (int i = 0; i < n; i++) if (!in[i]) {
            const double *x = X + i * P;
            r[i] = y[i] - (x[0] * b[0] + x[1] * b[1] + x[2] * b[2] + x[3] * b[3]);
            double psi = r[i] > 0 ? tau : tau - 1;
            for (int j = 0; j < P; j++) g[j] += psi * x[j];
        }
        /* moving point k's fitted value up by one adds V[.][k] to b: slope = (1 - tau) - g.V ; down: tau + g.V */
        int leave = -1, sign = 0; double best = -1e-9;
        for (int k = 0; k < P; k++) {
            double gv = 0; for (int j = 0; j < P; j++) gv += g[j] * V[j][k];
            if (1 - tau - gv < best) { best = 1 - tau - gv; leave = k; sign = 1; }
            if (tau + gv < best) { best = tau + gv; leave = k; sign = -1; }
        }
        if (leave < 0) { done = it; break; }
        int m = 0;
        for (int i = 0; i < n; i++) if (!in[i]) {
            const double *x = X + i * P; double d = 0;
            for (int j = 0; j < P; j++) d += x[j] * V[j][leave];
            d *= sign;
            if (d != 0 && r[i] / d > 0) { s[m].t = r[i] / d; s[m].w = fabs(d); s[m].i = i; m++; }
        }
        qsort(s, m, sizeof(step), cmp);
        double slope = best; int e = -1;
        for (int q = 0; q < m; q++) { slope += s[q].w; if (slope > 0) { e = s[q].i; break; } }
        if (e < 0) break;
        basis[leave] = e;
    }
    free(r); free(in); free(s);
    return done;
}
