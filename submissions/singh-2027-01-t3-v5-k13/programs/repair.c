#define _POSIX_C_SOURCE 200809L

#include <arm_neon.h>
#include <errno.h>
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#ifndef LAYOUT
#define LAYOUT 1
#endif

#ifndef AIMED_NEON
#define AIMED_NEON 1
#endif

#define MAX_K 32
#define MAX_V 8
#define MAX_N 512
#define MAX_PAIRS ((MAX_K - 1) * (MAX_K - 2) / 2)   /* 465 */
#define MAX_TRIPLES (MAX_K * (MAX_K - 1) * (MAX_K - 2) / 6) /* 4960 */
#define MAX_V3 (MAX_V * MAX_V * MAX_V)               /* 512 */
#define MAX_TOTAL (MAX_TRIPLES * MAX_V3)             /* 2539520 */
#define MAX_TEMPS 64
#define CHECK_INTERVAL 65536u
#define VERIFY_INTERVAL 1000000u
#define AIMED_MAX_TRIES 64

/* ---------- PRNG: splitmix64 + xoshiro256** ---------- */

static inline uint64_t rotl64(const uint64_t x, int k) {
    return (x << k) | (x >> (64 - k));
}

static uint64_t splitmix64(uint64_t *state) {
    uint64_t z = (*state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

typedef struct {
    uint64_t s[4];
} Rng;

static void rng_seed(Rng *rng, uint64_t seed) {
    uint64_t sm = seed;
    for (int i = 0; i < 4; i++) {
        rng->s[i] = splitmix64(&sm);
    }
    if ((rng->s[0] | rng->s[1] | rng->s[2] | rng->s[3]) == 0) {
        rng->s[0] = 1;
    }
}

static inline uint64_t rng_next(Rng *rng) {
    const uint64_t result = rotl64(rng->s[1] * 5, 7) * 9;
    const uint64_t t = rng->s[1] << 17;
    rng->s[2] ^= rng->s[0];
    rng->s[3] ^= rng->s[1];
    rng->s[1] ^= rng->s[2];
    rng->s[0] ^= rng->s[3];
    rng->s[2] ^= t;
    rng->s[3] = rotl64(rng->s[3], 45);
    return result;
}

static inline uint32_t rng_bound(Rng *rng, uint32_t range) {
    uint32_t x = (uint32_t)(rng_next(rng) >> 32);
    uint64_t m = (uint64_t)x * (uint64_t)range;
    uint32_t l = (uint32_t)m;
    if (l < range) {
        uint32_t t = (uint32_t)(-range) % range;
        while (l < t) {
            x = (uint32_t)(rng_next(rng) >> 32);
            m = (uint64_t)x * (uint64_t)range;
            l = (uint32_t)m;
        }
    }
    return (uint32_t)(m >> 32);
}

/* ---------- Problem geometry & state ---------- */

typedef struct {
    uint8_t i, j, l, pad;
} TripleCols;

typedef struct {
    uint8_t si, sj, sl, pad;
} SymTriple;

typedef struct {
    uint16_t t;
    uint16_t p_for_a;
    uint16_t p_for_b;
    uint16_t s_c_stride;
    uint16_t s_a_stride;
    uint16_t s_b_stride;
    uint8_t a;
    uint8_t b;
    uint8_t pos_c; /* 0: c<a<b, 1: a<c<b, 2: a<b<c */
    uint8_t pad;
} PairInfo;

static int g_n_orig = 0;
static int g_n = 0;
static int g_k = 0;
static int g_v = 0;
static int g_v2 = 0;
static int g_v3 = 0;
static int g_num_triples = 0;
static int g_num_pairs = 0;
static uint32_t g_total_entries = 0;

static uint8_t orig_table[MAX_N][MAX_K];
static uint8_t init_table[MAX_N][MAX_K];
static uint8_t best_table[MAX_N][MAX_K];
static uint8_t cur_table[MAX_N][MAX_K];

/* Column-major copy of cur_table with 16-byte wrap/pad for NEON aimed moves */
static uint8_t col_sym[MAX_K][MAX_N + 16] __attribute__((aligned(16)));

static uint8_t rem_cols[MAX_K][MAX_K];
static uint16_t triple_id[MAX_K][MAX_K][MAX_K];
static uint16_t pair_id_in_col[MAX_K][MAX_K][MAX_K];
static TripleCols triple_cols[MAX_TRIPLES];
static SymTriple sym_decode[MAX_V3];
static PairInfo pair_info[MAX_K][MAX_PAIRS];

/* Exact counts and O(1) hole list (allocated once at init) */
static uint16_t *g_cnt = NULL;
static uint32_t *g_holes = NULL;   /* packed: (t << 16) | s */
static int32_t  *g_hole_pos = NULL; /* -1 if not a hole, else index in g_holes */
static uint32_t  g_num_holes = 0;

#if LAYOUT == 1
/*
 * Redundant column-last bitmask layout:
 * mask_col[c][p * g_v2 + x * g_v + y]:
 *   bits 0..v-1  : 1 iff count == 1 (removing sym creates a hole)
 *   bits 8..8+v-1: 1 iff count == 0 (adding sym fills a hole)
 */
static uint16_t *g_mask_base = NULL;
static uint16_t *g_mask_col[MAX_K];
#elif LAYOUT == 2
/*
 * Redundant column-last saturated byte count layout:
 * sat_col[c][(p * g_v2 + x * g_v + y) * g_v + sym_c] in {0, 1, 2}
 */
static uint8_t *g_sat_base = NULL;
static uint8_t *g_sat_col[MAX_K];
#elif LAYOUT == 3
/*
 * Grouped canonical uint16_t layout (no redundant views):
 * For each column c, precompute canonical triple base offsets for the 3 groups
 * (c<a<b, a<c<b, a<b<c) so scoring uses direct pointer arithmetic with
 * zero PairInfo loads and zero inner-loop multiplications.
 */
static uint32_t g_g0_start[MAX_K][MAX_K]; /* start offset of t(c,a,a+1) * v3 */
static uint32_t g_g1_start[MAX_K][MAX_K]; /* start offset of t(a,c,c+1) * v3 */
static uint32_t g_g2_off[MAX_K][MAX_PAIRS]; /* exact t(a,b,c) * v3 for a<b<c */
#elif LAYOUT == 4
/*
 * Flat canonical uint16_t layout with precomputed 8-byte FastPair table
 * (no redundant views, constant loop trip count np independent of c).
 */
typedef struct {
    uint32_t t_off; /* t * v3 */
    uint8_t a, b;
    uint8_t sa, sb; /* v2, v, or 1 */
} FastPair;
static FastPair g_fast_pair[MAX_K][MAX_PAIRS];
static uint8_t g_fast_sc[MAX_K][MAX_PAIRS];
#endif

static uint64_t g_accept_thresh[MAX_PAIRS + 1];

/* ---------- Timing ---------- */

static double now_cpu_seconds(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &ts) != 0) {
        perror("clock_gettime");
        exit(2);
    }
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

/* ---------- Geometry init ---------- */

static void init_geometry(void) {
    g_v2 = g_v * g_v;
    g_v3 = g_v2 * g_v;
    g_num_pairs = (g_k - 1) * (g_k - 2) / 2;

    int s_idx = 0;
    for (int s0 = 0; s0 < g_v; s0++) {
        for (int s1 = 0; s1 < g_v; s1++) {
            for (int s2 = 0; s2 < g_v; s2++) {
                sym_decode[s_idx].si = (uint8_t)s0;
                sym_decode[s_idx].sj = (uint8_t)s1;
                sym_decode[s_idx].sl = (uint8_t)s2;
                sym_decode[s_idx].pad = 0;
                s_idx++;
            }
        }
    }

    int t = 0;
    for (int i = 0; i < g_k; i++) {
        for (int j = i + 1; j < g_k; j++) {
            for (int l = j + 1; l < g_k; l++) {
                triple_id[i][j][l] = (uint16_t)t;
                triple_id[i][l][j] = (uint16_t)t;
                triple_id[j][i][l] = (uint16_t)t;
                triple_id[j][l][i] = (uint16_t)t;
                triple_id[l][i][j] = (uint16_t)t;
                triple_id[l][j][i] = (uint16_t)t;
                triple_cols[t].i = (uint8_t)i;
                triple_cols[t].j = (uint8_t)j;
                triple_cols[t].l = (uint8_t)l;
                triple_cols[t].pad = 0;
                t++;
            }
        }
    }
    g_num_triples = t;
    g_total_entries = (uint32_t)g_num_triples * (uint32_t)g_v3;

    for (int c = 0; c < g_k; c++) {
        int r = 0;
        for (int x = 0; x < g_k; x++) {
            if (x != c) rem_cols[c][r++] = (uint8_t)x;
        }
        int p = 0;
        for (int ai = 0; ai < g_k - 1; ai++) {
            int a = rem_cols[c][ai];
            for (int bi = ai + 1; bi < g_k - 1; bi++) {
                int b = rem_cols[c][bi];
                pair_id_in_col[c][a][b] = (uint16_t)p;
                pair_id_in_col[c][b][a] = (uint16_t)p;
                p++;
            }
        }
    }

    for (int c = 0; c < g_k; c++) {
        int p = 0;
        for (int ai = 0; ai < g_k - 1; ai++) {
            int a = rem_cols[c][ai];
            for (int bi = ai + 1; bi < g_k - 1; bi++) {
                int b = rem_cols[c][bi];
                PairInfo *pi = &pair_info[c][p];
                pi->t = triple_id[a][b][c];
                pi->a = (uint8_t)a;
                pi->b = (uint8_t)b;
                pi->p_for_a = pair_id_in_col[a][b][c];
                pi->p_for_b = pair_id_in_col[b][a][c];
                if (c < a) {
                    pi->pos_c = 0;
                    pi->s_c_stride = (uint16_t)g_v2;
                    pi->s_a_stride = (uint16_t)g_v;
                    pi->s_b_stride = 1;
                } else if (c < b) {
                    pi->pos_c = 1;
                    pi->s_a_stride = (uint16_t)g_v2;
                    pi->s_c_stride = (uint16_t)g_v;
                    pi->s_b_stride = 1;
                } else {
                    pi->pos_c = 2;
                    pi->s_a_stride = (uint16_t)g_v2;
                    pi->s_b_stride = (uint16_t)g_v;
                    pi->s_c_stride = 1;
                }
                p++;
            }
        }
    }

    g_cnt = (uint16_t *)calloc(g_total_entries, sizeof(uint16_t));
    g_holes = (uint32_t *)malloc(g_total_entries * sizeof(uint32_t));
    g_hole_pos = (int32_t *)malloc(g_total_entries * sizeof(int32_t));
    if (!g_cnt || !g_holes || !g_hole_pos) {
        fprintf(stderr, "out of memory allocating core state\n");
        exit(2);
    }

#if LAYOUT == 1
    size_t per_col = (size_t)g_num_pairs * (size_t)g_v2;
    g_mask_base = (uint16_t *)calloc((size_t)g_k * per_col, sizeof(uint16_t));
    if (!g_mask_base) {
        fprintf(stderr, "out of memory allocating mask state\n");
        exit(2);
    }
    for (int c = 0; c < g_k; c++) {
        g_mask_col[c] = g_mask_base + (size_t)c * per_col;
    }
#elif LAYOUT == 2
    size_t per_col = (size_t)g_num_pairs * (size_t)g_v3;
    g_sat_base = (uint8_t *)calloc((size_t)g_k * per_col, sizeof(uint8_t));
    if (!g_sat_base) {
        fprintf(stderr, "out of memory allocating sat state\n");
        exit(2);
    }
    for (int c = 0; c < g_k; c++) {
        g_sat_col[c] = g_sat_base + (size_t)c * per_col;
    }
#elif LAYOUT == 3
    for (int c = 0; c < g_k; c++) {
        for (int a = c + 1; a < g_k - 1; a++) {
            g_g0_start[c][a] = (uint32_t)triple_id[c][a][a + 1] * (uint32_t)g_v3;
        }
        for (int a = 0; a < c; a++) {
            if (c + 1 < g_k) {
                g_g1_start[c][a] = (uint32_t)triple_id[a][c][c + 1] * (uint32_t)g_v3;
            }
        }
        int p2 = 0;
        for (int a = 0; a < c; a++) {
            for (int b = a + 1; b < c; b++) {
                g_g2_off[c][p2++] = (uint32_t)triple_id[a][b][c] * (uint32_t)g_v3;
            }
        }
    }
#elif LAYOUT == 4
    for (int c = 0; c < g_k; c++) {
        for (int p = 0; p < g_num_pairs; p++) {
            const PairInfo *pi = &pair_info[c][p];
            g_fast_pair[c][p].t_off = (uint32_t)pi->t * (uint32_t)g_v3;
            g_fast_pair[c][p].a = pi->a;
            g_fast_pair[c][p].b = pi->b;
            g_fast_pair[c][p].sa = (uint8_t)pi->s_a_stride;
            g_fast_pair[c][p].sb = (uint8_t)pi->s_b_stride;
            g_fast_sc[c][p] = (uint8_t)pi->s_c_stride;
        }
    }
#endif
}

static void free_state(void) {
    free(g_cnt);
    free(g_holes);
    free(g_hole_pos);
#if LAYOUT == 1
    free(g_mask_base);
#elif LAYOUT == 2
    free(g_sat_base);
#endif
}

/* ---------- State build / sync ---------- */

static inline void col_sym_set(int r, int c, uint8_t sym) {
    col_sym[c][r] = sym;
    if (g_n >= 16 && r < 16) {
        col_sym[c][r + g_n] = sym;
    }
}

static void build_col_sym(void) {
    for (int c = 0; c < g_k; c++) {
        for (int r = 0; r < g_n; r++) {
            col_sym[c][r] = cur_table[r][c];
        }
        if (g_n >= 16) {
            for (int r = 0; r < 16; r++) {
                col_sym[c][g_n + r] = cur_table[r][c];
            }
        } else {
            for (int r = g_n; r < 16; r++) {
                col_sym[c][r] = 0xFFu;
            }
        }
    }
}

static void build_views_from_cnt(void) {
#if LAYOUT == 1
    size_t per_col = (size_t)g_num_pairs * (size_t)g_v2;
    memset(g_mask_base, 0, (size_t)g_k * per_col * sizeof(uint16_t));
    for (int t = 0; t < g_num_triples; t++) {
        int i = triple_cols[t].i;
        int j = triple_cols[t].j;
        int l = triple_cols[t].l;
        uint16_t pi = pair_id_in_col[i][j][l];
        uint16_t pj = pair_id_in_col[j][i][l];
        uint16_t pl = pair_id_in_col[l][i][j];
        uint16_t *mi = g_mask_col[i] + (size_t)pi * (size_t)g_v2;
        uint16_t *mj = g_mask_col[j] + (size_t)pj * (size_t)g_v2;
        uint16_t *ml = g_mask_col[l] + (size_t)pl * (size_t)g_v2;
        const uint16_t *ct = g_cnt + (size_t)t * (size_t)g_v3;
        for (int s = 0; s < g_v3; s++) {
            uint16_t cv = ct[s];
            if (cv <= 1) {
                uint8_t si = sym_decode[s].si;
                uint8_t sj = sym_decode[s].sj;
                uint8_t sl = sym_decode[s].sl;
                int sh = (cv == 0) ? 8 : 0;
                mi[sj * g_v + sl] |= (uint16_t)(1u << (si + sh));
                mj[si * g_v + sl] |= (uint16_t)(1u << (sj + sh));
                ml[si * g_v + sj] |= (uint16_t)(1u << (sl + sh));
            }
        }
    }
#elif LAYOUT == 2
    for (int t = 0; t < g_num_triples; t++) {
        int i = triple_cols[t].i;
        int j = triple_cols[t].j;
        int l = triple_cols[t].l;
        uint16_t pi = pair_id_in_col[i][j][l];
        uint16_t pj = pair_id_in_col[j][i][l];
        uint16_t pl = pair_id_in_col[l][i][j];
        uint8_t *si_base = g_sat_col[i] + (size_t)pi * (size_t)g_v3;
        uint8_t *sj_base = g_sat_col[j] + (size_t)pj * (size_t)g_v3;
        uint8_t *sl_base = g_sat_col[l] + (size_t)pl * (size_t)g_v3;
        const uint16_t *ct = g_cnt + (size_t)t * (size_t)g_v3;
        for (int s = 0; s < g_v3; s++) {
            uint8_t sv = (ct[s] >= 2) ? 2 : (uint8_t)ct[s];
            uint8_t si = sym_decode[s].si;
            uint8_t sj = sym_decode[s].sj;
            uint8_t sl = sym_decode[s].sl;
            si_base[(sj * g_v + sl) * g_v + si] = sv;
            sj_base[(si * g_v + sl) * g_v + sj] = sv;
            sl_base[(si * g_v + sj) * g_v + sl] = sv;
        }
    }
#endif
}

static void rebuild_state_from_table(const uint8_t tbl[MAX_N][MAX_K], int nrows) {
    memcpy(cur_table, tbl, (size_t)nrows * sizeof(cur_table[0]));
    memset(g_cnt, 0, g_total_entries * sizeof(uint16_t));
    for (int r = 0; r < nrows; r++) {
        const uint8_t *row = cur_table[r];
        for (int t = 0; t < g_num_triples; t++) {
            int i = triple_cols[t].i;
            int j = triple_cols[t].j;
            int l = triple_cols[t].l;
            int s = row[i] * g_v2 + row[j] * g_v + row[l];
            g_cnt[(size_t)t * (size_t)g_v3 + (size_t)s]++;
        }
    }
    g_num_holes = 0;
    for (int t = 0; t < g_num_triples; t++) {
        uint32_t base = (uint32_t)t * (uint32_t)g_v3;
        for (int s = 0; s < g_v3; s++) {
            uint32_t idx = base + (uint32_t)s;
            if (g_cnt[idx] == 0) {
                g_hole_pos[idx] = (int32_t)g_num_holes;
                g_holes[g_num_holes++] = ((uint32_t)t << 16) | (uint32_t)s;
            } else {
                g_hole_pos[idx] = -1;
            }
        }
    }
    build_col_sym();
    build_views_from_cnt();
}

/* ---------- Verify from scratch ---------- */

static void verify_state(uint64_t moves) {
    static uint16_t *chk = NULL;
    if (!chk) {
        chk = (uint16_t *)malloc(g_total_entries * sizeof(uint16_t));
        if (!chk) {
            fprintf(stderr, "out of memory in verify\n");
            exit(2);
        }
    }
    memset(chk, 0, g_total_entries * sizeof(uint16_t));

    for (int r = 0; r < g_n; r++) {
        const uint8_t *row = cur_table[r];
        for (int c = 0; c < g_k; c++) {
            if (row[c] >= g_v) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: illegal symbol row=%d col=%d val=%u\n",
                        (unsigned long long)moves, r, c, row[c]);
                exit(3);
            }
            if (col_sym[c][r] != row[c]) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: col_sym mismatch row=%d col=%d\n",
                        (unsigned long long)moves, r, c);
                exit(3);
            }
        }
        for (int t = 0; t < g_num_triples; t++) {
            int i = triple_cols[t].i;
            int j = triple_cols[t].j;
            int l = triple_cols[t].l;
            int s = row[i] * g_v2 + row[j] * g_v + row[l];
            chk[(size_t)t * (size_t)g_v3 + (size_t)s]++;
        }
    }

    if (g_n >= 16) {
        for (int c = 0; c < g_k; c++) {
            for (int r = 0; r < 16; r++) {
                if (col_sym[c][g_n + r] != cur_table[r][c]) {
                    fprintf(stderr, "VERIFY FAIL at moves=%llu: col_sym mirror mismatch r=%d c=%d\n",
                            (unsigned long long)moves, r, c);
                    exit(3);
                }
            }
        }
    }

    uint32_t chk_holes = 0;
    for (uint32_t idx = 0; idx < g_total_entries; idx++) {
        if (chk[idx] != g_cnt[idx]) {
            fprintf(stderr, "VERIFY FAIL at moves=%llu: cnt mismatch idx=%u got=%u exp=%u\n",
                    (unsigned long long)moves, idx, g_cnt[idx], chk[idx]);
            exit(3);
        }
        if (chk[idx] == 0) {
            chk_holes++;
            int32_t p = g_hole_pos[idx];
            if (p < 0 || (uint32_t)p >= g_num_holes) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: missing hole idx=%u pos=%d\n",
                        (unsigned long long)moves, idx, p);
                exit(3);
            }
            uint32_t packed = g_holes[p];
            uint32_t ft = packed >> 16;
            uint32_t fs = packed & 0xFFFFu;
            if (ft * (uint32_t)g_v3 + fs != idx) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: hole list mismatch idx=%u\n",
                        (unsigned long long)moves, idx);
                exit(3);
            }
        } else {
            if (g_hole_pos[idx] != -1) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: non-hole in hole_pos idx=%u pos=%d\n",
                        (unsigned long long)moves, idx, g_hole_pos[idx]);
                exit(3);
            }
        }
    }

    if (chk_holes != g_num_holes) {
        fprintf(stderr, "VERIFY FAIL at moves=%llu: hole count mismatch got=%u exp=%u\n",
                (unsigned long long)moves, g_num_holes, chk_holes);
        exit(3);
    }

#if LAYOUT == 1
    for (int t = 0; t < g_num_triples; t++) {
        int i = triple_cols[t].i;
        int j = triple_cols[t].j;
        int l = triple_cols[t].l;
        uint16_t *mi = g_mask_col[i] + (size_t)pair_id_in_col[i][j][l] * (size_t)g_v2;
        uint16_t *mj = g_mask_col[j] + (size_t)pair_id_in_col[j][i][l] * (size_t)g_v2;
        uint16_t *ml = g_mask_col[l] + (size_t)pair_id_in_col[l][i][j] * (size_t)g_v2;
        const uint16_t *ct = chk + (size_t)t * (size_t)g_v3;
        for (int s = 0; s < g_v3; s++) {
            uint16_t cv = ct[s];
            uint8_t si = sym_decode[s].si;
            uint8_t sj = sym_decode[s].sj;
            uint8_t sl = sym_decode[s].sl;
            uint16_t exp_u = (cv == 1) ? 1u : 0u;
            uint16_t exp_z = (cv == 0) ? 1u : 0u;
            uint16_t wi = mi[sj * g_v + sl];
            uint16_t wj = mj[si * g_v + sl];
            uint16_t wl = ml[si * g_v + sj];
            if (((wi >> si) & 1u) != exp_u || ((wi >> (si + 8)) & 1u) != exp_z ||
                ((wj >> sj) & 1u) != exp_u || ((wj >> (sj + 8)) & 1u) != exp_z ||
                ((wl >> sl) & 1u) != exp_u || ((wl >> (sl + 8)) & 1u) != exp_z) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: mask mismatch t=%d s=%d cnt=%u\n",
                        (unsigned long long)moves, t, s, cv);
                exit(3);
            }
        }
    }
#elif LAYOUT == 2
    for (int t = 0; t < g_num_triples; t++) {
        int i = triple_cols[t].i;
        int j = triple_cols[t].j;
        int l = triple_cols[t].l;
        uint8_t *si_base = g_sat_col[i] + (size_t)pair_id_in_col[i][j][l] * (size_t)g_v3;
        uint8_t *sj_base = g_sat_col[j] + (size_t)pair_id_in_col[j][i][l] * (size_t)g_v3;
        uint8_t *sl_base = g_sat_col[l] + (size_t)pair_id_in_col[l][i][j] * (size_t)g_v3;
        const uint16_t *ct = chk + (size_t)t * (size_t)g_v3;
        for (int s = 0; s < g_v3; s++) {
            uint8_t exp_sv = (ct[s] >= 2) ? 2 : (uint8_t)ct[s];
            uint8_t si = sym_decode[s].si;
            uint8_t sj = sym_decode[s].sj;
            uint8_t sl = sym_decode[s].sl;
            if (si_base[(sj * g_v + sl) * g_v + si] != exp_sv ||
                sj_base[(si * g_v + sl) * g_v + sj] != exp_sv ||
                sl_base[(si * g_v + sj) * g_v + sl] != exp_sv) {
                fprintf(stderr, "VERIFY FAIL at moves=%llu: sat mismatch t=%d s=%d cnt=%u\n",
                        (unsigned long long)moves, t, s, ct[s]);
                exit(3);
            }
        }
    }
#endif
}

/* ---------- Scoring (read-only) ---------- */

static inline int score_move(int c, const uint8_t *row, int old_sym, int new_sym) {
#if LAYOUT == 0
    const PairInfo *pi = pair_info[c];
    const int np = g_num_pairs;
    const int v3 = g_v3;
    int add = 0, sub = 0;
    for (int p = 0; p < np; p++) {
        uint32_t base = (uint32_t)pi[p].t * (uint32_t)v3 +
                        (uint32_t)row[pi[p].a] * (uint32_t)pi[p].s_a_stride +
                        (uint32_t)row[pi[p].b] * (uint32_t)pi[p].s_b_stride;
        uint32_t sc = (uint32_t)pi[p].s_c_stride;
        add += (g_cnt[base + (uint32_t)old_sym * sc] == 1);
        sub += (g_cnt[base + (uint32_t)new_sym * sc] == 0);
    }
    return add - sub;
#elif LAYOUT == 1
    const uint16_t *mp = g_mask_col[c];
    const uint8_t *rem = rem_cols[c];
    const int nrem = g_k - 1;
    const int v = g_v;
    const int v2 = g_v2;
    const int ob = old_sym;
    const int nb = new_sym + 8;
    int add = 0, sub = 0;
    for (int ai = 0; ai < nrem - 1; ai++) {
        const uint16_t *base = mp + row[rem[ai]] * v;
        int count = nrem - 1 - ai;
        for (int bi = ai + 1; bi < nrem; bi++) {
            uint16_t m = base[row[rem[bi]]];
            add += (m >> ob) & 1u;
            sub += (m >> nb) & 1u;
            base += v2;
        }
        mp += (size_t)count * (size_t)v2;
    }
    return add - sub;
#elif LAYOUT == 2
    const uint8_t *sp = g_sat_col[c];
    const uint8_t *rem = rem_cols[c];
    const int nrem = g_k - 1;
    const int v = g_v;
    const int v2 = g_v2;
    const int v3 = g_v3;
    int add = 0, sub = 0;
    for (int ai = 0; ai < nrem - 1; ai++) {
        const uint8_t *base = sp + (size_t)row[rem[ai]] * (size_t)v2;
        int count = nrem - 1 - ai;
        for (int bi = ai + 1; bi < nrem; bi++) {
            const uint8_t *cell = base + (size_t)row[rem[bi]] * (size_t)v;
            add += (cell[old_sym] == 1);
            sub += (cell[new_sym] == 0);
            base += v3;
        }
        sp += (size_t)count * (size_t)v3;
    }
    return add - sub;
#elif LAYOUT == 3
    const int k = g_k;
    const int v = g_v;
    const int v2 = g_v2;
    const int v3 = g_v3;
    const uint16_t *cnt = g_cnt;
    int add = 0, sub = 0;

    /* Group 0: c < a < b (t increments by +1 consecutively) */
    {
        const uint16_t *p_old_base = cnt + old_sym * v2;
        const ptrdiff_t diff = (ptrdiff_t)(new_sym - old_sym) * v2;
        for (int a = c + 1; a < k - 1; a++) {
            const uint16_t *base = p_old_base + g_g0_start[c][a] + row[a] * v;
            for (int b = a + 1; b < k; b++) {
                const uint16_t *po = base + row[b];
                add += (*po == 1);
                sub += (po[diff] == 0);
                base += v3;
            }
        }
    }

    /* Group 1: a < c < b (t increments by +1 for each fixed a) */
    if (c + 1 < k) {
        const uint16_t *p_old_base = cnt + old_sym * v;
        const ptrdiff_t diff = (ptrdiff_t)(new_sym - old_sym) * v;
        for (int a = 0; a < c; a++) {
            const uint16_t *base = p_old_base + g_g1_start[c][a] + row[a] * v2;
            for (int b = c + 1; b < k; b++) {
                const uint16_t *po = base + row[b];
                add += (*po == 1);
                sub += (po[diff] == 0);
                base += v3;
            }
        }
    }

    /* Group 2: a < b < c (old/new sym are adjacent, stride 1) */
    {
        const uint16_t *p_old_base = cnt + old_sym;
        const ptrdiff_t diff = (ptrdiff_t)(new_sym - old_sym);
        const uint32_t *g2 = g_g2_off[c];
        int p2 = 0;
        for (int a = 0; a < c; a++) {
            const uint16_t *a_base = p_old_base + row[a] * v2;
            for (int b = a + 1; b < c; b++) {
                const uint16_t *po = a_base + g2[p2++] + row[b] * v;
                add += (*po == 1);
                sub += (po[diff] == 0);
            }
        }
    }

    return add - sub;
#elif LAYOUT == 4
    const FastPair *fp = g_fast_pair[c];
    const uint8_t *fsc = g_fast_sc[c];
    const uint16_t *cnt = g_cnt;
    const int np = g_num_pairs;
    int add = 0, sub = 0;
    for (int p = 0; p < np; p++) {
        uint32_t base = fp[p].t_off +
                        (uint32_t)row[fp[p].a] * (uint32_t)fp[p].sa +
                        (uint32_t)row[fp[p].b] * (uint32_t)fp[p].sb;
        uint32_t sc = fsc[p];
        add += (cnt[base + (uint32_t)old_sym * sc] == 1);
        sub += (cnt[base + (uint32_t)new_sym * sc] == 0);
    }
    return add - sub;
#endif
}

/* ---------- Apply accepted move ---------- */

static inline void hole_add(uint32_t t, uint32_t s, uint32_t idx) {
    g_hole_pos[idx] = (int32_t)g_num_holes;
    g_holes[g_num_holes++] = (t << 16) | s;
}

static inline void hole_del(uint32_t idx) {
    int32_t p = g_hole_pos[idx];
    uint32_t last = g_holes[--g_num_holes];
    g_holes[p] = last;
    uint32_t lt = last >> 16;
    uint32_t ls = last & 0xFFFFu;
    g_hole_pos[lt * (uint32_t)g_v3 + ls] = p;
    g_hole_pos[idx] = -1;
}

#if LAYOUT == 1
static inline void mask_update_triple(int c, const PairInfo *pi, int p,
                                      uint8_t x, uint8_t y, uint8_t sym,
                                      uint16_t flip_c_mask,
                                      uint16_t flip_a_mask,
                                      uint16_t flip_b_mask) {
    int v = g_v;
    int v2 = g_v2;
    g_mask_col[c][(size_t)p * (size_t)v2 + x * v + y] ^= flip_c_mask;
    int xy_a, xy_b;
    if (pi->pos_c == 0) {
        xy_a = sym * v + y;
        xy_b = sym * v + x;
    } else if (pi->pos_c == 1) {
        xy_a = sym * v + y;
        xy_b = x * v + sym;
    } else {
        xy_a = y * v + sym;
        xy_b = x * v + sym;
    }
    g_mask_col[pi->a][(size_t)pi->p_for_a * (size_t)v2 + xy_a] ^= flip_a_mask;
    g_mask_col[pi->b][(size_t)pi->p_for_b * (size_t)v2 + xy_b] ^= flip_b_mask;
}
#elif LAYOUT == 2
static inline void sat_update_triple(int c, const PairInfo *pi, int p,
                                     uint8_t x, uint8_t y, uint8_t sym,
                                     uint8_t sv) {
    int v = g_v;
    int v3 = g_v3;
    g_sat_col[c][(size_t)p * (size_t)v3 + (x * v + y) * v + sym] = sv;
    int xy_a, xy_b;
    if (pi->pos_c == 0) {
        xy_a = sym * v + y;
        xy_b = sym * v + x;
    } else if (pi->pos_c == 1) {
        xy_a = sym * v + y;
        xy_b = x * v + sym;
    } else {
        xy_a = y * v + sym;
        xy_b = x * v + sym;
    }
    g_sat_col[pi->a][(size_t)pi->p_for_a * (size_t)v3 + xy_a * v + x] = sv;
    g_sat_col[pi->b][(size_t)pi->p_for_b * (size_t)v3 + xy_b * v + y] = sv;
}
#endif

static void apply_move(int r, int c, uint8_t old_sym, uint8_t new_sym) {
    uint8_t *row = cur_table[r];
    const PairInfo *plist = pair_info[c];
    const int np = g_num_pairs;
    const uint32_t v3 = (uint32_t)g_v3;

    for (int p = 0; p < np; p++) {
        const PairInfo *pi = &plist[p];
        uint8_t x = row[pi->a];
        uint8_t y = row[pi->b];
        uint32_t t = pi->t;
        uint32_t s_base = (uint32_t)x * (uint32_t)pi->s_a_stride +
                          (uint32_t)y * (uint32_t)pi->s_b_stride;
        uint32_t sc = (uint32_t)pi->s_c_stride;
        uint32_t s_old = s_base + (uint32_t)old_sym * sc;
        uint32_t s_new = s_base + (uint32_t)new_sym * sc;
        uint32_t idx_old = t * v3 + s_old;
        uint32_t idx_new = t * v3 + s_new;

        uint16_t oc = g_cnt[idx_old]--;
        if (oc == 1) {
            hole_add(t, s_old, idx_old);
#if LAYOUT == 1
            mask_update_triple(c, pi, p, x, y, old_sym,
                               (uint16_t)((1u << old_sym) | (1u << (old_sym + 8))),
                               (uint16_t)((1u << x) | (1u << (x + 8))),
                               (uint16_t)((1u << y) | (1u << (y + 8))));
#elif LAYOUT == 2
            sat_update_triple(c, pi, p, x, y, old_sym, 0);
#endif
        } else if (oc == 2) {
#if LAYOUT == 1
            mask_update_triple(c, pi, p, x, y, old_sym,
                               (uint16_t)(1u << old_sym),
                               (uint16_t)(1u << x),
                               (uint16_t)(1u << y));
#elif LAYOUT == 2
            sat_update_triple(c, pi, p, x, y, old_sym, 1);
#endif
        }

        uint16_t nc = ++g_cnt[idx_new];
        if (nc == 1) {
            hole_del(idx_new);
#if LAYOUT == 1
            mask_update_triple(c, pi, p, x, y, new_sym,
                               (uint16_t)((1u << new_sym) | (1u << (new_sym + 8))),
                               (uint16_t)((1u << x) | (1u << (x + 8))),
                               (uint16_t)((1u << y) | (1u << (y + 8))));
#elif LAYOUT == 2
            sat_update_triple(c, pi, p, x, y, new_sym, 1);
#endif
        } else if (nc == 2) {
#if LAYOUT == 1
            mask_update_triple(c, pi, p, x, y, new_sym,
                               (uint16_t)(1u << new_sym),
                               (uint16_t)(1u << x),
                               (uint16_t)(1u << y));
#elif LAYOUT == 2
            sat_update_triple(c, pi, p, x, y, new_sym, 2);
#endif
        }
    }

    row[c] = new_sym;
    col_sym_set(r, c, new_sym);
}

/* ---------- Aimed move row finder ---------- */

#if AIMED_NEON
static inline uint32_t neon_movemask16(uint8x16_t v) {
    /* Convert 0xFF/0x00 lane bytes into a 16-bit mask */
    static const uint8_t bit_weights[16] = {
        1, 2, 4, 8, 16, 32, 64, 128,
        1, 2, 4, 8, 16, 32, 64, 128
    };
    uint8x16_t w = vld1q_u8(bit_weights);
    uint8x16_t masked = vandq_u8(v, w);
    uint32_t lo = (uint32_t)vaddv_u8(vget_low_u8(masked));
    uint32_t hi = (uint32_t)vaddv_u8(vget_high_u8(masked));
    return lo | (hi << 8);
}
#endif

static inline int find_aimed_row(Rng *rng, int i, int j, int l,
                                 uint8_t si, uint8_t sj, uint8_t sl) {
#if AIMED_NEON
    uint8x16_t vi = vdupq_n_u8(si);
    uint8x16_t vj = vdupq_n_u8(sj);
    uint8x16_t vl = vdupq_n_u8(sl);
    const uint8_t *ci = col_sym[i];
    const uint8_t *cj = col_sym[j];
    const uint8_t *cl = col_sym[l];

    if (g_n < 16) {
        uint8x16_t mi = vceqq_u8(vld1q_u8(ci), vi);
        uint8x16_t mj = vceqq_u8(vld1q_u8(cj), vj);
        uint8x16_t ml = vceqq_u8(vld1q_u8(cl), vl);
        uint8x16_t two = vorrq_u8(vorrq_u8(vandq_u8(mi, mj), vandq_u8(mi, ml)),
                                  vandq_u8(mj, ml));
        uint32_t mask = neon_movemask16(two) & ((1u << g_n) - 1u);
        if (!mask) return -1;
        int cnt = __builtin_popcount(mask);
        int pick = (int)rng_bound(rng, (uint32_t)cnt);
        while (pick-- > 0) mask &= mask - 1u;
        return __builtin_ctz(mask);
    }

    int start = (int)rng_bound(rng, (uint32_t)g_n);
    int n_chunks = AIMED_MAX_TRIES / 16; /* 4 chunks = 64 rows */
    for (int ch = 0; ch < n_chunks; ch++) {
        int off = start + ch * 16;
        if (off >= g_n) off -= g_n;
        uint8x16_t mi = vceqq_u8(vld1q_u8(ci + off), vi);
        uint8x16_t mj = vceqq_u8(vld1q_u8(cj + off), vj);
        uint8x16_t ml = vceqq_u8(vld1q_u8(cl + off), vl);
        uint8x16_t two = vorrq_u8(vorrq_u8(vandq_u8(mi, mj), vandq_u8(mi, ml)),
                                  vandq_u8(mj, ml));
        uint32_t mask = neon_movemask16(two);
        if (mask) {
            int cnt = __builtin_popcount(mask);
            int pick = (int)rng_bound(rng, (uint32_t)cnt);
            while (pick-- > 0) mask &= mask - 1u;
            int r = off + __builtin_ctz(mask);
            if (r >= g_n) r -= g_n;
            return r;
        }
    }
    return -1;
#else
    for (int tries = 0; tries < AIMED_MAX_TRIES; tries++) {
        int r = (int)rng_bound(rng, (uint32_t)g_n);
        const uint8_t *rp = cur_table[r];
        int m = (rp[i] == si) + (rp[j] == sj) + (rp[l] == sl);
        if (m == 2) return r;
    }
    return -1;
#endif
}

/* ---------- Acceptance threshold table ---------- */

static void build_accept_table(double temp) {
    g_accept_thresh[0] = UINT64_MAX;
    for (int d = 1; d <= g_num_pairs; d++) {
        double p = exp(-(double)d / temp);
        if (p >= 1.0) {
            g_accept_thresh[d] = UINT64_MAX;
        } else if (p <= 0.0) {
            g_accept_thresh[d] = 0;
        } else {
            double scaled = p * 18446744073709551616.0;
            g_accept_thresh[d] = (scaled >= 18446744073709551616.0)
                                     ? UINT64_MAX
                                     : (uint64_t)scaled;
        }
    }
}

/* ---------- I/O ---------- */

static void load_table(const char *path, int v) {
    FILE *fp = fopen(path, "r");
    if (!fp) {
        fprintf(stderr, "cannot open table '%s': %s\n", path, strerror(errno));
        exit(2);
    }

    char line[4096];
    int n = 0;
    int k = -1;
    while (fgets(line, sizeof(line), fp)) {
        char *p = line;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (*p == '\0') continue;
        if (n >= MAX_N) {
            fprintf(stderr, "too many rows (max %d)\n", MAX_N);
            fclose(fp);
            exit(2);
        }
        int col = 0;
        while (*p != '\0') {
            char *end = NULL;
            long val = strtol(p, &end, 10);
            if (end == p) {
                fprintf(stderr, "invalid integer at row %d col %d\n", n, col);
                fclose(fp);
                exit(2);
            }
            if (val < 0 || val >= v) {
                fprintf(stderr, "symbol %ld out of range [0,%d) at row %d col %d\n",
                        val, v, n, col);
                fclose(fp);
                exit(2);
            }
            if (col >= MAX_K) {
                fprintf(stderr, "too many columns (max %d)\n", MAX_K);
                fclose(fp);
                exit(2);
            }
            orig_table[n][col++] = (uint8_t)val;
            p = end;
            while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        }
        if (k < 0) {
            k = col;
        } else if (col != k) {
            fprintf(stderr, "row %d has %d columns, expected %d\n", n, col, k);
            fclose(fp);
            exit(2);
        }
        n++;
    }
    fclose(fp);

    if (n < 1 || k < 3 || k > MAX_K || v < 2 || v > MAX_V) {
        fprintf(stderr, "invalid table dimensions: N=%d k=%d v=%d\n", n, k, v);
        exit(2);
    }
    g_n_orig = n;
    g_k = k;
    g_v = v;
}

static void write_table_atomic(const char *out_path,
                               const uint8_t tbl[MAX_N][MAX_K],
                               int nrows, int k) {
    char tmp_path[4096];
    int written = snprintf(tmp_path, sizeof(tmp_path), "%s.tmp.%ld",
                           out_path, (long)getpid());
    if (written < 0 || (size_t)written >= sizeof(tmp_path)) {
        fprintf(stderr, "output path too long\n");
        exit(2);
    }

    FILE *fp = fopen(tmp_path, "w");
    if (!fp) {
        fprintf(stderr, "cannot open temp file '%s': %s\n", tmp_path, strerror(errno));
        exit(2);
    }

    for (int r = 0; r < nrows; r++) {
        for (int c = 0; c < k; c++) {
            if (c > 0 && fputc(' ', fp) == EOF) {
                fprintf(stderr, "write error\n");
                fclose(fp);
                exit(2);
            }
            if (fprintf(fp, "%u", (unsigned)tbl[r][c]) < 0) {
                fprintf(stderr, "write error\n");
                fclose(fp);
                exit(2);
            }
        }
        if (fputc('\n', fp) == EOF) {
            fprintf(stderr, "write error\n");
            fclose(fp);
            exit(2);
        }
    }

    if (fclose(fp) != 0) {
        fprintf(stderr, "close error on '%s': %s\n", tmp_path, strerror(errno));
        exit(2);
    }
    if (rename(tmp_path, out_path) != 0) {
        fprintf(stderr, "rename '%s' -> '%s' failed: %s\n",
                tmp_path, out_path, strerror(errno));
        exit(2);
    }
}

/* ---------- Drop row selection ---------- */

static int choose_drop_row(const char *drop_arg, Rng *rng) {
    if (strcmp(drop_arg, "none") == 0) {
        return -1;
    }
    if (strcmp(drop_arg, "best") == 0) {
        /* Build exact counts on the full table */
        memset(g_cnt, 0, g_total_entries * sizeof(uint16_t));
        for (int r = 0; r < g_n_orig; r++) {
            const uint8_t *row = orig_table[r];
            for (int t = 0; t < g_num_triples; t++) {
                int i = triple_cols[t].i;
                int j = triple_cols[t].j;
                int l = triple_cols[t].l;
                int s = row[i] * g_v2 + row[j] * g_v + row[l];
                g_cnt[(size_t)t * (size_t)g_v3 + (size_t)s]++;
            }
        }

        uint32_t min_u = UINT32_MAX;
        uint32_t uniq[MAX_N];
        for (int r = 0; r < g_n_orig; r++) {
            const uint8_t *row = orig_table[r];
            uint32_t u = 0;
            for (int t = 0; t < g_num_triples; t++) {
                int i = triple_cols[t].i;
                int j = triple_cols[t].j;
                int l = triple_cols[t].l;
                int s = row[i] * g_v2 + row[j] * g_v + row[l];
                if (g_cnt[(size_t)t * (size_t)g_v3 + (size_t)s] == 1) u++;
            }
            uniq[r] = u;
            if (u < min_u) min_u = u;
        }

        int ties[MAX_N];
        int nties = 0;
        for (int r = 0; r < g_n_orig; r++) {
            if (uniq[r] == min_u) ties[nties++] = r;
        }
        return ties[rng_bound(rng, (uint32_t)nties)];
    }

    char *end = NULL;
    long idx = strtol(drop_arg, &end, 10);
    if (*end != '\0' || end == drop_arg || idx < 0 || idx >= g_n_orig) {
        fprintf(stderr, "invalid --drop value '%s' (expected 0..%d, 'best', or 'none')\n",
                drop_arg, g_n_orig - 1);
        exit(2);
    }
    return (int)idx;
}

/* ---------- CLI ---------- */

static void usage(const char *prog) {
    fprintf(stderr,
            "Usage: %s TABLE V --drop D --seed S --seconds T --temps a,b,c --segment G --out FILE [--verify]\n",
            prog);
    exit(2);
}

static int parse_temps(const char *arg, double temps[MAX_TEMPS]) {
    int count = 0;
    const char *p = arg;
    while (*p != '\0') {
        if (count >= MAX_TEMPS) {
            fprintf(stderr, "too many temperatures (max %d)\n", MAX_TEMPS);
            exit(2);
        }
        char *end = NULL;
        double val = strtod(p, &end);
        if (end == p || !(val > 0.0)) {
            fprintf(stderr, "invalid temperature in '%s'\n", arg);
            exit(2);
        }
        temps[count++] = val;
        if (*end == ',') {
            p = end + 1;
            if (*p == '\0') {
                fprintf(stderr, "trailing comma in --temps '%s'\n", arg);
                exit(2);
            }
        } else if (*end == '\0') {
            break;
        } else {
            fprintf(stderr, "invalid character in --temps '%s'\n", arg);
            exit(2);
        }
    }
    if (count == 0) {
        fprintf(stderr, "empty --temps\n");
        exit(2);
    }
    return count;
}

/* ---------- Main search loop ---------- */

static inline int pick_move_and_score(Rng *rng, int *out_r, int *out_c,
                                      uint8_t *out_old, uint8_t *out_new) {
    int r, c;
    uint8_t old_sym, new_sym;
    int aimed = (rng_bound(rng, 10) < 3);

    if (aimed && g_num_holes > 0) {
        uint32_t packed = g_holes[rng_bound(rng, g_num_holes)];
        uint32_t t = packed >> 16;
        uint32_t s = packed & 0xFFFFu;
        int i = triple_cols[t].i;
        int j = triple_cols[t].j;
        int l = triple_cols[t].l;
        uint8_t si = sym_decode[s].si;
        uint8_t sj = sym_decode[s].sj;
        uint8_t sl = sym_decode[s].sl;

        r = find_aimed_row(rng, i, j, l, si, sj, sl);
        if (r >= 0) {
            const uint8_t *rp = cur_table[r];
            if (rp[i] != si) {
                c = i;
                old_sym = rp[i];
                new_sym = si;
            } else if (rp[j] != sj) {
                c = j;
                old_sym = rp[j];
                new_sym = sj;
            } else {
                c = l;
                old_sym = rp[l];
                new_sym = sl;
            }
            *out_r = r;
            *out_c = c;
            *out_old = old_sym;
            *out_new = new_sym;
            return score_move(c, rp, old_sym, new_sym);
        }
    }

    r = (int)rng_bound(rng, (uint32_t)g_n);
    c = (int)rng_bound(rng, (uint32_t)g_k);
    old_sym = cur_table[r][c];
    uint32_t pick = rng_bound(rng, (uint32_t)(g_v - 1));
    new_sym = (uint8_t)(pick + (pick >= old_sym));
    *out_r = r;
    *out_c = c;
    *out_old = old_sym;
    *out_new = new_sym;
    return score_move(c, cur_table[r], old_sym, new_sym);
}

int main(int argc, char **argv) {
    if (argc < 3) usage(argv[0]);

    const char *table_path = argv[1];
    char *v_end = NULL;
    long v_arg = strtol(argv[2], &v_end, 10);
    if (*v_end != '\0' || v_arg < 2 || v_arg > MAX_V) {
        fprintf(stderr, "invalid V '%s' (expected 2..%d)\n", argv[2], MAX_V);
        return 2;
    }

    const char *drop_arg = NULL;
    uint64_t seed = 0;
    int has_seed = 0;
    double max_seconds = 0.0;
    int has_seconds = 0;
    const char *temps_arg = NULL;
    double seg_seconds = 0.0;
    int has_segment = 0;
    const char *out_path = NULL;
    int do_verify = 0;

    for (int i = 3; i < argc; i++) {
        if (strcmp(argv[i], "--drop") == 0 && i + 1 < argc) {
            drop_arg = argv[++i];
        } else if (strcmp(argv[i], "--seed") == 0 && i + 1 < argc) {
            char *end = NULL;
            seed = strtoull(argv[++i], &end, 10);
            if (*end != '\0') {
                fprintf(stderr, "invalid --seed\n");
                return 2;
            }
            has_seed = 1;
        } else if (strcmp(argv[i], "--seconds") == 0 && i + 1 < argc) {
            char *end = NULL;
            max_seconds = strtod(argv[++i], &end);
            if (*end != '\0' || max_seconds < 0.0) {
                fprintf(stderr, "invalid --seconds\n");
                return 2;
            }
            has_seconds = 1;
        } else if (strcmp(argv[i], "--temps") == 0 && i + 1 < argc) {
            temps_arg = argv[++i];
        } else if (strcmp(argv[i], "--segment") == 0 && i + 1 < argc) {
            char *end = NULL;
            seg_seconds = strtod(argv[++i], &end);
            if (*end != '\0' || !(seg_seconds > 0.0)) {
                fprintf(stderr, "invalid --segment\n");
                return 2;
            }
            has_segment = 1;
        } else if (strcmp(argv[i], "--out") == 0 && i + 1 < argc) {
            out_path = argv[++i];
        } else if (strcmp(argv[i], "--verify") == 0) {
            do_verify = 1;
        } else {
            fprintf(stderr, "unknown or incomplete argument: %s\n", argv[i]);
            usage(argv[0]);
        }
    }

    if (!drop_arg || !has_seed || !has_seconds || !temps_arg || !has_segment || !out_path) {
        usage(argv[0]);
    }

    double temps[MAX_TEMPS];
    int num_temps = parse_temps(temps_arg, temps);

    load_table(table_path, (int)v_arg);
    init_geometry();

    Rng rng;
    rng_seed(&rng, seed);

    int drop_idx = choose_drop_row(drop_arg, &rng);
    char drop_label[32];
    if (drop_idx < 0) {
        g_n = g_n_orig;
        memcpy(init_table, orig_table, (size_t)g_n * sizeof(init_table[0]));
        snprintf(drop_label, sizeof(drop_label), "none");
    } else {
        if (g_n_orig < 2) {
            fprintf(stderr, "cannot drop a row when N < 2\n");
            free_state();
            return 2;
        }
        int dst = 0;
        for (int r = 0; r < g_n_orig; r++) {
            if (r == drop_idx) continue;
            memcpy(init_table[dst++], orig_table[r], (size_t)g_k);
        }
        g_n = dst;
        snprintf(drop_label, sizeof(drop_label), "%d", drop_idx);
    }

    rebuild_state_from_table(init_table, g_n);
    if (do_verify) {
        verify_state(0);
    }

    uint32_t best_holes = g_num_holes;
    memcpy(best_table, cur_table, (size_t)g_n * sizeof(best_table[0]));

    double t_start = now_cpu_seconds();
    uint64_t total_moves = 0;

    write_table_atomic(out_path, best_table, g_n, g_k);
    printf("BEST seconds=%.4f moves=%llu temp=%.6g holes=%u\n",
           0.0, (unsigned long long)0, temps[0], best_holes);
    fflush(stdout);

    static const char *const start_names[3] = {"init", "best", "current"};
    int seg = 0;
    uint32_t verify_countdown = VERIFY_INTERVAL;
    double elapsed = 0.0;

    while (best_holes > 0 && elapsed < max_seconds) {
        double temp = temps[seg % num_temps];
        int start_kind = seg % 3;
        build_accept_table(temp);

        if (seg > 0) {
            if (start_kind == 0) {
                rebuild_state_from_table(init_table, g_n);
            } else if (start_kind == 1) {
                rebuild_state_from_table(best_table, g_n);
            }
        }

        double seg_start = now_cpu_seconds();
        double seg_deadline = seg_start + seg_seconds;
        if (t_start + max_seconds < seg_deadline) {
            seg_deadline = t_start + max_seconds;
        }
        uint64_t seg_moves = 0;
        uint32_t seg_best = g_num_holes;

        if (do_verify) {
            for (;;) {
                int r, c;
                uint8_t old_sym, new_sym;
                int delta = pick_move_and_score(&rng, &r, &c, &old_sym, &new_sym);
                seg_moves++;
                total_moves++;

                int accept = 0;
                if (delta <= 0) {
                    accept = 1;
                } else {
                    uint64_t thresh = g_accept_thresh[delta];
                    if (thresh > 0 && rng_next(&rng) < thresh) {
                        accept = 1;
                    }
                }

                if (accept) {
                    apply_move(r, c, old_sym, new_sym);
                    if (g_num_holes < seg_best) {
                        seg_best = g_num_holes;
                    }
                    if (g_num_holes < best_holes) {
                        best_holes = g_num_holes;
                        memcpy(best_table, cur_table, (size_t)g_n * sizeof(best_table[0]));
                        elapsed = now_cpu_seconds() - t_start;
                        write_table_atomic(out_path, best_table, g_n, g_k);
                        printf("BEST seconds=%.4f moves=%llu temp=%.6g holes=%u\n",
                               elapsed, (unsigned long long)total_moves, temp, best_holes);
                        fflush(stdout);
                        if (best_holes == 0) {
                            break;
                        }
                    }
                }

                if (--verify_countdown == 0) {
                    verify_state(total_moves);
                    verify_countdown = VERIFY_INTERVAL;
                }

                if ((seg_moves & (CHECK_INTERVAL - 1u)) == 0) {
                    double now = now_cpu_seconds();
                    elapsed = now - t_start;
                    if (now >= seg_deadline) break;
                }
            }
        } else {
            for (;;) {
                int r, c;
                uint8_t old_sym, new_sym;
                int delta = pick_move_and_score(&rng, &r, &c, &old_sym, &new_sym);
                seg_moves++;
                total_moves++;

                int accept = 0;
                if (delta <= 0) {
                    accept = 1;
                } else {
                    uint64_t thresh = g_accept_thresh[delta];
                    if (thresh > 0 && rng_next(&rng) < thresh) {
                        accept = 1;
                    }
                }

                if (accept) {
                    apply_move(r, c, old_sym, new_sym);
                    if (g_num_holes < seg_best) {
                        seg_best = g_num_holes;
                    }
                    if (g_num_holes < best_holes) {
                        best_holes = g_num_holes;
                        memcpy(best_table, cur_table, (size_t)g_n * sizeof(best_table[0]));
                        elapsed = now_cpu_seconds() - t_start;
                        write_table_atomic(out_path, best_table, g_n, g_k);
                        printf("BEST seconds=%.4f moves=%llu temp=%.6g holes=%u\n",
                               elapsed, (unsigned long long)total_moves, temp, best_holes);
                        fflush(stdout);
                        if (best_holes == 0) {
                            break;
                        }
                    }
                }

                if ((seg_moves & (CHECK_INTERVAL - 1u)) == 0) {
                    double now = now_cpu_seconds();
                    elapsed = now - t_start;
                    if (now >= seg_deadline) break;
                }
            }
        }

        double seg_now = now_cpu_seconds();
        double seg_dt = seg_now - seg_start;
        elapsed = seg_now - t_start;
        double mps = (seg_dt > 0.0) ? ((double)seg_moves / seg_dt) : 0.0;
        printf("SEG %d temp=%.6g start=%s best=%u mps=%.0f\n",
               seg, temp, start_names[start_kind], seg_best, mps);
        fflush(stdout);
        seg++;
    }

    if (do_verify) {
        verify_state(total_moves);
    }

    elapsed = now_cpu_seconds() - t_start;
    printf("DONE seconds=%.4f moves=%llu best=%u drop=%s\n",
           elapsed, (unsigned long long)total_moves, best_holes, drop_label);
    fflush(stdout);

    free_state();
    return 0;
}
