#!/usr/bin/env python3
# expand.py: covering array from a Sherwood covering perfect hash family over GF(q), duplicate rows written once.
# usage: python3 expand.py FAMILY t q OUT     (family: n lines of k integers, each a vector in base q, first coordinate first)
# Field elements for q = p^e are the integers sum c_i p^i of their coordinates in the basis 1, x, ..., x^(e-1) of
# GF(p)[x]/(f), f the Conway polynomial. Prime q: the residues.
import sys, itertools
fam, t, q, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
p = next(a for a in range(2, q + 1) if q % a == 0); e = 0; x = q
while x % p == 0: x //= p; e += 1
assert x == 1, "q must be a prime power"
F = {(2,2):[1,1],(2,3):[1,1,0],(2,4):[1,1,0,0],(2,5):[1,0,1,0,0],(3,2):[2,2],(3,3):[1,2,0],(5,2):[2,4]}
f = F[(p, e)] if e > 1 else None
def dg(a): return [(a // p**i) % p for i in range(e)]
def num(c): return sum(ci * p**i for i, ci in enumerate(c))
def add(a, b): return num([(x + y) % p for x, y in zip(dg(a), dg(b))])
def mul(a, b):
    A, B = dg(a), dg(b); C = [0] * (2 * e)
    for i in range(e):
        for j in range(e): C[i + j] = (C[i + j] + A[i] * B[j]) % p
    for d in range(2 * e - 2, e - 1, -1):
        c = C[d]
        if c:
            C[d] = 0
            for i in range(e): C[d - e + i] = (C[d - e + i] - c * f[i]) % p
    return num(C[:e])
AD = [[add(a, b) for b in range(q)] for a in range(q)]; ML = [[mul(a, b) for b in range(q)] for a in range(q)]
def vec(z):
    d = []
    for _ in range(t): d.append(z % q); z //= q
    return d[::-1]
rows = set()
for line in open(fam):
    if not line.strip() or line.startswith('#'): continue
    V = [vec(int(x)) for x in line.split()]
    for u in itertools.product(range(q), repeat=t):
        r = []
        for v in V:
            s = 0
            for a, b in zip(u, v): s = AD[s][ML[a][b]]
            r.append(s)
        rows.add(tuple(r))
rows = sorted(rows)
open(out, 'w').write('\n'.join(' '.join(map(str, r)) for r in rows) + '\n')
print(len(rows), 'rows', len(rows[0]), 'columns')
