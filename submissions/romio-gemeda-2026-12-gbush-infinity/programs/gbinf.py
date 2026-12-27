"""Generalised Bush CPHF (Shokri, Moura and Stevens, arXiv:2612.15106, Construction 2.2) with an extra
row at the point at infinity, plus an exhaustive CPHF checker for small cases.

Columns: r in F_{q^n} (as coefficient vectors over F_q in the basis 1, theta, ..., theta^(n-1)), plus the
special column e_t.  Row alpha in F_q: c_alpha(r) = (chi_{r^i}(alpha))_{i<t}.  Row infinity:
c_inf(r) = (1, top coefficient of chi_{r^i} for i = 1..t-1).  CPHF: every t columns are linearly
independent in at least one row.
"""
import itertools, sys


class GF:
    """F_q, q = p^e, elements 0..q-1 as base-p digit vectors of a polynomial modulo an irreducible m."""
    IRRED = {4: [1, 1, 1], 8: [1, 1, 0, 1], 9: [2, 2, 1], 16: [1, 1, 0, 0, 1], 25: [2, 4, 1], 27: [1, 2, 0, 1]}
    # m(x) given low degree first: 4: x^2+x+1; 8: x^3+x+1; 9: x^2+2x+2 ... (primitive polys over F_p)

    def __init__(self, q):
        self.q = q
        p = next(d for d in range(2, q + 1) if q % d == 0)
        e = 0; x = q
        while x > 1: x //= p; e += 1
        self.p, self.e = p, e
        def topoly(a): return [(a // p ** i) % p for i in range(e)]
        def frompoly(c): return sum(ci * p ** i for i, ci in enumerate(c))
        m = self.IRRED.get(q) if e > 1 else None
        self.add = [[frompoly([(x + y) % p for x, y in zip(topoly(a), topoly(b))]) for b in range(q)] for a in range(q)]
        def pmul(a, b):
            A, B = topoly(a), topoly(b); r = [0] * (2 * e - 1)
            for i, x in enumerate(A):
                for j, y in enumerate(B): r[i + j] = (r[i + j] + x * y) % p
            for d in range(2 * e - 2, e - 1, -1):  # reduce by monic m of degree e
                c = r[d]
                if c:
                    for k in range(e + 1): r[d - e + k] = (r[d - e + k] - c * m[k]) % p
            return frompoly(r[:e])
        self.mul = [[(a * b) % p if e == 1 else pmul(a, b) for b in range(q)] for a in range(q)]
        self.neg = [next(b for b in range(q) if self.add[a][b] == 0) for a in range(q)]
        self.inv = [None] + [next(b for b in range(q) if self.mul[a][b] == 1) for a in range(1, q)]

    def rank(self, rows):
        M = [list(r) for r in rows]; R = 0; ncol = len(M[0])
        for c in range(ncol):
            piv = next((i for i in range(R, len(M)) if M[i][c]), None)
            if piv is None: continue
            M[R], M[piv] = M[piv], M[R]
            iv = self.inv[M[R][c]]; M[R] = [self.mul[iv][x] for x in M[R]]
            for i in range(len(M)):
                if i != R and M[i][c]:
                    f = M[i][c]; M[i] = [self.add[x][self.neg[self.mul[f][y]]] for x, y in zip(M[i], M[R])]
            R += 1
        return R


def find_irreducible(F, n):
    """A monic irreducible polynomial of degree n over F (low degree first), by trial."""
    q = F.q
    def polymod_has_root_free(f):
        # irreducible iff no factor of degree <= n/2: test by checking gcd-free brute force on small n
        return True
    for coeffs in itertools.product(range(q), repeat=n):
        f = list(coeffs) + [1]
        if f[0] == 0: continue
        if is_irreducible(F, f): return f
    raise ValueError


def polymulmod(F, a, b, f):
    n = len(f) - 1; r = [0] * (2 * n - 1)
    for i, x in enumerate(a):
        if not x: continue
        for j, y in enumerate(b):
            if y: r[i + j] = F.add[r[i + j]][F.mul[x][y]]
    for d in range(2 * n - 2, n - 1, -1):
        c = r[d]
        if c:
            for k in range(n + 1): r[d - n + k] = F.add[r[d - n + k]][F.neg[F.mul[c][f[k]]]]
    return r[:n]


def is_irreducible(F, f):
    """f monic of degree n: irreducible iff x^(q^k) - x is coprime to f for k <= n/2 (brute force via powers)."""
    n = len(f) - 1
    # brute force: f has no monic factor of degree d <= n//2
    for d in range(1, n // 2 + 1):
        for coeffs in itertools.product(range(F.q), repeat=d):
            g = list(coeffs) + [1]
            if poly_divides(F, g, f): return False
    return True


def poly_divides(F, g, f):
    r = list(f); dg = len(g) - 1
    for d in range(len(r) - 1, dg - 1, -1):
        c = r[d]
        if c:
            for k in range(dg + 1): r[d - dg + k] = F.add[r[d - dg + k]][F.neg[F.mul[c][g[k]]]]
    return not any(r[:dg])


def build(q, n, t, with_inf=True, special=True, alphas=None):
    F = GF(q); f = find_irreducible(F, n) if n > 1 else [0, 1]
    elems = list(itertools.product(range(q), repeat=n))  # r = sum a_j theta^j
    def evalpoly(c, a):
        s = 0; pw = 1
        for x in c: s = F.add[s][F.mul[x][pw]]; pw = F.mul[pw][a]
        return s
    alphas = list(range(q)) if alphas is None else alphas
    rows = []
    powers = []
    for r in elems:
        r = list(r); pw = [1] + [0] * (n - 1); ps = []
        for i in range(t):
            ps.append(pw[:]); pw = polymulmod(F, pw, r, f) if n > 1 else [F.mul[pw[0]][r[0]]]
        powers.append(ps)
    for a in alphas:
        row = [tuple(evalpoly(ps[i], a) for i in range(t)) for ps in powers]
        if special: row.append(tuple([0] * (t - 1) + [1]))
        rows.append(row)
    if with_inf:
        row = [tuple([1] + [ps[i][n - 1] for i in range(1, t)]) for ps in powers]
        if special: row.append(tuple([0] * (t - 1) + [1]))
        rows.append(row)
    return F, f, rows


def check(F, rows, t):
    k = len(rows[0]); bad = 0
    for S in itertools.combinations(range(k), t):
        if not any(F.rank([row[j] for j in S]) == t for row in rows):
            bad += 1
            if bad <= 3: print('   uncovered column set', S)
    return bad


if __name__ == '__main__':
    for q, n, t in [(4, 3, 3), (3, 2, 4), (4, 2, 5), (5, 2, 6), (2, 2, 3)]:
        d = (n - 1) * (t - 1)
        F, f, rows = build(q, n, t)
        k = len(rows[0])
        bad = check(F, rows, t)
        # control 1: drop the infinity row -> should fail (only q = d finite points)
        F2, _, rows2 = build(q, n, t, with_inf=False)
        bad2 = check(F2, rows2, t)
        print(f"q={q} n={n} t={t}: d={d}, rows={len(rows)} (q finite + infinity), k={k}: uncovered sets {bad};"
              f" without the infinity row: {bad2} uncovered", flush=True)
