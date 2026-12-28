#!/usr/bin/env python3
"""rebuild.py - rebuilds three covering arrays from arrays of the ca-tools table. Needs only Python 3.

  python3 programs/rebuild.py ca384  TABLE_ARRAYS_DIR OUT      CA(384; 4, 7, 4)
  python3 programs/rebuild.py ca1984 CA_7936_6_12_4.txt OUT    CA(1984; 5, 11, 4)   (the strength 6 array is made first, see HOW.md)
  python3 programs/rebuild.py ca102  TABLE_ARRAYS_DIR OUT      CA(102; 3, 54, 3)

TABLE_ARRAYS_DIR is table/arrays of the ca-tools repository. Nothing is random.
"""
import os, sys

def read(p):
    with open(p) as f: return [list(map(int, l.split())) for l in f if l.strip()]

def write(p, X):
    with open(p, "w") as f: f.write("\n".join(" ".join(map(str, r)) for r in X) + "\n")
    print(len(X), "rows,", len(X[0]), "columns ->", p)

def cut(A, k): return [r[:k] for r in A]

def derive(A, v):
    """CA(N; t+1, k+1, v) -> CA(<= N/v; t, k, v): the rows holding the rarest symbol of one column, that column removed
    (Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, inequality (7))."""
    best = None
    for c in range(len(A[0])):
        for s in range(v):
            n = sum(1 for r in A if r[c] == s)
            if best is None or n < best[0]: best = (n, c, s)
    _, c, s = best
    return [r[:c] + r[c + 1:] for r in A if r[c] == s]

def cmtw34(A, B, q):
    """Colbourn, Martirosyan, Tran Van Trung and Walker 2006, Theorem 3.4, q prime: CA(N; 3, h, q), CA(M; 2, h, q) ->
    CA(N + (q-1)M + q^3 - q^2; 3, q h, q). Columns (i, g), i < h, g in GF(q). Rows: A copied into every block g;
    for lambda != 0, B + lambda g in column (i, g); for a != 0, b, c: a g^2 + b g + c in every column (i, g)."""
    h = len(A[0])
    out = [[r[i] for g in range(q) for i in range(h)] for r in A]
    for lam in range(1, q):
        for r in B: out.append([(r[i] + lam * g) % q for g in range(q) for i in range(h)])
    for a in range(1, q):
        for b in range(q):
            for c in range(q):
                out.append([(a * g * g + b * g + c) % q for g in range(q) for i in range(h)])
    return out

def main(a):
    if len(a) >= 3 and a[0] == "ca102":
        write(a[2], cmtw34(read(os.path.join(a[1], "CA_54_3_18_3.txt")), cut(read(os.path.join(a[1], "CA_15_2_20_3_fd13075b.txt")), 18), 3))
    elif len(a) >= 3 and a[0] == "ca384":
        write(a[2], derive(read(os.path.join(a[1], "CA_1536_5_8_4.txt")), 4))
    elif len(a) >= 3 and a[0] == "ca1984":
        write(a[2], derive(read(a[1]), 4))
    else: print(__doc__); sys.exit(1)

if __name__ == "__main__": main(sys.argv[1:])
