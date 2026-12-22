/*
 * search.c - the harness's default solver: simulated annealing for a covering array CA(N; t, k, v),
 * stopping on a MOVE COUNT, never on a clock, so the same arguments give the same
 * array on any machine.
 *
 * Usage:
 *   search t k v N_start seed moves outfile
 *
 * It starts from a random N_start x k array. Each move picks an uncovered interaction (a set of t
 * columns and a tuple of symbols not yet in any row) and looks for rows that differ from the tuple in
 * exactly one of its columns; changing that one cell covers it. Of up to 16 such rows it takes the change
 * that leaves the fewest interactions uncovered, or writes the whole tuple into a random row when that
 * is better.
 * A move that leaves fewer interactions uncovered is kept; a worse one is kept with a probability that
 * falls to zero over the run (integer arithmetic only, no exp(), no floating point, so no library can
 * change the outcome). When every interaction is covered, the array is written to outfile, one row is
 * removed and the search goes on with N - 1, until the move budget is spent.
 *
 * Output on stdout, one line per attempt and a final line:
 *   attempt N=<n> moves=<used> result=covered|budget_spent uncovered=<u>
 *   best N=<n>        (or "best none" when no N was covered)
 * Exit status: 0 = ran to the end of the budget, 2 = bad arguments or the size is over the limit.
 *
 * The method is the textbook one (simulated annealing for covering arrays, Nurmela 2004; Torres-Jimenez
 * and Rodriguez-Tello 2012); this is a small implementation written for the harness, not a record tool.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAX_T 6
#define SAMPLE 16           /* candidate rows tried per move */
#define MAX_ENTRIES (1u << 26)   /* coverage counters: C(k,t) * v^t */

static uint64_t rng_s;
static uint64_t rnd(void) {      /* splitmix64 */
    uint64_t z = (rng_s += 0x9E3779B97F4A7C15ull);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
    return z ^ (z >> 31);
}
static uint32_t below(uint32_t n) { return (uint32_t)(((rnd() >> 32) * (uint64_t)n) >> 32); }

static int T, K, V, N;
static int nsets, vt;
static int *sets;          /* nsets x T columns */
static int *sets_of_col;   /* for each column, the sets containing it */
static int *nsets_of_col, maxper;
static uint32_t *cnt;      /* nsets x vt counters */
static uint32_t *unc, *where, nunc;  /* list of uncovered ids, position of each id (UINT32_MAX = covered) */
static unsigned char *A;   /* N x K */

static void mark_covered(uint32_t id) {
    uint32_t p = where[id], last = unc[--nunc];
    unc[p] = last; where[last] = p; where[id] = UINT32_MAX;
}
static void mark_uncovered(uint32_t id) { where[id] = nunc; unc[nunc++] = id; }

static uint32_t code_of(int r, int s) {
    uint32_t c = 0; const int *cols = sets + (size_t)s * T;
    for (int i = 0; i < T; i++) c = c * V + A[(size_t)r * K + cols[i]];
    return c;
}

/* set cell (r,c) to b, updating counters and the uncovered list */
static void set_cell(int r, int c, int b) {
    int a = A[(size_t)r * K + c];
    if (a == b) return;
    for (int j = 0; j < nsets_of_col[c]; j++) {
        int s = sets_of_col[c * maxper + j];
        uint32_t old = code_of(r, s), id = (uint32_t)s * vt + old;
        if (--cnt[id] == 0) mark_uncovered(id);
    }
    A[(size_t)r * K + c] = (unsigned char)b;
    for (int j = 0; j < nsets_of_col[c]; j++) {
        int s = sets_of_col[c * maxper + j];
        uint32_t nw = code_of(r, s), id = (uint32_t)s * vt + nw;
        if (cnt[id]++ == 0) mark_covered(id);
    }
}

static void rebuild(void) {
    memset(cnt, 0, sizeof(uint32_t) * (size_t)nsets * vt);
    for (int s = 0; s < nsets; s++)
        for (int r = 0; r < N; r++) cnt[(size_t)s * vt + code_of(r, s)]++;
    nunc = 0;
    for (uint32_t id = 0; id < (uint32_t)nsets * vt; id++) {
        if (cnt[id] == 0) mark_uncovered(id); else where[id] = UINT32_MAX;
    }
}

static int write_array(const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    for (int r = 0; r < N; r++) {
        for (int c = 0; c < K; c++) fprintf(f, c ? " %d" : "%d", A[(size_t)r * K + c]);
        fputc('\n', f);
    }
    return fclose(f);
}

/* probability (scale 2^32) of keeping a move that uncovers d more interactions, at "heat" p1 (scale 2^32) */
static uint64_t keep_prob(uint64_t p1, int d) {
    uint64_t p = p1;
    for (int i = 1; i < d && p; i++) p = (p * p1) >> 32;
    return p;
}

int main(int argc, char **argv) {
    if (argc != 8) {
        fprintf(stderr, "usage: search t k v N_start seed moves outfile\n");
        return 2;
    }
    T = atoi(argv[1]); K = atoi(argv[2]); V = atoi(argv[3]); N = atoi(argv[4]);
    rng_s = strtoull(argv[5], 0, 10);
    long long moves = atoll(argv[6]);
    const char *out = argv[7];
    if (T < 2 || T > MAX_T || K < T || V < 2 || V > 255 || N < 1 || moves < 1) {
        fprintf(stderr, "search: bad arguments\n"); return 2;
    }
    /* nsets = C(K,T), vt = V^T, with overflow guarded by the entry limit */
    double ns = 1; for (int i = 0; i < T; i++) ns = ns * (K - i) / (i + 1);
    double vv = 1; for (int i = 0; i < T; i++) vv *= V;
    if (ns * vv > MAX_ENTRIES || (double)N * K > 1e8) {
        fprintf(stderr, "search: size over the limit (C(k,t) * v^t = %.0f, at most %u)\n", ns * vv, MAX_ENTRIES);
        return 2;
    }
    nsets = (int)(ns + 0.5); vt = (int)(vv + 0.5);
    sets = malloc(sizeof(int) * (size_t)nsets * T);
    int idx[MAX_T]; for (int i = 0; i < T; i++) idx[i] = i;
    for (int s = 0; s < nsets; s++) {
        memcpy(sets + (size_t)s * T, idx, sizeof(int) * T);
        int i = T - 1; while (i >= 0 && idx[i] == K - T + i) i--;
        if (i < 0) break;
        idx[i]++; for (int j = i + 1; j < T; j++) idx[j] = idx[j - 1] + 1;
    }
    maxper = 0;
    nsets_of_col = calloc(K, sizeof(int));
    for (int s = 0; s < nsets; s++) for (int i = 0; i < T; i++) nsets_of_col[sets[(size_t)s * T + i]]++;
    for (int c = 0; c < K; c++) if (nsets_of_col[c] > maxper) maxper = nsets_of_col[c];
    sets_of_col = malloc(sizeof(int) * (size_t)K * maxper);
    memset(nsets_of_col, 0, sizeof(int) * K);
    for (int s = 0; s < nsets; s++) for (int i = 0; i < T; i++) {
        int c = sets[(size_t)s * T + i]; sets_of_col[c * maxper + nsets_of_col[c]++] = s;
    }
    size_t ents = (size_t)nsets * vt;
    cnt = malloc(sizeof(uint32_t) * ents);
    unc = malloc(sizeof(uint32_t) * ents);
    where = malloc(sizeof(uint32_t) * ents);
    A = malloc((size_t)N * K);
    if (!sets_of_col || !cnt || !unc || !where || !A) { fprintf(stderr, "search: out of memory\n"); return 2; }
    for (size_t i = 0; i < (size_t)N * K; i++) A[i] = (unsigned char)below(V);
    rebuild();

    int best = -1;
    long long used = 0, used_at_start = 0;
    const uint64_t P0 = 1ull << 28;   /* heat at the start: a move one worse is kept with probability 1/16 */
    while (used < moves) {
        if (nunc == 0) {
            if (write_array(out) != 0) { fprintf(stderr, "search: cannot write %s\n", out); return 2; }
            best = N;
            printf("attempt N=%d moves=%lld result=covered uncovered=0\n", N, used - used_at_start);
            if (N == 1) break;
            /* remove a random row: move the last row into its place */
            int r = (int)below(N);
            memcpy(A + (size_t)r * K, A + (size_t)(N - 1) * K, K);
            N--; rebuild(); used_at_start = used;
            continue;
        }
        uint32_t id = unc[below(nunc)];
        int s = (int)(id / vt); uint32_t code = id % vt;
        const int *cols = sets + (size_t)s * T;
        int vals[MAX_T];
        for (int i = T - 1; i >= 0; i--) { vals[i] = (int)(code % V); code /= V; }
        /* candidate moves (Nurmela 2004): a row that differs from the tuple in exactly one of its
           columns becomes a cover of it by changing that one cell; try up to SAMPLE such rows (taken
           from a random starting row on); one more candidate writes the whole tuple into a random
           row. Keep the candidate that leaves the fewest uncovered. */
        uint32_t before = nunc;
        int bestr = -1, bestc = -1, bestv = 0; uint32_t bestu = UINT32_MAX; int ties = 0, found = 0;
        int r0 = (int)below(N);
        for (int q = 0; q < N && found < SAMPLE; q++) {
            int r = (r0 + q) % N, diff = 0, dc = -1;
            for (int i = 0; i < T; i++) if (A[(size_t)r * K + cols[i]] != vals[i]) { diff++; dc = i; }
            if (diff != 1) continue;
            found++;
            int c = cols[dc], old = A[(size_t)r * K + c];
            set_cell(r, c, vals[dc]);
            uint32_t u = nunc;
            set_cell(r, c, old);
            if (u < bestu) { bestu = u; bestr = r; bestc = c; bestv = vals[dc]; ties = 1; }
            else if (u == bestu && below(++ties) == 0) { bestr = r; bestc = c; bestv = vals[dc]; }
        }
        used++;
        /* one more candidate: the whole tuple written into a random row (several cells) */
        int wr = (int)below(N); unsigned char save[MAX_T];
        for (int i = 0; i < T; i++) { save[i] = A[(size_t)wr * K + cols[i]]; set_cell(wr, cols[i], vals[i]); }
        uint32_t wu = nunc;
        for (int i = T - 1; i >= 0; i--) set_cell(wr, cols[i], save[i]);
        if (wu < bestu || (wu == bestu && below(++ties) == 0)) { bestu = wu; bestr = wr; bestc = -1; }
        int d = (int)bestu - (int)before;
        int keep = d <= 0;
        if (!keep) {
            uint64_t p1 = (P0 * (uint64_t)(moves - used)) / (uint64_t)moves;
            keep = (rnd() >> 32) < keep_prob(p1, d);
        }
        if (keep) {
            if (bestc >= 0) set_cell(bestr, bestc, bestv);
            else for (int i = 0; i < T; i++) set_cell(bestr, cols[i], vals[i]);
        }
    }
    if (nunc != 0) printf("attempt N=%d moves=%lld result=budget_spent uncovered=%u\n", N, used - used_at_start, nunc);
    if (best > 0) printf("best N=%d\n", best); else printf("best none\n");
    return 0;
}
