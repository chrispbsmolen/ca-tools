/*
 * cstarter.c - search for cyclic "cover starters" for covering arrays.
 *
 * A covering array CA(N; t, k, v) is an N x k table over v symbols in which
 * every choice of t columns shows every one of the v^t symbol combinations in
 * at least one row.
 *
 * We look only for arrays with built-in symmetry, which makes the search far
 * smaller. Symbols are 0..g-1 (a cycle of length g) plus f fixed symbols
 * g..g+f-1, so v = g + f. We pick s "starter" rows of length k. The array is
 * every starter, rotated through all k column shifts, with every one of the g
 * cyclic symbol shifts applied (fixed symbols stay put). That gives s*k*g
 * rows. Optionally we append constant rows:
 *   mode bit 0: one all-x row for each fixed symbol x      (+f rows)
 *   mode bit 1: one all-x row for each cyclic symbol x     (+g rows)
 *
 * Search method: simulated annealing on the starter entries, minimising the
 * number of (column-set class, symbol-combination class) pairs not covered.
 *
 * usage: cstarter t k g f s mode seed seconds [T0 T1 sweep pfocus]
 * prints "FOUND ..." and the starters when the count reaches zero.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint64_t rs;
static inline uint64_t rnd(void) {
    rs ^= rs >> 12; rs ^= rs << 25; rs ^= rs >> 27;
    return rs * 2685821657736338717ULL;
}
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static int t, k, g, f, s, v, mode;
static int ncls, *cls;      /* ncls x t column indices, one row per class of t-sets under rotation */
static int ncode, *canon;   /* raw tuple code -> required type index, or -1 if not required */
static int nreq;
static int *st;             /* s x k starter symbols */
static uint16_t *cnt;       /* ncls x nreq coverage counts */
static long cost;
static int *mv;             /* k x (ncls*t) x t : positions involved when starter position p changes */
static int pw[8];
static int *rep;            /* required type index -> one raw tuple code of that type */
static double pfocus = 0.0; /* share of moves that directly repair one uncovered pair */

static int cmp_int(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }

/* canonical representative of a t-set under rotation: lexicographically smallest sorted shift */
static void canon_set(const int *in, int *out) {
    int best[8], cur[8];
    for (int i = 0; i < t; i++) best[i] = k;
    for (int j = 0; j < t; j++) {
        for (int i = 0; i < t; i++) cur[i] = ((in[i] - in[j]) % k + k) % k;
        qsort(cur, t, sizeof(int), cmp_int);
        int less = 0;
        for (int i = 0; i < t; i++) {
            if (cur[i] != best[i]) { less = cur[i] < best[i]; break; }
        }
        if (less) memcpy(best, cur, sizeof(int) * t);
    }
    memcpy(out, best, sizeof(int) * t);
}

static void build_classes(void) {
    /* enumerate t-sets containing 0, keep those equal to their canonical form */
    int cap = 1024; ncls = 0; cls = malloc(sizeof(int) * cap * t);
    int c[8], can[8];
    c[0] = 0;
    for (int i = 1; i < t; i++) c[i] = i;
    for (;;) {
        canon_set(c, can);
        if (memcmp(c, can, sizeof(int) * t) == 0) {
            if (ncls == cap) { cap *= 2; cls = realloc(cls, sizeof(int) * cap * t); }
            memcpy(cls + ncls * t, c, sizeof(int) * t); ncls++;
        }
        int i = t - 1;
        while (i >= 1 && c[i] == k - t + i) i--;
        if (i < 1) break;
        c[i]++;
        for (int j = i + 1; j < t; j++) c[j] = c[j - 1] + 1;
    }
}

static void build_types(void) {
    ncode = 1;
    for (int i = 0; i < t; i++) ncode *= v;
    pw[t - 1] = 1;
    for (int i = t - 2; i >= 0; i--) pw[i] = pw[i + 1] * v;
    canon = malloc(sizeof(int) * ncode);
    int *idx = malloc(sizeof(int) * ncode);
    for (int i = 0; i < ncode; i++) idx[i] = -2;
    nreq = 0;
    for (int code = 0; code < ncode; code++) {
        int x[8], z = -1, allfixed = 1, alleq = 1;
        for (int i = 0; i < t; i++) x[i] = (code / pw[i]) % v;
        for (int i = 0; i < t; i++) {
            if (x[i] < g) { allfixed = 0; if (z < 0) z = x[i]; }
            if (x[i] != x[0]) alleq = 0;
        }
        int cc = 0;
        for (int i = 0; i < t; i++) {
            int y = x[i] < g ? ((x[i] - z) % g + g) % g : x[i];
            cc += y * pw[i];
        }
        int excluded = 0;
        if (allfixed && alleq && (mode & 1)) excluded = 1;
        if (!allfixed && alleq && (mode & 2)) excluded = 1; /* all cyclic and equal */
        if (excluded) { canon[code] = -1; continue; }
        if (idx[cc] == -2) idx[cc] = nreq++;
        canon[code] = idx[cc];
    }
    rep = malloc(sizeof(int) * (nreq + 1));
    for (int code = 0; code < ncode; code++)
        if (canon[code] >= 0 && idx[code] == canon[code]) rep[canon[code]] = code;
    free(idx);
}

/*
 * Focused move: pick an uncovered (class, type) pair, pick a rotation and a
 * symbol shift, and overwrite the t starter positions so that pair becomes
 * covered. Returns the number of positions that change; fills their starter
 * index, position, old symbol and new symbol.
 */
static int focused(int *uj, int *up, int *uold, int *unew) {
    size_t total = (size_t)ncls * nreq, start = rnd() % total, i = start;
    do {
        if (cnt[i] == 0) break;
        if (++i == total) i = 0;
    } while (i != start);
    if (cnt[i] != 0) return 0;
    int ci = (int)(i / nreq), ty = (int)(i % nreq), code = rep[ty];
    int j = (int)(rnd() % s), a = (int)(rnd() % k), b = (int)(rnd() % g), n = 0;
    for (int c = 0; c < t; c++) {
        int x = (code / pw[c]) % v;
        if (x < g) x = (x + b) % g;
        int p = ((cls[ci * t + c] - a) % k + k) % k;
        if (st[j * k + p] != x) { uj[n] = j; up[n] = p; uold[n] = st[j * k + p]; unew[n] = x; n++; }
    }
    return n;
}

static void build_moves(void) {
    int per = ncls * t;
    mv = malloc(sizeof(int) * (size_t)k * per * t);
    for (int p = 0; p < k; p++)
        for (int ci = 0; ci < ncls; ci++)
            for (int i = 0; i < t; i++) {
                int a = ((cls[ci * t + i] - p) % k + k) % k;
                int *q = mv + ((size_t)p * per + ci * t + i) * t;
                for (int j = 0; j < t; j++) q[j] = ((cls[ci * t + j] - a) % k + k) % k;
            }
}

static void recount(void) {
    memset(cnt, 0, sizeof(uint16_t) * (size_t)ncls * nreq);
    for (int j = 0; j < s; j++)
        for (int ci = 0; ci < ncls; ci++)
            for (int a = 0; a < k; a++) {
                int raw = 0;
                for (int i = 0; i < t; i++) raw += st[j * k + ((cls[ci * t + i] - a) % k + k) % k] * pw[i];
                int ty = canon[raw];
                if (ty >= 0) cnt[(size_t)ci * nreq + ty]++;
            }
    cost = 0;
    for (size_t i = 0; i < (size_t)ncls * nreq; i++) cost += cnt[i] == 0;
}

static inline void apply(int j, int p, int nw) {
    int per = ncls * t, old = st[j * k + p];
    const int *row = st + j * k;
    const int *q = mv + (size_t)p * per * t;
    for (int ci = 0; ci < ncls; ci++) {
        uint16_t *c = cnt + (size_t)ci * nreq;
        for (int i = 0; i < t; i++, q += t) {
            int base = 0;
            for (int jj = 0; jj < t; jj++) if (jj != i) base += row[q[jj]] * pw[jj];
            int to = canon[base + old * pw[i]], tn = canon[base + nw * pw[i]];
            if (to == tn) continue;
            if (to >= 0 && --c[to] == 0) cost++;
            if (tn >= 0 && c[tn]++ == 0) cost--;
        }
    }
    st[j * k + p] = nw;
}

int main(int argc, char **argv) {
    if (argc < 9) { fprintf(stderr, "usage: cstarter t k g f s mode seed seconds [T0 T1 sweep]\n"); return 2; }
    t = atoi(argv[1]); k = atoi(argv[2]); g = atoi(argv[3]); f = atoi(argv[4]);
    s = atoi(argv[5]); mode = atoi(argv[6]);
    rs = strtoull(argv[7], 0, 10) * 0x9E3779B97F4A7C15ULL + 88172645463325252ULL;
    double seconds = atof(argv[8]);
    double T0 = argc > 9 ? atof(argv[9]) : 0.6, T1 = argc > 10 ? atof(argv[10]) : 0.15;
    long sweep = argc > 11 ? atol(argv[11]) : 400000;
    if (argc > 12) pfocus = atof(argv[12]);
    v = g + f;
    if (t < 2 || t > 6 || g < 1 || k < t) { fprintf(stderr, "bad parameters\n"); return 2; }
    for (int i = 0; i < 20; i++) rnd();
    build_classes(); build_types(); build_moves();
    st = malloc(sizeof(int) * s * k);
    cnt = malloc(sizeof(uint16_t) * (size_t)ncls * nreq);
    int N = s * k * g + ((mode & 1) ? f : 0) + ((mode & 2) ? g : 0);
    if (argc <= 11) {
        /* no sweep length given: time a few moves and size one cooling run to a third of the budget */
        for (int i = 0; i < s * k; i++) st[i] = (int)(rnd() % v);
        recount();
        clock_t b0 = clock(); int reps = 3000;
        for (int i = 0; i < reps; i++) apply((int)(rnd() % s), (int)(rnd() % k), (int)(rnd() % v));
        double per = ((double)(clock() - b0) / CLOCKS_PER_SEC + 1e-9) / reps;
        sweep = (long)(seconds / 3.0 / per);
        if (sweep < 20000) sweep = 20000;
        if (sweep > 3000000) sweep = 3000000;
    }
    long best = -1; clock_t t0 = clock(); long cycles = 0;
    while ((double)(clock() - t0) / CLOCKS_PER_SEC < seconds) {
        for (int i = 0; i < s * k; i++) st[i] = (int)(rnd() % v);
        recount();
        double T = T0, cool = pow(T1 / T0, 1.0 / (double)sweep);
        for (long it = 0; it < sweep && cost > 0; it++, T *= cool) {
            if (pfocus > 0 && urand() < pfocus) {
                int uj[8], up[8], uold[8], unew[8];
                long before = cost;
                int n = focused(uj, up, uold, unew);
                if (n == 0) continue;
                for (int q = 0; q < n; q++) apply(uj[q], up[q], unew[q]);
                long d = cost - before;
                if (d > 0 && urand() >= exp(-(double)d / T))
                    for (int q = n - 1; q >= 0; q--) apply(uj[q], up[q], uold[q]);
                continue;
            }
            int j = (int)(rnd() % s), p = (int)(rnd() % k), nw = (int)(rnd() % (v - 1));
            int old = st[j * k + p];
            if (nw >= old) nw++;
            long before = cost;
            apply(j, p, nw);
            long d = cost - before;
            if (d > 0 && urand() >= exp(-(double)d / T)) apply(j, p, old);
            if ((it & 0x3FF) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC >= seconds) break;
        }
        cycles++;
        if (best < 0 || cost < best) best = cost;
        if (cost == 0) {
            printf("FOUND t=%d k=%d g=%d f=%d s=%d mode=%d N=%d cycles=%ld secs=%.1f\n", t, k, g, f, s, mode, N,
                   cycles, (double)(clock() - t0) / CLOCKS_PER_SEC);
            for (int j = 0; j < s; j++) {
                for (int i = 0; i < k; i++) printf("%d ", st[j * k + i]);
                printf("\n");
            }
            return 0;
        }
    }
    printf("NONE t=%d k=%d g=%d f=%d s=%d mode=%d N=%d best_uncovered=%ld of %ld cycles=%ld\n", t, k, g, f, s, mode, N,
           best, (long)ncls * nreq, cycles);
    return 1;
}
