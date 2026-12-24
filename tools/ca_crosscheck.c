/* ca_crosscheck: a second exact check of a covering array, written apart from ca_verify.c.
 *
 * Usage: ca_crosscheck FILE t v [threads] [GB]
 *
 * FILE is in the table's canonical form (tools/check_submission.py, canon_serialize): one row per line,
 * 0-based symbols separated by single spaces, NA for a don't-care. Anything else is an error (exit 2).
 * A row with a don't-care in a column set covers nothing in that column set, as in ca_verify.
 *
 * Method. For every column c and symbol s it builds the set of rows holding s in c, as a bitset.
 * A tuple (s1..st) on columns (c1..ct) is covered when the sets of (c1,s1)..(ct,st) share a row.
 * Column sets are taken in lexicographic order, and the intersections for the first t-1 columns
 * are kept and updated only from the level that changed. ca_verify works differently (it codes
 * each row's projection and marks the codes seen), so a fault in one is not repeated in the other.
 *
 * Output on stdout: a first line
 *   CROSSCHECK VERIFIED: CA(N=..; t=.., k=.., v=..) - all X column sets cover all Y tuples
 * or
 *   CROSSCHECK GAPS: G of X column sets have gaps (M missing tuples total)
 * followed by at most 20 lines "  missing: columns (c1,..,ct) tuple (s1,..,st)", 0-based, the smallest
 * column sets first. Exit 0 verified, 1 gaps, 2 error.
 *
 * GB is the memory the kept intersections may use, over all threads (default 4). VERIFIED is printed only
 * when the number of column sets checked is C(k,t); a thread that cannot start is an error (exit 2).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

#define MAXT 16
#define MAX_REPORT 20

static int N, K, T, V, W;
static uint64_t *SET;             /* SET[(c*V + s)*W + w] */
static long long VT;              /* V^T */

static void die(const char *msg) { printf("CROSSCHECK ERROR: %s\n", msg); exit(2); }

static void *xmalloc(size_t n) { void *p = calloc(n ? n : 1, 1); if (!p) die("out of memory"); return p; }

/* ---- reading the canonical file ---- */
static void read_file(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) die("cannot open the file");
    size_t cap = 1 << 20, n = 0;
    int *x = xmalloc(cap * sizeof(int));
    int cols = 0, line = 1, c, tok = -2;   /* -2 none, -1 NA, >=0 number */
    char na = 0;
    K = 0; N = 0;
    for (;;) {
        c = fgetc(f);
        if (c >= '0' && c <= '9') {
            if (tok == -1 || na) die("bad token (a digit after NA)");
            long long nv = (tok < 0 ? 0 : (long long)tok) * 10 + (c - '0');
            if (nv > 1000000) die("symbol too large");
            tok = (int)nv;
        } else if (c == 'N' && tok == -2 && !na) {
            na = 1;
        } else if (c == 'A' && na == 1) {
            na = 2; tok = -1;
        } else if (c == ' ' || c == '\n' || c == EOF) {
            if (na == 1) die("bad token (N without A)");
            if (tok != -2) {
                if (n == cap) { cap *= 2; x = realloc(x, cap * sizeof(int)); if (!x) die("out of memory"); }
                x[n++] = tok; cols++;
            } else if (c == ' ') die("empty entry (two spaces or a leading space)");
            tok = -2; na = 0;
            if (c == '\n' || c == EOF) {
                if (cols) {
                    if (!K) K = cols;
                    else if (cols != K) die("ragged row");
                    N++;
                } else if (c == '\n') die("blank line");
                cols = 0; line++;
                if (c == EOF) break;
            }
        } else {
            die("unexpected character (the file must be in canonical form)");
        }
    }
    fclose(f);
    if (!N) die("no rows");
    if (K < T) die("fewer columns than t");
    W = (N + 63) / 64;
    SET = xmalloc((size_t)K * V * W * sizeof(uint64_t));
    for (int r = 0; r < N; r++)
        for (int j = 0; j < K; j++) {
            int s = x[(size_t)r * K + j];
            if (s == -1) continue;
            if (s >= V) die("symbol out of range for v");
            SET[((size_t)j * V + s) * W + r / 64] |= 1ULL << (r % 64);
        }
    free(x);
}

/* ---- the check ---- */
typedef struct { int cols[MAXT]; int tup[MAXT]; } Miss;

typedef struct {
    long long sets, gaps, missing;
    Miss ex[MAX_REPORT]; int nex;
} Res;

/* C(n, j), or -1 when it does not fit */
static long long choose(int n, int j) {
    unsigned __int128 b = 1;
    if (j < 0 || j > n) return 0;
    for (int i = 1; i <= j; i++) {
        b = b * (unsigned)(n - j + i) / (unsigned)i;
        if (b > (unsigned __int128)0x7fffffffffffffffLL) return -1;
    }
    return (long long)b;
}

static int next_first = 0;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static int take_first(void) {
    pthread_mutex_lock(&lock);
    int c = next_first < K - T + 1 ? next_first++ : -1;
    pthread_mutex_unlock(&lock);
    return c;
}

/* keep the MAX_REPORT smallest examples, ordered by column set then tuple */
static int miss_cmp(const Miss *a, const Miss *b) {
    for (int i = 0; i < T; i++) if (a->cols[i] != b->cols[i]) return a->cols[i] < b->cols[i] ? -1 : 1;
    for (int i = 0; i < T; i++) if (a->tup[i] != b->tup[i]) return a->tup[i] < b->tup[i] ? -1 : 1;
    return 0;
}
static void add_example(Res *r, const int *cols, const int *tup) {
    Miss m; memcpy(m.cols, cols, sizeof m.cols); memcpy(m.tup, tup, sizeof m.tup);
    if (r->nex == MAX_REPORT && miss_cmp(&m, &r->ex[MAX_REPORT - 1]) >= 0) return;
    int i = r->nex < MAX_REPORT ? r->nex++ : MAX_REPORT - 1;
    while (i > 0 && miss_cmp(&m, &r->ex[i - 1]) < 0) { r->ex[i] = r->ex[i - 1]; i--; }
    r->ex[i] = m;
}

/* level l (1..T-1) holds V^l intersections for columns cols[0..l-1]; level 0 is all rows */
static void fill_level(uint64_t **lev, long long *size, const int *cols, int l) {
    const uint64_t *prev = lev[l - 1];
    uint64_t *cur = lev[l];
    const uint64_t *base = SET + (size_t)cols[l - 1] * V * W;
    for (long long p = 0; p < size[l - 1]; p++)
        for (int s = 0; s < V; s++) {
            const uint64_t *a = prev + (size_t)p * W, *b = base + (size_t)s * W;
            uint64_t *o = cur + ((size_t)p * V + s) * W;
            for (int w = 0; w < W; w++) o[w] = a[w] & b[w];
        }
}

static void *worker(void *arg) {
    Res *r = arg;
    uint64_t *lev[MAXT];
    long long size[MAXT];
    size[0] = 1;
    lev[0] = xmalloc((size_t)W * sizeof(uint64_t));
    for (int w = 0; w < W; w++) lev[0][w] = ~0ULL;
    if (N % 64) lev[0][W - 1] = (1ULL << (N % 64)) - 1;
    for (int l = 1; l < T; l++) { size[l] = size[l - 1] * V; lev[l] = xmalloc((size_t)size[l] * W * sizeof(uint64_t)); }
    int cols[MAXT], tup[MAXT];
    int c0;
    while ((c0 = take_first()) >= 0) {
        /* all column sets whose first column is c0, in lexicographic order */
        cols[0] = c0;
        for (int i = 1; i < T; i++) cols[i] = c0 + i;
        if (T > 1) fill_level(lev, size, cols, 1);
        for (int l = 2; l < T; l++) fill_level(lev, size, cols, l);
        for (;;) {
            /* last column: every prefix intersection against every symbol */
            const uint64_t *base = SET + (size_t)cols[T - 1] * V * W;
            long long miss_here = 0;
            for (long long p = 0; p < size[T - 1]; p++)
                for (int s = 0; s < V; s++) {
                    const uint64_t *a = lev[T - 1] + (size_t)p * W, *b = base + (size_t)s * W;
                    uint64_t o = 0;
                    for (int w = 0; w < W; w++) o |= a[w] & b[w];
                    if (!o) {
                        miss_here++;
                        long long q = p;
                        for (int i = T - 2; i >= 0; i--) { tup[i] = (int)(q % V); q /= V; }
                        tup[T - 1] = s;
                        add_example(r, cols, tup);
                    }
                }
            r->sets++;
            if (miss_here) { r->gaps++; r->missing += miss_here; }
            /* advance: the rightmost column that can move, keeping cols[0] = c0 */
            int i = T - 1;
            while (i >= 1 && cols[i] == K - T + i) i--;
            if (i < 1) break;
            cols[i]++;
            for (int j = i + 1; j < T; j++) cols[j] = cols[j - 1] + 1;
            /* levels hold columns cols[0..l-1]; level l changes when column l-1 changed */
            for (int l = i + 1; l < T; l++) fill_level(lev, size, cols, l);
        }
    }
    for (int l = 0; l < T; l++) free(lev[l]);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4 || argc > 6) {
        fprintf(stderr, "usage: %s FILE t v [threads] [GB]\n", argv[0]);
        return 2;
    }
    T = atoi(argv[2]); V = atoi(argv[3]);
    int nt = argc >= 5 ? atoi(argv[4]) : 1;
    double gb = argc == 6 ? atof(argv[5]) : 4;
    if (T < 1 || T > MAXT) die("t must be 1..16");
    if (V < 2 || V > 100000) die("v must be at least 2");
    if (nt < 1 || nt > 256) die("threads must be 1..256");
    if (!(gb > 0 && gb <= 1024)) die("GB must be above 0 and at most 1024");
    VT = 1;
    for (int i = 0; i < T; i++) { if (VT > (1LL << 40) / V) die("v^t too large"); VT *= V; }
    read_file(argv[1]);
    /* the intersections kept per thread: (v + v^2 + .. + v^(t-1)) * W words */
    double need = 0, p = 1;
    for (int l = 1; l < T; l++) { p *= V; need += p; }
    need *= (double)W * 8 * nt;
    if (need > gb * 1e9) {
        char msg[160];
        snprintf(msg, sizeof msg, "the kept intersections would need %.1f GB on %d thread%s, more than the %g GB allowed",
                 need / 1e9, nt, nt == 1 ? "" : "s", gb);
        die(msg);
    }
    Res *res = xmalloc(sizeof(Res) * nt);
    pthread_t *th = xmalloc(sizeof(pthread_t) * nt);
    /* a thread that did not start would leave its column sets unchecked, with no gap to show for it */
    for (int i = 0; i < nt; i++) if (pthread_create(&th[i], NULL, worker, &res[i])) die("a thread could not start");
    Res all; memset(&all, 0, sizeof all);
    for (int i = 0; i < nt; i++) {
        if (pthread_join(th[i], NULL)) die("a thread could not be joined");
        all.sets += res[i].sets; all.gaps += res[i].gaps; all.missing += res[i].missing;
        for (int j = 0; j < res[i].nex; j++) add_example(&all, res[i].ex[j].cols, res[i].ex[j].tup);
    }
    long long want = choose(K, T);
    if (all.sets != want) {
        char msg[160];
        snprintf(msg, sizeof msg, "checked %lld column sets, not the %lld of C(%d,%d)", all.sets, want, K, T);
        die(msg);
    }
    if (!all.gaps) {
        printf("CROSSCHECK VERIFIED: CA(N=%d; t=%d, k=%d, v=%d) - all %lld column sets cover all %lld tuples\n",
               N, T, K, V, all.sets, VT);
        return 0;
    }
    printf("CROSSCHECK GAPS: %lld of %lld column sets have gaps (%lld missing tuples total)\n",
           all.gaps, all.sets, all.missing);
    for (int j = 0; j < all.nex; j++) {
        printf("  missing: columns (");
        for (int q = 0; q < T; q++) printf("%d%s", all.ex[j].cols[q], q < T - 1 ? "," : "");
        printf(") tuple (");
        for (int q = 0; q < T; q++) printf("%d%s", all.ex[j].tup[q], q < T - 1 ? "," : "");
        printf(")\n");
    }
    return 1;
}
