#!/usr/bin/env python3
"""gbush_cert - an exact certificate, by theorem, for the generalized Bush families of Shokri, Moura and Stevens.

K. Shokri, L. Moura and B. Stevens, Covering perfect hash families from a generalization of Bush's orthogonal array
construction, arXiv:2612.15106 (2026), Construction 2.4 and Theorem 2.5. Their families are far too wide for
cphfcheck (up to 15,626 columns at strength 5), so instead of checking every t-set this program proves the family
by the theorem: it rebuilds the family from its parameters with its own field arithmetic, checks every hypothesis
exactly, and checks that the rebuilt family is, code for code, the family stored in the table (the same canonical
family_sha256, tools/cphf_cert.py). Nothing is sampled. The theorem and its proof are written out in
tools/cphf/README.md, section "Generalized Bush families (gbush_cert.py)".

The family. q a prime power (q <= 32, the fields of cphfcheck.c, with its polynomials), n >= 1, t >= 2,
g monic irreducible of degree n over GF(q), theta a root of g, so GF(q^n) = GF(q)[x]/(g) with basis 1, theta, ...,
theta^(n-1). For r in GF(q^n) with coordinates a_0..a_(n-1) and alpha in GF(q) let chi_r(alpha) = a_0 + a_1 alpha +
... + a_(n-1) alpha^(n-1). Row alpha has in column r the vector (chi_(r^0)(alpha), chi_(r^1)(alpha), ...,
chi_(r^(t-1))(alpha)) of GF(q)^t; "cphf" adds the column (0, ..., 0, 1), "scphf" does not. Rows: m distinct alpha
with m >= (n-1)(t-1) + 1. Columns r in the order of itertools.product(range(q), repeat=n) on (a_0, ..., a_(n-1)).

The parameters are read from the first line of the family file as programs/gen.py of
submissions/shokri-moura-stevens-2026-12-bush-cphf writes it. That line is only a pointer: the certificate stands
on the rebuilt family having the stored family's family_sha256, never on the comment.

Usage: gbush_cert.py FAMILY [FAMILY_SHA256]
  Exit 0: every check passed (the family is a CPHF by the theorem); 1: a check failed; 2: the file names no
  generalized Bush family or cannot be read. Prints one line per check, then "family_sha256 ..." and "passed".
"""
import hashlib
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cphf_cert  # noqa: E402

KIND = "gbush-cphf-1"
THEOREM = "Shokri, Moura and Stevens, arXiv:2612.15106, Theorem 2.5"
# The field polynomials of tools/cphf/cphfcheck.c (field_setup), as coefficients f_0..f_(e-1) of
# x^e = -(f_0 + f_1 x + ...): the family's codes mean field elements of exactly these fields.
# tools/cphf/tests/test_gbush_cert.py reads cphfcheck.c and checks this table against it.
CPHFCHECK_FIELDS = {(2, 2): (1, 1), (2, 3): (1, 1, 0), (2, 4): (1, 1, 0, 0), (2, 5): (1, 0, 1, 0, 0),
                    (3, 2): (2, 2), (3, 3): (1, 2, 0), (5, 2): (2, 4)}
HEADER = re.compile(r"^# Shokri-Moura-Stevens 2026 \(arXiv 2612\.15106\) Construction 2\.4, (cphf|scphf), "
                    r"t=(\d+) q=(\d+) n=(\d+), g=\[([0-9, ]*)\] \(low->high\), alphas=\[([0-9, ]*)\]\s*$")
MAX_FACTOR_WORK = 10 ** 6            # monic trial divisors tried when checking g irreducible


class GbushError(Exception):
    pass


class Field:
    """GF(q) with q = p^e, elements coded as sum c_i p^i of their coordinates in the basis 1, x, ..., x^(e-1)
    of GF(p)[x]/(f), f from CPHFCHECK_FIELDS. Built here, independently of cphfcheck.c and gen.py."""

    def __init__(self, q):
        p = next((d for d in range(2, q + 1) if q % d == 0), None)
        e, x = 0, 1
        while p and x < q:
            x, e = x * p, e + 1
        if q < 2 or x != q or any(p % d == 0 for d in range(2, p)):
            raise GbushError("q = %d is not a prime power" % q)
        f = () if e == 1 else CPHFCHECK_FIELDS.get((p, e))
        if f is None:
            raise GbushError("GF(%d) is not one of the fields of cphfcheck.c" % q)
        self.q, self.p, self.e = q, p, e

        def vec(a):
            return [(a // p ** i) % p for i in range(e)]

        def code(v):
            return sum(c * p ** i for i, c in enumerate(v))
        self.add = [[code([(u + w) % p for u, w in zip(vec(a), vec(b))]) for b in range(q)] for a in range(q)]
        self.mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                pr = [0] * (2 * e)
                for i, u in enumerate(vec(a)):
                    for j, w in enumerate(vec(b)):
                        pr[i + j] = (pr[i + j] + u * w) % p
                for d in range(2 * e - 2, e - 1, -1):
                    c, pr[d] = pr[d], 0
                    for i in range(e):
                        pr[d - e + i] = (pr[d - e + i] - c * f[i]) % p
                self.mul[a][b] = code(pr[:e])
        self.neg = [self.add[a].index(0) for a in range(q)]

    def axioms(self):
        """every field axiom, exhaustively (q <= 32): a commutative ring with 1 and no zero divisors, finite,
        hence a field"""
        q, A, M = self.q, self.add, self.mul
        R = range(q)
        for a in R:
            if A[a][0] != a or M[a][1] != a or M[a][0] != 0:
                return "identities fail at %d" % a
            for b in R:
                if A[a][b] != A[b][a] or M[a][b] != M[b][a]:
                    return "not commutative at %d, %d" % (a, b)
                if a and b and M[a][b] == 0:
                    return "zero divisors %d, %d" % (a, b)
                for c in R:
                    if A[A[a][b]][c] != A[a][A[b][c]] or M[M[a][b]][c] != M[a][M[b][c]]:
                        return "not associative at %d, %d, %d" % (a, b, c)
                    if M[a][A[b][c]] != A[M[a][b]][M[a][c]]:
                        return "not distributive at %d, %d, %d" % (a, b, c)
            if A[a][self.neg[a]] != 0:
                return "no negative of %d" % a
        return None


def poly_mod(F, a, g):
    """a mod g over F (lists low->high; g monic)"""
    a, n = list(a), len(g) - 1
    for d in range(len(a) - 1, n - 1, -1):
        c = a[d]
        if c:
            for i in range(n + 1):
                a[d - n + i] = F.add[a[d - n + i]][F.neg[F.mul[c][g[i]]]]
    return a[:n]


def poly_mulmod(F, a, b, g):
    pr = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    pr[i + j] = F.add[pr[i + j]][F.mul[x][y]]
    return poly_mod(F, pr, g) if len(pr) >= len(g) else pr + [0] * (len(g) - 1 - len(pr))


def irreducible(F, g):
    """g (monic, degree n) has no monic factor of degree 1..n//2, by trial division by every such polynomial.
    Returns (True/False, detail)."""
    n = len(g) - 1
    work = sum(F.q ** d for d in range(1, n // 2 + 1))
    if work > MAX_FACTOR_WORK:
        raise GbushError("checking g irreducible would try %d divisors, more than %d" % (work, MAX_FACTOR_WORK))
    for d in range(1, n // 2 + 1):
        for tail in itertools.product(range(F.q), repeat=d):
            h = list(tail) + [1]
            if not any(poly_mod(F, g, h)):
                return False, "g has the factor %s (low->high)" % h
    return True, "no monic factor of degree 1 to %d among %d tried" % (n // 2, work)


def build(F, t, n, g, alphas, last_column):
    """the family: rows of integer codes (vector of GF(q)^t in base q, most significant coordinate first)"""
    q = F.q
    apow = []
    for a in alphas:
        L = [1]
        for _ in range(n - 1):
            L.append(F.mul[L[-1]][a])
        apow.append(L)
    rows = [[] for _ in alphas]
    one = [1] + [0] * (n - 1)
    for r in itertools.product(range(q), repeat=n):
        r = list(r)
        pw = [one]
        for _ in range(t - 1):
            pw.append(poly_mulmod(F, pw[-1], r, g))
        for L, row in zip(apow, rows):
            c = 0
            for coeffs in pw:
                s = 0
                for cj, aj in zip(coeffs, L):
                    if cj:
                        s = F.add[s][F.mul[cj][aj]]
                c = c * q + s
            row.append(c)
    if last_column:
        for row in rows:
            row.append(1)
    return rows


def parse_header(path):
    with open(path, "r", encoding="ascii", errors="strict") as f:
        first = f.readline()
    m = HEADER.match(first)
    if not m:
        raise GbushError("the first line does not name a generalized Bush family of programs/gen.py")
    nums = lambda s: [int(x) for x in s.replace(" ", "").split(",") if x]  # noqa: E731
    return dict(kind=m.group(1), t=int(m.group(2)), q=int(m.group(3)), n=int(m.group(4)),
                g=nums(m.group(5)), alphas=nums(m.group(6)))


def certify(path, expected_sha=None):
    """Returns (ok, checks, info). checks: list of (name, passed, detail). Raises GbushError when the file names
    no generalized Bush family."""
    h = parse_header(path)
    t, q, n, g, alphas, kind = h["t"], h["q"], h["n"], h["g"], h["alphas"], h["kind"]
    checks = []

    def add(name, ok, detail):
        checks.append((name, bool(ok), detail))
        return ok
    F = Field(q)
    add("field", F.axioms() is None, "GF(%d) with the polynomial of cphfcheck.c: %s" % (q, F.axioms() or "every axiom holds"))
    add("strength", t >= 2 and n >= 1, "t = %d, n = %d" % (t, n))
    gok = len(g) == n + 1 and g[-1] == 1 and all(0 <= c < q for c in g)
    add("g_shape", gok, "g = %s low->high, monic of degree n = %d over GF(%d)" % (g, n, q))
    if gok:
        irr, det = irreducible(F, g)
        add("g_irreducible", irr, det)
    m_needed = (n - 1) * (t - 1) + 1
    add("rows", len(alphas) == len(set(alphas)) and all(0 <= a < q for a in alphas),
        "%d distinct alpha in GF(%d): %s" % (len(alphas), q, alphas))
    add("enough_rows", len(alphas) >= m_needed, "m = %d, the theorem needs (n-1)(t-1)+1 = %d" % (len(alphas), m_needed))
    add("rows_max", len(alphas) <= cphf_cert.MAX_ROWS, "at most %d rows" % cphf_cert.MAX_ROWS)
    info = dict(kind=kind, t=t, q=q, n=n, g=g, alphas=alphas)
    if all(c[1] for c in checks):
        rows = build(F, t, n, g, alphas, kind == "cphf")
        rebuilt = hashlib.sha256(cphf_cert.canonical_family(rows, q, t)).hexdigest()
        stored, sn, sk, affine = cphf_cert.family_identity(path, q, t)
        info.update(family_sha256=stored, rows=sn, k=sk, affine=affine)
        add("columns", sk == q ** n + (1 if kind == "cphf" else 0),
            "k = %d, the construction gives q^n%s = %d" % (sk, " + 1" if kind == "cphf" else "", q ** n + (kind == "cphf")))
        add("family", rebuilt == stored, "the rebuilt family %s the stored one (family_sha256 %s)"
            % ("is" if rebuilt == stored else "is NOT", rebuilt[:16]))
        if expected_sha is not None:
            add("row", stored == expected_sha, "the stored family_sha256 %s the row's %s"
                % ("equals" if stored == expected_sha else "differs from", expected_sha[:16]))
    return all(c[1] for c in checks), checks, info


def tool_hash():
    return hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:12]


def main(argv):
    if len(argv) not in (1, 2):
        print(__doc__)
        return 2
    try:
        ok, checks, info = certify(argv[0], argv[1] if len(argv) > 1 else None)
    except (GbushError, cphf_cert.CertError, OSError, UnicodeDecodeError) as err:
        print("error: %s" % err)
        return 2
    print("gbush_cert %s, %s, %s" % (tool_hash(), KIND, THEOREM))
    for name, passed, detail in checks:
        print("%s %s: %s" % ("ok  " if passed else "FAIL", name, detail))
    if "family_sha256" in info:
        print("family_sha256 %s" % info["family_sha256"])
    print("passed" if ok else "failed")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
