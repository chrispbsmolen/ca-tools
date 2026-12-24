/* ca_crosscheck: a second exact check of a covering array, written apart from ca_verify.c.
 *
 * Usage: ca_crosscheck FILE t v [threads] [GB] [SHARD/NSHARDS[/p]] [sets|lists]
 *
 * FILE is in the table's canonical form (tools/check_submission.py, canon_serialize): one row per line,
 * 0-based symbols separated by single spaces, NA for a don't-care. Anything else is an error (exit 2).
 * A row with a don't-care in a column set covers nothing in that column set, as in ca_verify.
 *
 * Method. A tuple (s1..st) on columns (c1..ct) is covered when the set of rows holding s1 in c1, .., and
 * the set of rows holding st in ct share a row. Column sets are taken in lexicographic order, and the
 * intersections for the first t-1 columns are kept and updated only from the level that changed. They are
 * kept in one of two forms, which give the same answer:
 *   sets   every intersection is a bitset over all N rows. Fast when v^t is small (N/64 words per tuple);
 *          (v + .. + v^(t-1)) * N/8 bytes per thread.
 *   lists  every intersection is the list of its rows: level l holds the rows grouped by their symbols in the
 *          first l columns, and the next column splits each group. A tuple is missing when no row of its group
 *          holds its last symbol. N steps per column set whatever v^t; 4 N (t-1) + 8 v^(t-1) bytes per
 *          thread or so, so arrays of millions of rows fit (since 2026-12-24).
 * Without the last argument the form is chosen by the work it needs, and lists when sets do not fit in GB.
 * ca_verify and ca_count work differently (they code each row's projection and mark the codes seen), and
 * share no code with this file, so a fault in one is not repeated in the other.
 *
 * Shards, the same division of the C(k,t) column sets as ca_verify's: SHARD/NSHARDS checks those whose
 * smallest column is SHARD mod NSHARDS (t >= 2); SHARD/NSHARDS/p (t >= 3) those whose first two columns are pair
 * number SHARD mod NSHARDS in lexicographic order. The first output line then has " (shard i/n)" or
 * " (shard i/n pairs)" after VERIFIED or GAPS. tools/ca_shard_merge.py combines them.
 *
 * Output on stdout: a first line
 *   CROSSCHECK VERIFIED: CA(N=..; t=.., k=.., v=..) - all X column sets cover all Y tuples
 * or
 *   CROSSCHECK GAPS: G of X column sets have gaps (M missing tuples total)
 * followed by at most 20 lines "  missing: columns (c1,..,ct) tuple (s1,..,st)", 0-based, the smallest
 * column sets first. Exit 0 verified, 1 gaps, 2 error.
 *
 * GB is the memory the kept intersections may use, over all threads (default 4). VERIFIED is printed only
 * when the number of column sets checked is C(k,t), or the shard's part of it; a thread that cannot start is
 * an error (exit 2).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

#define MAXT 16
#define MAX_REPORT 20

static int N, K, T, V, W;
static uint64_t *SET;             /* sets: SET[(c*V + s)*W + w] */
static uint8_t *SYM;              /* lists: SYM[c*N + r], NOSYM for a don't-care */
#define NOSYM 255
#define LISTS_MAXV 254
static int lists = -1;            /* the form of the intersections: 0 sets, 1 lists, -1 not chosen */
static int shard_i = 0, shard_n = 1, by_pairs = 0;
static double GB = 4;
static int NTH = 1;
static long long VT;              /* V^T */

static void die(const char *msg) { printf("CROSSCHECK ERROR: %s\n", msg); exit(2); }

static void *xmalloc(size_t n) { void *p = calloc(n ? n : 1, 1); if (!p) die("out of memory"); return p; }

/* ---- the form of the intersections ---- */
/* bytes per thread */
static double need_sets(void) {
    double n = 0, p = 1;
    for (int l = 1; l < T; l++) { p *= V; n += p; }
    return n * W * 8;
}
static double need_lists(void) {
    double n = 0, p = 1;
    for (int l = 1; l < T; l++) { p *= V; n += 4.0 * N + 8.0 * (p + 1); }
    return n;
}

/* the measured work of one column set, in ns: tools/check_submission.py (second_work) has the same numbers */
static void choose_form(void) {
    double s = (double)VT * (0.3 * W + 1.5);
    double l = (N <= 200000 ? 5.0 : N <= 700000 ? 12.0 : 25.0) * N + 10.0 * (double)(VT / V);
    int can = V <= LISTS_MAXV;
    if (lists < 0) lists = can && (l < s || need_sets() * NTH > GB * 1e9);
    if (lists && !can) die("lists need v at most 254");
    double need = (lists ? need_lists() : need_sets()) * NTH;
    if (need > GB * 1e9) {
        char msg[160];
        snprintf(msg, sizeof msg, "the kept intersections would need %.1f GB on %d thread%s, more than the %g GB allowed",
                 need / 1e9, NTH, NTH == 1 ? "" : "s", GB);
        die(msg);
    }
}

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
    choose_form();
    if (lists) {
        SYM = xmalloc((size_t)K * N);
        for (int r = 0; r < N; r++)
            for (int j = 0; j < K; j++) {
                int s = x[(size_t)r * K + j];
                if (s >= V) die("symbol out of range for v");
                SYM[(size_t)j * N + r] = s == -1 ? NOSYM : (uint8_t)s;
            }
        free(x);
        return;
    }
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

/* The work is handed out by the first two columns (a, b), or by the first alone when t < 3. next_a, next_b
 * and next_no (the number of the pair) are the next one to look at; the shard decides whether it is ours. */
static int next_a = 0, next_b = 1;
static long long next_no = 0;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

/* the next piece of work of this shard, 0 when there is none left */
static int take(int *a, int *b) {
    int got = 0;
    pthread_mutex_lock(&lock);
    while (!got && next_a <= K - T) {
        *a = next_a; *b = next_b;
        got = by_pairs ? next_no % shard_n == shard_i : next_a % shard_n == shard_i;
        next_no++;
        if (T < 3 || next_b == K - T + 1 || (!by_pairs && !got)) { next_a++; next_b = next_a + 1; }
        else next_b++;
    }
    pthread_mutex_unlock(&lock);
    return got;
}

/* the number of column sets of this shard, or -1 when it does not fit */
static long long shard_sets(void) {
    __int128 sum = 0;
    long long no = 0;
    for (int a = 0; a <= K - T; a++) {
        if (!by_pairs) {
            if (a % shard_n != shard_i) continue;
            long long c = choose(K - 1 - a, T - 1);
            if (c < 0) return -1;
            sum += c;
        } else {
            for (int b = a + 1; b <= K - T + 1; b++, no++) {
                if (no % shard_n != shard_i) continue;
                long long c = choose(K - 1 - b, T - 2);
                if (c < 0) return -1;
                sum += c;
            }
        }
    }
    return sum > 0x7fffffffffffffffLL ? -1 : (long long)sum;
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

/* the sets form: are all tuples on cols covered? the last column against every kept intersection */
static long long last_sets(Res *r, uint64_t **lev, const long long *size, const int *cols) {
    const uint64_t *base = SET + (size_t)cols[T - 1] * V * W;
    int tup[MAXT];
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
    return miss_here;
}

/* the lists form. Level l: row[l][from[l][p] .. from[l][p+1]) are the rows of intersection p, for the
 * V^l symbol choices p on cols[0..l-1]. Level 0 is all rows. */
typedef struct { int32_t *row[MAXT]; int64_t *from[MAXT]; } Lists;

static void split_level(Lists *L, const long long *size, const int *cols, int l) {
    const int32_t *in = L->row[l - 1];
    const int64_t *fin = L->from[l - 1];
    int32_t *out = L->row[l];
    int64_t *fout = L->from[l], at = 0;
    const uint8_t *sym = SYM + (size_t)cols[l - 1] * N;
    int64_t cnt[256];
    for (long long p = 0; p < size[l - 1]; p++) {
        memset(cnt, 0, sizeof(int64_t) * V);
        cnt[NOSYM] = 0;
        for (int64_t i = fin[p]; i < fin[p + 1]; i++) cnt[sym[in[i]]]++;
        for (int s = 0; s < V; s++) { int64_t c = cnt[s]; fout[p * V + s] = at; cnt[s] = at; at += c; }
        for (int64_t i = fin[p]; i < fin[p + 1]; i++) {
            int s = sym[in[i]];
            if (s != NOSYM) out[cnt[s]++] = in[i];
        }
    }
    fout[size[l]] = at;
}

static long long last_lists(Res *r, const Lists *L, const long long *size, const int *cols) {
    const int32_t *in = L->row[T - 1];
    const int64_t *fin = L->from[T - 1];
    const uint8_t *sym = SYM + (size_t)cols[T - 1] * N;
    int tup[MAXT];
    long long miss_here = 0;
    for (long long p = 0; p < size[T - 1]; p++) {
        uint64_t held[4] = {0, 0, 0, 0};            /* the symbols the rows of this group hold */
        for (int64_t i = fin[p]; i < fin[p + 1]; i++) { int s = sym[in[i]]; held[s >> 6] |= 1ULL << (s & 63); }
        held[NOSYM >> 6] &= ~(1ULL << (NOSYM & 63));
        int n = __builtin_popcountll(held[0]) + __builtin_popcountll(held[1])
              + __builtin_popcountll(held[2]) + __builtin_popcountll(held[3]);
        if (n == V) continue;
        for (int s = 0; s < V; s++) {
            if ((held[s >> 6] >> (s & 63)) & 1) continue;
            miss_here++;
            long long q = p;
            for (int i = T - 2; i >= 0; i--) { tup[i] = (int)(q % V); q /= V; }
            tup[T - 1] = s;
            add_example(r, cols, tup);
        }
    }
    return miss_here;
}

static void *worker(void *arg) {
    Res *r = arg;
    uint64_t *lev[MAXT] = {0};
    Lists L; memset(&L, 0, sizeof L);
    long long size[MAXT];
    size[0] = 1;
    for (int l = 1; l < T; l++) size[l] = size[l - 1] * V;
    if (lists) {
        for (int l = 0; l < T; l++) {
            L.row[l] = xmalloc((size_t)N * sizeof(int32_t));
            L.from[l] = xmalloc((size_t)(size[l] + 1) * sizeof(int64_t));
        }
        for (int i = 0; i < N; i++) L.row[0][i] = i;
        L.from[0][1] = N;
    } else {
        lev[0] = xmalloc((size_t)W * sizeof(uint64_t));
        for (int w = 0; w < W; w++) lev[0][w] = ~0ULL;
        if (N % 64) lev[0][W - 1] = (1ULL << (N % 64)) - 1;
        for (int l = 1; l < T; l++) lev[l] = xmalloc((size_t)size[l] * W * sizeof(uint64_t));
    }
    int cols[MAXT], a, b;
    int fixed = T >= 3 ? 2 : 1;       /* the columns that stay where they are within one piece of work */
    while (take(&a, &b)) {
        /* all column sets that begin with a (and b), in lexicographic order */
        cols[0] = a;
        for (int i = 1; i < T; i++) cols[i] = fixed == 2 ? b + i - 1 : a + i;
        int from = 1;                 /* the lowest level that is out of date */
        for (;;) {
            /* levels hold columns cols[0..l-1]; level l changes when column l-1 changed */
            for (int l = from; l < T; l++) {
                if (lists) split_level(&L, size, cols, l);
                else fill_level(lev, size, cols, l);
            }
            long long miss_here = lists ? last_lists(r, &L, size, cols) : last_sets(r, lev, size, cols);
            r->sets++;
            if (miss_here) { r->gaps++; r->missing += miss_here; }
            /* advance: the rightmost column that can move, keeping the fixed ones */
            int i = T - 1;
            while (i >= fixed && cols[i] == K - T + i) i--;
            if (i < fixed) break;
            cols[i]++;
            for (int j = i + 1; j < T; j++) cols[j] = cols[j - 1] + 1;
            from = i + 1;
        }
    }
    for (int l = 0; l < T; l++) { free(lev[l]); free(L.row[l]); free(L.from[l]); }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s FILE t v [threads] [GB] [SHARD/NSHARDS[/p]] [sets|lists]\n", argv[0]);
        return 2;
    }
    T = atoi(argv[2]); V = atoi(argv[3]);
    int nt = 1, plain = 0, sharded = 0;
    for (int i = 4; i < argc; i++) {
        char c, d;
        int got;
        if (!strcmp(argv[i], "sets") || !strcmp(argv[i], "lists")) {
            if (lists >= 0) die("the form is given twice");
            lists = argv[i][0] == 'l';
        } else if (strchr(argv[i], '/')) {
            got = sscanf(argv[i], "%d/%d/%c%c", &shard_i, &shard_n, &c, &d);
            size_t len = strlen(argv[i]);
            if (sharded || !((got == 2 && argv[i][len - 1] >= '0' && argv[i][len - 1] <= '9') || (got == 3 && c == 'p')))
                die("a shard is SHARD/NSHARDS or SHARD/NSHARDS/p, once");
            by_pairs = got == 3;
            sharded = 1;
        } else if (plain == 0) { nt = atoi(argv[i]); plain++; }
        else if (plain == 1) { GB = atof(argv[i]); plain++; }
        else die("too many arguments");
    }
    if (T < 1 || T > MAXT) die("t must be 1..16");
    if (V < 2 || V > 100000) die("v must be at least 2");
    if (nt < 1 || nt > 256) die("threads must be 1..256");
    if (!(GB > 0 && GB <= 1024)) die("GB must be above 0 and at most 1024");
    if (shard_n < 1 || shard_i < 0 || shard_i >= shard_n) die("a shard needs 0 <= SHARD < NSHARDS");
    if (sharded && T < 2) die("shards need t >= 2");
    if (by_pairs && T < 3) die("shards by column pairs need t >= 3");
    NTH = nt;
    VT = 1;
    for (int i = 0; i < T; i++) { if (VT > (1LL << 40) / V) die("v^t too large"); VT *= V; }
    read_file(argv[1]);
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
    long long want = shard_sets();
    if (all.sets != want) {
        char msg[160];
        snprintf(msg, sizeof msg, "checked %lld column sets, not the %lld of this run", all.sets, want);
        die(msg);
    }
    char tag[64] = "";
    if (by_pairs) snprintf(tag, sizeof tag, " (shard %d/%d pairs)", shard_i, shard_n);
    else if (shard_n > 1) snprintf(tag, sizeof tag, " (shard %d/%d)", shard_i, shard_n);
    if (!all.gaps) {
        printf("CROSSCHECK VERIFIED%s: CA(N=%d; t=%d, k=%d, v=%d) - all %lld column sets cover all %lld tuples\n",
               tag, N, T, K, V, all.sets, VT);
        return 0;
    }
    printf("CROSSCHECK GAPS%s: %lld of %lld column sets have gaps (%lld missing tuples total)\n",
           tag, all.gaps, all.sets, all.missing);
    for (int j = 0; j < all.nex; j++) {
        printf("  missing: columns (");
        for (int q = 0; q < T; q++) printf("%d%s", all.ex[j].cols[q], q < T - 1 ? "," : "");
        printf(") tuple (");
        for (int q = 0; q < T; q++) printf("%d%s", all.ex[j].tup[q], q < T - 1 ? "," : "");
        printf(")\n");
    }
    return 1;
}
