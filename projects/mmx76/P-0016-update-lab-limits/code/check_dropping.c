/* Leaving out everyone the range flags, for check_secondary.py. Written by AI (Claude). Uses only check_streams.c. */
#include "check_streams.c"
/* healthy people only; keep = how many of the latest kept samples count (0 = all). out: the rate after n people */
double dropping(const group *g, int n, int keep, int reps, uint64_t seed) {
    double *A = malloc((n + 1) * 8), *B = malloc((n + 1) * 8), *a = malloc(n * 8), *b = malloc(n * 8), sum = 0;
    st = seed * 104729 + 7;
    for (int r = 0; r < reps; r++) {
        double cL = 0, cU = 0; int got = 0, from = 0, m = 0;
        for (int t = 0; t < n; t++) {
            int j = pick(g);
            if (g->a[j] < cL || g->b[j] > cU) continue;
            a[got] = g->a[j]; b[got] = g->b[j]; put(A, m, a[got]); put(B, m, b[got]); m++; got++;
            if (keep && m > keep) { cut(A, m, a[from]); cut(B, m, b[from]); m--; from++; }
            if (m >= 20) { int c = (39 * (m + 1) + 39) / 40; if (c > m) c = m; cU = B[c - 1]; cL = A[m - c]; }
        }
        sum += below(g->as, g->aw, g->n, cL, 0) + 1 - below(g->bs, g->bw, g->n, cU, 1);
    }
    free(A); free(B); free(a); free(b);
    return sum / reps;
}
