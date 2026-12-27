#!/usr/bin/env python3
"""product.py - rebuilds CA(423; 2, 728, 12) from two arrays of the ca-tools table.

Usage:  python3 programs/product.py TABLE_ARRAYS_DIR OUT
        (TABLE_ARRAYS_DIR is table/arrays of the ca-tools repository; needs only Python 3)

Construction: Colbourn and Torres-Jimenez 2013, Corollary 4.3 (generalized direct product with disjoint constant
rows). A = CA_144_2_7_12.txt has 9 rows that differ pairwise in every column, B = CA_291_2_104_12.txt has 3 (it has
9; only 3 can be used, because the two sets together take one symbol each and there are 12 symbols). In every column
the symbols of A are renamed so that its 9 rows become the constant rows 0..8, those of B so that its 3 rows become
the constant rows 9..11. All 12 constant rows are removed. The rest is the direct product: each remaining row of A
with every entry repeated 104 times, then each remaining row of B repeated 7 times.
Rows: 144 + 291 - 9 - 3 = 423. Columns: 7 x 104 = 728.

B holds one free cell, written NA (row 289, column 94, counted from 0). It is filled with 0. Any value would do,
since a free cell covers nothing in B.
"""
import os, sys

ROWS_A = [0, 141, 123, 112, 102, 82, 59, 44, 14]     # rows of A that differ pairwise in every column (from 0)
ROWS_B = [2, 131, 111]                               # rows of B that differ pairwise in every column (from 0)
V = 12

def read(p):
    with open(p) as f: return [[0 if x == "NA" else int(x) for x in l.split()] for l in f if l.strip()]

def relabel(M, S, base):
    k = len(M[0]); maps = []
    for j in range(k):
        perm = {}
        for r, s in enumerate(S): perm.setdefault(M[s][j], base + r)
        tgt = set(perm.values()); rs = [x for x in range(V) if x not in perm]; rt = [y for y in range(V) if y not in tgt]
        for x, y in zip(rs, rt): perm[x] = y
        maps.append(perm)
    return [[maps[j][x] for j, x in enumerate(row)] for row in M]

def main(d, out):
    A = read(os.path.join(d, "CA_144_2_7_12.txt")); B = read(os.path.join(d, "CA_291_2_104_12.txt"))
    for M, S in ((A, ROWS_A), (B, ROWS_B)):
        assert all(M[a][j] != M[b][j] for i, a in enumerate(S) for b in S[:i] for j in range(len(M[0]))), "rows do not differ in every column"
    A2 = relabel(A, ROWS_A, 0); B2 = relabel(B, ROWS_B, len(ROWS_A)); k1, k2 = len(A[0]), len(B[0])
    rows = [[a[i] for i in range(k1) for _ in range(k2)] for x, a in enumerate(A2) if x not in set(ROWS_A)]
    rows += [b * k1 for y, b in enumerate(B2) if y not in set(ROWS_B)]
    with open(out, "w") as f: f.write("\n".join(" ".join(map(str, r)) for r in rows) + "\n")
    print(len(rows), "rows,", len(rows[0]), "columns ->", out)

if __name__ == "__main__":
    if len(sys.argv) != 3: print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
