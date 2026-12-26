// search.c: finds the classes of polynomials behind CA(66; 3, 1936, 2).
//
// Words are (label, h(a1), ..., h(a5)) with h a polynomial of degree at most 4 over GF(q), q prime, and a1..a5
// five points of GF(q). A class is the triple z = (c2, c3, c4) of the coefficients of X^2, X^3, X^4 of h. A
// chosen class brings all q^2 polynomials with these three coefficients, and all of them carry the same label.
// Classes are numbered z = c2 + q c3 + q^2 c4.
//
// Two rules are used.
// Rule A. Call two classes "apart" when their difference d = z - z' lies in none of the ten planes
//         d2 + e1 d3 + (e1^2 - e2) d4 = 0, one plane for each three of the five points, with e1 the sum and e2
//         the sum of the pairwise products of the three. (On a plane, a word of one class and a word of the other
//         can agree at those three points.)
// Rule B. Call two classes "in conflict" when their difference is a nonzero multiple of (e2, -e1, 1), taken over
//         four of the five points. (Then two of their words can agree at those four points.)
// The search looks for a set K of classes that all get label 0 and a set V of classes that each get a label of
// their own, such that every class of K is apart from every other chosen class, and no two classes of V are in
// conflict. V has at most q - 1 classes, since label 0 is taken. It reports the largest |K| + |V| with |K| >= 2.
//
// The search is exhaustive and has no random numbers and no time limit: every set K that holds the class 0 is
// visited (classes in increasing number), unless a count shows it cannot beat the best found so far.
// The words are tested directly by build.c, so nothing rests on the two rules.
//
// usage: search q a1 a2 a3 a4 a5 outfile
// outfile: first line "q a1 a2 a3 a4 a5", then one line per class, "K c2 c3 c4" or "V c2 c3 c4".
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 2197
#define NW 35
static int q, n, nw, vmax;
static int A[5], nrm[10][3], Lv[5][3];
static uint64_t adj[MAXN][NW], conf[MAXN][NW];
static int best, bestK[64], bestKn, bestV[64], bestVn;
static int Kst[64];
static long long nodes, cliques[64], inexact;
static int maxc[64], maxk;

#define CONF(x, y) ((conf[x][(y) >> 6] >> ((y) & 63)) & 1)
static inline int pcnt(const uint64_t *b) { int s = 0; for (int i = 0; i < nw; i++) s += __builtin_popcountll(b[i]); return s; }

static int misbest, miscap, *misout, misstop;
static void mis(int *cand, int nc, int *cur, int ncur) {
    if (misstop || ncur + nc <= misbest) return;
    int piv = -1;
    for (int i = 0; i < nc && piv < 0; i++) for (int j = i + 1; j < nc; j++) if (CONF(cand[i], cand[j])) { piv = i; break; }
    if (piv < 0) {
        misbest = ncur + nc;
        for (int i = 0; i < ncur; i++) misout[i] = cur[i];
        for (int i = 0; i < nc; i++) misout[ncur + i] = cand[i];
        if (misbest >= miscap) misstop = 1;
        return;
    }
    int nb[512], m = 0, v = cand[piv];
    for (int i = 0; i < nc; i++) if (i != piv && !CONF(v, cand[i])) nb[m++] = cand[i];
    cur[ncur] = v; mis(nb, m, cur, ncur + 1);                 // take v
    m = 0; for (int i = 0; i < nc; i++) if (i != piv) nb[m++] = cand[i];
    mis(nb, m, cur, ncur);                                    // leave v
}

// largest conflict-free subset of the classes in cn, stopped at cap; out[] gets the classes
static int vsel(const uint64_t *cn, int cap, int *out) {
    static int pts[MAXN]; int c = 0;
    for (int w = 0; w < nw; w++) { uint64_t x = cn[w]; while (x) { int b = __builtin_ctzll(x); x &= x - 1; pts[c++] = w * 64 + b; } }
    int m = 0;
    for (int i = 0; i < c && m < cap; i++) {
        int z = pts[i], ok = 1;
        for (int j = 0; j < m; j++) if (CONF(z, out[j])) { ok = 0; break; }
        if (ok) out[m++] = z;
    }
    if (m >= cap || m == c) return m;
    if (c > 400) { inexact++; return m; }                     // greedy only (counted and reported)
    static int cur[MAXN], res[MAXN];
    misbest = m; miscap = cap; misout = res; misstop = 0;
    mis(pts, c, cur, 0);
    if (misbest > m) { m = misbest < cap ? misbest : cap; for (int i = 0; i < m; i++) out[i] = res[i]; }
    return m;
}

static void rec(int k, const uint64_t *cn, int last) {
    nodes++; cliques[k]++;
    if (k > maxk) maxk = k;
    int c = pcnt(cn);
    if (c > maxc[k]) maxc[k] = c;
    if (k >= 2 && k + (c < vmax ? c : vmax) > best) {
        int tmp[MAXN]; int nu = vsel(cn, vmax, tmp);
        if (k + nu > best) {
            best = k + nu; bestKn = k; bestVn = nu;
            memcpy(bestK, Kst, sizeof(int) * k); memcpy(bestV, tmp, sizeof(int) * nu);
        }
    }
    if (k + c <= best) return;
    int ext = 0;                                              // classes that can still join K in this branch
    for (int w = 0; w < nw; w++) {
        uint64_t x = cn[w];
        if (w * 64 + 63 <= last) continue;
        if (w == (last >> 6)) x &= ~((2ULL << (last & 63)) - 1);
        ext += __builtin_popcountll(x);
    }
    for (int w = last >> 6; w < nw; w++) {
        uint64_t x = cn[w];
        if (w == (last >> 6)) x &= ~((2ULL << (last & 63)) - 1);
        while (x) {
            if (k + ext + (c < vmax ? c : vmax) <= best) return;
            int b = __builtin_ctzll(x); x &= x - 1; int z = w * 64 + b;
            uint64_t ncn[NW];
            for (int i = 0; i < nw; i++) ncn[i] = cn[i] & adj[z][i];
            Kst[k] = z; rec(k + 1, ncn, z);
            ext--;
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: search q a1 a2 a3 a4 a5 outfile\n"); return 2; }
    q = atoi(argv[1]); n = q * q * q; nw = (n + 63) / 64; vmax = q - 1;
    if (q < 5 || q > 13) { fprintf(stderr, "q must be a prime from 5 to 13\n"); return 2; }
    for (int i = 0; i < 5; i++) A[i] = atoi(argv[2 + i]) % q;
    int t = 0;
    for (int i = 0; i < 5; i++) for (int j = i + 1; j < 5; j++) for (int k = j + 1; k < 5; k++) {
        int e1 = (A[i] + A[j] + A[k]) % q, e2 = (A[i] * A[j] + A[i] * A[k] + A[j] * A[k]) % q;
        nrm[t][0] = 1; nrm[t][1] = e1; nrm[t][2] = ((e1 * e1 - e2) % q + q) % q; t++;
    }
    for (int i = 0; i < 5; i++) {
        int e1 = 0, e2 = 0;
        for (int j = 0; j < 5; j++) if (j != i) { e1 += A[j]; for (int k = j + 1; k < 5; k++) if (k != i) e2 += A[j] * A[k]; }
        Lv[i][0] = e2 % q; Lv[i][1] = ((-e1) % q + q) % q; Lv[i][2] = 1;
    }
    static unsigned char a0[MAXN], c0[MAXN];
    int deg = 0;
    for (int z = 1; z < n; z++) {
        int v[3] = { z % q, (z / q) % q, z / (q * q) }, ok = 1;
        for (int p = 0; p < 10 && ok; p++) if ((nrm[p][0] * v[0] + nrm[p][1] * v[1] + nrm[p][2] * v[2]) % q == 0) ok = 0;
        a0[z] = ok; deg += ok;
        for (int i = 0; i < 5; i++) for (int l = 1; l < q; l++)
            if ((l * Lv[i][0]) % q == v[0] && (l * Lv[i][1]) % q == v[1] && (l * Lv[i][2]) % q == v[2]) c0[z] = 1;
    }
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) {
        int d = ((y % q - x % q + q) % q) + q * (((y / q) % q - (x / q) % q + q) % q) + q * q * ((y / (q * q) - x / (q * q) + q) % q);
        if (a0[d]) adj[x][y >> 6] |= 1ULL << (y & 63);
        if (c0[d]) conf[x][y >> 6] |= 1ULL << (y & 63);
    }
    best = 0; Kst[0] = 0;
    rec(1, adj[0], 0);
    printf("search: q=%d points=%d,%d,%d,%d,%d classes apart from a given class: %d of %d\n", q, A[0], A[1], A[2], A[3], A[4], deg, n - 1);
    printf("search: best = %d classes (|K| = %d with label 0, |V| = %d with own labels), sets K visited = %lld, greedy-only steps = %lld\n",
           best, bestKn, bestVn, nodes, inexact);
    printf("search: K ="); for (int i = 0; i < bestKn; i++) printf(" (%d,%d,%d)", bestK[i] % q, (bestK[i] / q) % q, bestK[i] / (q * q));
    printf("\nsearch: V ="); for (int i = 0; i < bestVn; i++) printf(" (%d,%d,%d)", bestV[i] % q, (bestV[i] / q) % q, bestV[i] / (q * q));
    printf("\n");
    FILE *f = fopen(argv[7], "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", argv[7]); return 2; }
    fprintf(f, "%d %d %d %d %d %d\n", q, A[0], A[1], A[2], A[3], A[4]);
    for (int i = 0; i < bestKn; i++) fprintf(f, "K %d %d %d\n", bestK[i] % q, (bestK[i] / q) % q, bestK[i] / (q * q));
    for (int i = 0; i < bestVn; i++) fprintf(f, "V %d %d %d\n", bestV[i] % q, (bestV[i] / q) % q, bestV[i] / (q * q));
    fclose(f);
    return 0;
}
