// build.c: writes CA(66; 3, 1936, 2) from the classes found by search.c, and tests every step.
//
// 1. Words. For every class (c2, c3, c4) of the classes file and every c0, c1 in 0..10 the word is
//    (label, h(a1), ..., h(a5)), h = c0 + c1 X + c2 X^2 + c3 X^3 + c4 X^4 over GF(11). The label is 0 for the
//    classes marked K and 1, 2, ... in file order for the classes marked V. Order of the words: classes in file
//    order, then c0, then c1.
// 2. Test of the words, by plain loops: the words are distinct, and no word agrees, coordinate by coordinate,
//    with one of two other words in each coordinate (the 2-frameproof property).
// 3. The block. P is the 11 x 11 matrix with P[i][a] = 1 when i - a is a nonzero square mod 11 and 0 otherwise.
//    Tested here: every three distinct columns of P show the six non-constant triples and 000, and every two
//    distinct columns show 00, 01, 10 and 11.
// 4. The array. One column for each word w. Rows 11 j + i for i = 0..10 hold column w_j of P for the coordinates
//    j = 0, 1, 2 and column w_j of the complement of P for j = 3, 4, 5. Written as 66 lines of 1936 symbols.
// 5. Test of the array: every three columns show all 8 triples (bit masks, all 1,207,512,240 sets of three columns).
// The program stops with exit code 1 if a test fails. No random numbers, no time limit.
//
// usage: build classesfile arrayfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
#define Q 11
#define L 6
#define MAXM 4000
static int W[MAXM][L], M;
static int P[Q][Q];

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: build classesfile arrayfile\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { fprintf(stderr, "cannot read %s\n", argv[1]); return 2; }
    int q, A[5];
    if (fscanf(f, "%d %d %d %d %d %d", &q, &A[0], &A[1], &A[2], &A[3], &A[4]) != 6 || q != Q) { fprintf(stderr, "bad classes file\n"); return 2; }
    char kind[8]; int z2, z3, z4, lab = 0, nK = 0, nV = 0;
    M = 0;
    while (fscanf(f, "%7s %d %d %d", kind, &z2, &z3, &z4) == 4) {
        int label;
        if (kind[0] == 'K') { label = 0; nK++; } else { lab++; label = lab; nV++; }
        if (label >= Q || M + Q * Q > MAXM) { fprintf(stderr, "too many classes\n"); return 2; }
        for (int c0 = 0; c0 < Q; c0++) for (int c1 = 0; c1 < Q; c1++) {
            W[M][0] = label;
            for (int j = 0; j < 5; j++) {
                int a = A[j], a2 = (a * a) % Q, a3 = (a2 * a) % Q, a4 = (a3 * a) % Q;
                W[M][1 + j] = (c0 + c1 * a + z2 * a2 + z3 * a3 + z4 * a4) % Q;
            }
            M++;
        }
    }
    fclose(f);
    printf("build: classes with label 0: %d, classes with own labels: %d, words: %d\n", nK, nV, M);

    // 2. the words
    long long framed = 0, repeated = 0; int full = (1 << L) - 1;
    static unsigned char mk[MAXM];
    for (int w = 0; w < M; w++) {
        for (int x = 0; x < M; x++) { int m = 0; for (int j = 0; j < L; j++) if (W[x][j] == W[w][j]) m |= 1 << j; mk[x] = m; }
        int bad = 0;
        for (int x = 0; x < M && !bad; x++) if (x != w) {
            if (mk[x] == full) { repeated++; bad = 1; break; }
            for (int y = x + 1; y < M; y++) if (y != w && (mk[x] | mk[y]) == full) { bad = 1; break; }
        }
        framed += bad;
    }
    printf("build: words equal to another word: %lld, words that agree with one of two others in every coordinate: %lld\n", repeated, framed);

    // 3. the block
    int sq[Q] = {0}; for (int x = 1; x < Q; x++) sq[(x * x) % Q] = 1;
    for (int i = 0; i < Q; i++) for (int a = 0; a < Q; a++) P[i][a] = sq[((i - a) % Q + Q) % Q];
    int blockbad = 0;
    for (int a = 0; a < Q; a++) for (int b = a + 1; b < Q; b++) {
        int seen2[4] = {0};
        for (int i = 0; i < Q; i++) seen2[2 * P[i][a] + P[i][b]] = 1;
        if (!seen2[0] || !seen2[1] || !seen2[2] || !seen2[3]) blockbad++;
        for (int c = b + 1; c < Q; c++) {
            int seen3[8] = {0};
            for (int i = 0; i < Q; i++) seen3[4 * P[i][a] + 2 * P[i][b] + P[i][c]] = 1;
            for (int p = 0; p < 7; p++) if (!seen3[p]) blockbad++;        // 000 and the six non-constant triples
        }
    }
    printf("build: block P, column pairs or triples missing a required pattern: %d\n", blockbad);

    // 4. the array
    int N = Q * L;
    static u128 col[MAXM];
    for (int w = 0; w < M; w++) {
        u128 v = 0;
        for (int j = 0; j < L; j++) for (int i = 0; i < Q; i++) {
            int bit = P[i][W[w][j]] ^ (j >= 3 ? 1 : 0);
            if (bit) v |= ((u128)1) << (Q * j + i);
        }
        col[w] = v;
    }
    f = fopen(argv[2], "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", argv[2]); return 2; }
    for (int r = 0; r < N; r++) for (int w = 0; w < M; w++) fprintf(f, "%d%s", (int)((col[w] >> r) & 1), w + 1 < M ? " " : "\n");
    fclose(f);
    printf("build: array written, %d rows, %d columns\n", N, M);

    // 5. strength 3, all sets of three columns
    u128 all = (((u128)1) << N) - 1;
    long long triples = 0, badt = 0;
    for (int a = 0; a < M; a++) for (int b = a + 1; b < M; b++) {
        u128 m[4] = { col[a] & col[b], col[a] & ~col[b] & all, ~col[a] & col[b] & all, ~col[a] & ~col[b] & all };
        for (int c = b + 1; c < M; c++) {
            u128 x = col[c], nx = ~col[c] & all; int ok = 1;
            for (int t = 0; t < 4; t++) if (!(m[t] & x) || !(m[t] & nx)) { ok = 0; break; }
            triples++; badt += !ok;
        }
    }
    printf("build: sets of three columns: %lld, sets missing a triple: %lld\n", triples, badt);
    if (repeated || framed || blockbad || badt) { printf("build: FAILED\n"); return 1; }
    printf("build: all tests passed\n");
    return 0;
}
