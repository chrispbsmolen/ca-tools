/*
 * Weighted local search for M(R) representative sets of size m over GF(q).
 * Additive constraint weights in the style of PAWS (Thornton, Pham, Bain and Ferreira 2004);
 * there is no tabu list. M(R) is the strength-2 model of Justus Jeserigk, who also used local search
 * on it (scripts/phase8_p7_tabu.c) and tabu with PAWS weights on his k = q + 3 model
 * (scripts/phase9_m3_search.c), both in covering-arrays-theory.
 * Each row r in 0..m-1 is a 4-tuple (c, d, a, b) in GF(q)^4.
 * Constraints to cover (all pairs in M(R) of width q+2):
 *   1. (c, d) covers all q^2 pairs.
 *   2. For each al in 0..q-1: (c + al*d, a) covers all q^2 pairs.
 *   3. For each al in 0..q-1: (c + al*d, b) covers all q^2 pairs.
 *   4. (a, b) covers all q^2 pairs.
 * Total pairs: (2q + 2) * q^2.
 *
 * Moves:
 *   Pick a random uncovered constraint (or focus on one), and try changing
 *   a single coordinate (c, d, a, or b) OR (a,b) simultaneously OR (c,d) simultaneously
 *   in some row r to cover it, picking the move with minimum weighted delta!
 *
 * Usage:
 *   ./search q m seed max_secs [init_file] [out_file]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define MAXQ 32
#define MAXM 1024

static int Q;
static int ADD[MAXQ][MAXQ], SUB[MAXQ][MAXQ], MUL[MAXQ][MAXQ], INV[MAXQ];

static void init_gf(int q) {
    Q = q;
    if (q == 9) {
        /* GF(9) = F_3[x]/(x^2 + 1), elements 3*a1 + a0 */
        /* Note: any field rep of GF(9) is isomorphic! Let's use x^2 + 1 over F_3: a0 + a1*i, i^2 = 2 */
        for (int a = 0; a < 9; a++) {
            int a0 = a % 3, a1 = a / 3;
            for (int b = 0; b < 9; b++) {
                int b0 = b % 3, b1 = b / 3;
                ADD[a][b] = ((a0 + b0) % 3) + 3 * ((a1 + b1) % 3);
                SUB[a][b] = ((a0 - b0 + 3) % 3) + 3 * ((a1 - b1 + 3) % 3);
                int r0 = (a0 * b0 + 2 * a1 * b1) % 3;
                int r1 = (a0 * b1 + a1 * b0) % 3;
                MUL[a][b] = r0 + 3 * r1;
            }
        }
    } else if (q == 16) {
        /* GF(16) = F_2[x]/(x^4 + x + 1), poly = 0x13 */
        for (int a = 0; a < 16; a++) {
            for (int b = 0; b < 16; b++) {
                ADD[a][b] = a ^ b;
                SUB[a][b] = a ^ b;
                int p = 0, aa = a, bb = b;
                for (int i = 0; i < 4; i++) {
                    if (bb & 1) p ^= aa;
                    int hi = aa & 8;
                    aa <<= 1;
                    if (hi) aa ^= 0x13;
                    bb >>= 1;
                }
                MUL[a][b] = p & 15;
            }
        }
    } else {
        /* Prime field GF(p) */
        for (int a = 0; a < q; a++) {
            for (int b = 0; b < q; b++) {
                ADD[a][b] = (a + b) % q;
                SUB[a][b] = (a - b + q) % q;
                MUL[a][b] = (a * b) % q;
            }
        }
    }
    INV[0] = 0;
    for (int a = 1; a < q; a++) {
        for (int b = 1; b < q; b++) {
            if (MUL[a][b] == 1) { INV[a] = b; break; }
        }
    }
}

static uint64_t rng_state;
static inline uint64_t xorshift64(void) {
    uint64_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    return rng_state = x;
}

typedef struct {
    int c, d, a, b;
} Row;

static int M;
static Row rows[MAXM];

/* Counts for each constraint:
 *   cnt_cd[c*Q + d]
 *   cnt_ab[a*Q + b]
 *   cnt_la[al][u*Q + a]
 *   cnt_lb[al][u*Q + b]
 */
static int cnt_cd[MAXQ * MAXQ];
static int cnt_ab[MAXQ * MAXQ];
static int cnt_la[MAXQ][MAXQ * MAXQ];
static int cnt_lb[MAXQ][MAXQ * MAXQ];

/* Weights (PAWS) */
static int w_cd[MAXQ * MAXQ];
static int w_ab[MAXQ * MAXQ];
static int w_la[MAXQ][MAXQ * MAXQ];
static int w_lb[MAXQ][MAXQ * MAXQ];

/* List of uncovered constraints encoded as:
 *   type 0: cd, idx = c*Q + d
 *   type 1: ab, idx = a*Q + b
 *   type 2: la, al, idx = u*Q + a
 *   type 3: lb, al, idx = u*Q + b
 */
typedef struct {
    int type, al, idx;
} Unc;

static Unc unc_list[MAXQ * MAXQ * (2 * MAXQ + 2)];
static int unc_pos_cd[MAXQ * MAXQ];
static int unc_pos_ab[MAXQ * MAXQ];
static int unc_pos_la[MAXQ][MAXQ * MAXQ];
static int unc_pos_lb[MAXQ][MAXQ * MAXQ];
static int n_unc = 0;

static inline void unc_add(int type, int al, int idx, int *pos_slot) {
    int p = n_unc++;
    unc_list[p].type = type;
    unc_list[p].al = al;
    unc_list[p].idx = idx;
    *pos_slot = p;
}

static inline void unc_del(int *pos_slot) {
    int p = *pos_slot;
    int last = --n_unc;
    if (p != last) {
        Unc u = unc_list[last];
        unc_list[p] = u;
        if (u.type == 0) unc_pos_cd[u.idx] = p;
        else if (u.type == 1) unc_pos_ab[u.idx] = p;
        else if (u.type == 2) unc_pos_la[u.al][u.idx] = p;
        else unc_pos_lb[u.al][u.idx] = p;
    }
    *pos_slot = -1;
}

static inline void add_row_counts(const Row *r) {
    int cd = r->c * Q + r->d;
    if (cnt_cd[cd]++ == 0) unc_del(&unc_pos_cd[cd]);
    int ab = r->a * Q + r->b;
    if (cnt_ab[ab]++ == 0) unc_del(&unc_pos_ab[ab]);
    for (int al = 0; al < Q; al++) {
        int u = ADD[r->c][MUL[al][r->d]];
        int ia = u * Q + r->a;
        if (cnt_la[al][ia]++ == 0) unc_del(&unc_pos_la[al][ia]);
        int ib = u * Q + r->b;
        if (cnt_lb[al][ib]++ == 0) unc_del(&unc_pos_lb[al][ib]);
    }
}

static inline void rem_row_counts(const Row *r) {
    int cd = r->c * Q + r->d;
    if (--cnt_cd[cd] == 0) unc_add(0, 0, cd, &unc_pos_cd[cd]);
    int ab = r->a * Q + r->b;
    if (--cnt_ab[ab] == 0) unc_add(1, 0, ab, &unc_pos_ab[ab]);
    for (int al = 0; al < Q; al++) {
        int u = ADD[r->c][MUL[al][r->d]];
        int ia = u * Q + r->a;
        if (--cnt_la[al][ia] == 0) unc_add(2, al, ia, &unc_pos_la[al][ia]);
        int ib = u * Q + r->b;
        if (--cnt_lb[al][ib] == 0) unc_add(3, al, ib, &unc_pos_lb[al][ib]);
    }
}

static void init_counts(void) {
    n_unc = 0;
    for (int i = 0; i < Q * Q; i++) {
        cnt_cd[i] = 0; w_cd[i] = 1; unc_add(0, 0, i, &unc_pos_cd[i]);
        cnt_ab[i] = 0; w_ab[i] = 1; unc_add(1, 0, i, &unc_pos_ab[i]);
    }
    for (int al = 0; al < Q; al++) {
        for (int i = 0; i < Q * Q; i++) {
            cnt_la[al][i] = 0; w_la[al][i] = 1; unc_add(2, al, i, &unc_pos_la[al][i]);
            cnt_lb[al][i] = 0; w_lb[al][i] = 1; unc_add(3, al, i, &unc_pos_lb[al][i]);
        }
    }
    for (int r = 0; r < M; r++) add_row_counts(&rows[r]);
}

/* Compute weighted delta if row r changes to (nc, nd, na, nb) */
static inline int eval_change_a(int r, int na) {
    int oa = rows[r].a;
    if (na == oa) return 100000000;
    int delta = 0;
    int oab = oa * Q + rows[r].b, nab = na * Q + rows[r].b;
    if (cnt_ab[oab] == 1) delta += w_ab[oab];
    if (cnt_ab[nab] == 0) delta -= w_ab[nab];
    int c = rows[r].c, d = rows[r].d;
    for (int al = 0; al < Q; al++) {
        int u = ADD[c][MUL[al][d]];
        int oia = u * Q + oa, nia = u * Q + na;
        if (cnt_la[al][oia] == 1) delta += w_la[al][oia];
        if (cnt_la[al][nia] == 0) delta -= w_la[al][nia];
    }
    return delta;
}

static inline int eval_change_b(int r, int nb) {
    int ob = rows[r].b;
    if (nb == ob) return 100000000;
    int delta = 0;
    int oab = rows[r].a * Q + ob, nab = rows[r].a * Q + nb;
    if (cnt_ab[oab] == 1) delta += w_ab[oab];
    if (cnt_ab[nab] == 0) delta -= w_ab[nab];
    int c = rows[r].c, d = rows[r].d;
    for (int al = 0; al < Q; al++) {
        int u = ADD[c][MUL[al][d]];
        int oib = u * Q + ob, nib = u * Q + nb;
        if (cnt_lb[al][oib] == 1) delta += w_lb[al][oib];
        if (cnt_lb[al][nib] == 0) delta -= w_lb[al][nib];
    }
    return delta;
}

static inline int eval_change_cd(int r, int nc, int nd) {
    int oc = rows[r].c, od = rows[r].d;
    if (nc == oc && nd == od) return 100000000;
    int delta = 0;
    int ocd = oc * Q + od, ncd = nc * Q + nd;
    if (cnt_cd[ocd] == 1) delta += w_cd[ocd];
    if (cnt_cd[ncd] == 0) delta -= w_cd[ncd];
    int a = rows[r].a, b = rows[r].b;
    for (int al = 0; al < Q; al++) {
        int ou = ADD[oc][MUL[al][od]];
        int nu = ADD[nc][MUL[al][nd]];
        if (ou != nu) {
            int oia = ou * Q + a, nia = nu * Q + a;
            if (cnt_la[al][oia] == 1) delta += w_la[al][oia];
            if (cnt_la[al][nia] == 0) delta -= w_la[al][nia];
            int oib = ou * Q + b, nib = nu * Q + b;
            if (cnt_lb[al][oib] == 1) delta += w_lb[al][oib];
            if (cnt_lb[al][nib] == 0) delta -= w_lb[al][nib];
        }
    }
    return delta;
}

static inline int eval_change_ab(int r, int na, int nb) {
    int oa = rows[r].a, ob = rows[r].b;
    if (na == oa && nb == ob) return 100000000;
    int delta = 0;
    int oab = oa * Q + ob, nab = na * Q + nb;
    if (cnt_ab[oab] == 1) delta += w_ab[oab];
    if (cnt_ab[nab] == 0) delta -= w_ab[nab];
    int c = rows[r].c, d = rows[r].d;
    for (int al = 0; al < Q; al++) {
        int u = ADD[c][MUL[al][d]];
        if (na != oa) {
            int oia = u * Q + oa, nia = u * Q + na;
            if (cnt_la[al][oia] == 1) delta += w_la[al][oia];
            if (cnt_la[al][nia] == 0) delta -= w_la[al][nia];
        }
        if (nb != ob) {
            int oib = u * Q + ob, nib = u * Q + nb;
            if (cnt_lb[al][oib] == 1) delta += w_lb[al][oib];
            if (cnt_lb[al][nib] == 0) delta -= w_lb[al][nib];
        }
    }
    return delta;
}

static void save_rows(const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) return;
    for (int r = 0; r < M; r++)
        fprintf(f, "%d %d %d %d\n", rows[r].c, rows[r].d, rows[r].a, rows[r].b);
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "Usage: %s q m seed max_secs [init_file] [out_file]\n", argv[0]);
        return 1;
    }
    int q = atoi(argv[1]);
    M = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], NULL, 10);
    double max_secs = atof(argv[4]);
    const char *init_file = (argc > 5 && strcmp(argv[5], "-") != 0) ? argv[5] : NULL;
    const char *out_file = (argc > 6) ? argv[6] : NULL;

    init_gf(q);
    rng_state = seed ? seed : 123456789ULL;

    if (init_file) {
        FILE *f = fopen(init_file, "r");
        if (!f) { perror("init_file"); return 1; }
        int cnt = 0;
        Row tmp[MAXM];
        while (cnt < MAXM && fscanf(f, "%d %d %d %d", &tmp[cnt].c, &tmp[cnt].d, &tmp[cnt].a, &tmp[cnt].b) == 4)
            cnt++;
        fclose(f);
        /* Shuffle and take first M (or pad randomly) */
        for (int i = cnt - 1; i > 0; i--) {
            int j = xorshift64() % (i + 1);
            Row t = tmp[i]; tmp[i] = tmp[j]; tmp[j] = t;
        }
        for (int r = 0; r < M; r++) {
            if (r < cnt) rows[r] = tmp[r];
            else {
                rows[r].c = xorshift64() % Q;
                rows[r].d = xorshift64() % Q;
                rows[r].a = xorshift64() % Q;
                rows[r].b = xorshift64() % Q;
            }
        }
    } else {
        /* Start with all Q^2 points (c,d) covered once, rest random */
        int idx = 0;
        for (int c = 0; c < Q && idx < M; c++)
            for (int d = 0; d < Q && idx < M; d++) {
                rows[idx].c = c; rows[idx].d = d;
                rows[idx].a = d; rows[idx].b = (c < d ? c : d);
                idx++;
            }
        for (; idx < M; idx++) {
            rows[idx].c = xorshift64() % Q;
            rows[idx].d = xorshift64() % Q;
            rows[idx].a = xorshift64() % Q;
            rows[idx].b = xorshift64() % Q;
        }
    }

    init_counts();
    int best_unc = n_unc;
    struct timespec ts0, ts1;
    clock_gettime(CLOCK_MONOTONIC, &ts0);

    long long steps = 0;
    int flat_inc = 0;

    while (n_unc > 0) {
        steps++;
        if ((steps & 16383) == 0) {
            clock_gettime(CLOCK_MONOTONIC, &ts1);
            double elapsed = (ts1.tv_sec - ts0.tv_sec) + 1e-9 * (ts1.tv_nsec - ts0.tv_nsec);
            if (elapsed >= max_secs) break;
        }

        /* Pick random uncovered constraint */
        Unc target = unc_list[xorshift64() % n_unc];
        int best_d = 100000000;
        int n_ties = 0;
        int bm_r = -1, bm_kind = 0, bm_v1 = 0, bm_v2 = 0;

        if (target.type == 0) {
            /* Need (tc, td) */
            int tc = target.idx / Q, td = target.idx % Q;
            for (int r = 0; r < M; r++) {
                int d = eval_change_cd(r, tc, td);
                if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 2; bm_v1 = tc; bm_v2 = td; }
                else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 2; bm_v1 = tc; bm_v2 = td; }
            }
        } else if (target.type == 1) {
            /* Need (ta, tb) */
            int ta = target.idx / Q, tb = target.idx % Q;
            for (int r = 0; r < M; r++) {
                int d;
                if (rows[r].a == ta) {
                    d = eval_change_b(r, tb);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 1; bm_v1 = tb; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 1; bm_v1 = tb; }
                } else if (rows[r].b == tb) {
                    d = eval_change_a(r, ta);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 0; bm_v1 = ta; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 0; bm_v1 = ta; }
                } else {
                    d = eval_change_ab(r, ta, tb);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 3; bm_v1 = ta; bm_v2 = tb; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 3; bm_v1 = ta; bm_v2 = tb; }
                }
            }
        } else if (target.type == 2) {
            /* Need (c + al*d == tu, a == ta) */
            int al = target.al, tu = target.idx / Q, ta = target.idx % Q;
            for (int r = 0; r < M; r++) {
                int u = ADD[rows[r].c][MUL[al][rows[r].d]];
                if (u == tu) {
                    int d = eval_change_a(r, ta);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 0; bm_v1 = ta; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 0; bm_v1 = ta; }
                } else if (rows[r].a == ta) {
                    /* Shift c so c + al*d == tu (keeping d fixed) */
                    int nc = SUB[tu][MUL[al][rows[r].d]];
                    int d = eval_change_cd(r, nc, rows[r].d);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 2; bm_v1 = nc; bm_v2 = rows[r].d; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 2; bm_v1 = nc; bm_v2 = rows[r].d; }
                    /* Also try changing d if al != 0 */
                    if (al != 0) {
                        int nd = MUL[SUB[tu][rows[r].c]][INV[al]];
                        d = eval_change_cd(r, rows[r].c, nd);
                        if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 2; bm_v1 = rows[r].c; bm_v2 = nd; }
                        else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 2; bm_v1 = rows[r].c; bm_v2 = nd; }
                    }
                }
            }
        } else {
            /* Need (c + al*d == tu, b == tb) */
            int al = target.al, tu = target.idx / Q, tb = target.idx % Q;
            for (int r = 0; r < M; r++) {
                int u = ADD[rows[r].c][MUL[al][rows[r].d]];
                if (u == tu) {
                    int d = eval_change_b(r, tb);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 1; bm_v1 = tb; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 1; bm_v1 = tb; }
                } else if (rows[r].b == tb) {
                    int nc = SUB[tu][MUL[al][rows[r].d]];
                    int d = eval_change_cd(r, nc, rows[r].d);
                    if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 2; bm_v1 = nc; bm_v2 = rows[r].d; }
                    else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 2; bm_v1 = nc; bm_v2 = rows[r].d; }
                    if (al != 0) {
                        int nd = MUL[SUB[tu][rows[r].c]][INV[al]];
                        d = eval_change_cd(r, rows[r].c, nd);
                        if (d < best_d) { best_d = d; n_ties = 1; bm_r = r; bm_kind = 2; bm_v1 = rows[r].c; bm_v2 = nd; }
                        else if (d == best_d && (xorshift64() % (++n_ties)) == 0) { bm_r = r; bm_kind = 2; bm_v1 = rows[r].c; bm_v2 = nd; }
                    }
                }
            }
        }

        if (bm_r < 0 || (best_d >= 0 && (xorshift64() % 100) < 15)) {
            /* PAWS weight update on all uncovered constraints */
            for (int i = 0; i < n_unc; i++) {
                Unc u = unc_list[i];
                if (u.type == 0) w_cd[u.idx]++;
                else if (u.type == 1) w_ab[u.idx]++;
                else if (u.type == 2) w_la[u.al][u.idx]++;
                else w_lb[u.al][u.idx]++;
            }
            if (++flat_inc >= 40) {
                flat_inc = 0;
                for (int i = 0; i < Q * Q; i++) {
                    if (w_cd[i] > 1) w_cd[i]--;
                    if (w_ab[i] > 1) w_ab[i]--;
                }
                for (int al = 0; al < Q; al++)
                    for (int i = 0; i < Q * Q; i++) {
                        if (w_la[al][i] > 1) w_la[al][i]--;
                        if (w_lb[al][i] > 1) w_lb[al][i]--;
                    }
            }
            if (bm_r < 0) continue;
        }

        /* Apply move */
        rem_row_counts(&rows[bm_r]);
        if (bm_kind == 0) rows[bm_r].a = bm_v1;
        else if (bm_kind == 1) rows[bm_r].b = bm_v1;
        else if (bm_kind == 2) { rows[bm_r].c = bm_v1; rows[bm_r].d = bm_v2; }
        else { rows[bm_r].a = bm_v1; rows[bm_r].b = bm_v2; }
        add_row_counts(&rows[bm_r]);

        if (n_unc < best_unc) {
            best_unc = n_unc;
            if (best_unc == 0 && out_file) save_rows(out_file);
        }
    }

    clock_gettime(CLOCK_MONOTONIC, &ts1);
    double elapsed = (ts1.tv_sec - ts0.tv_sec) + 1e-9 * (ts1.tv_nsec - ts0.tv_nsec);
    printf("q=%d m=%d seed=%llu best_unc=%d steps=%lld time=%.2fs\n",
           Q, M, (unsigned long long)seed, best_unc, steps, elapsed);
    return best_unc == 0 ? 0 : 1;
}
