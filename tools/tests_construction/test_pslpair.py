#!/usr/bin/env python3
"""pslpair-1: for the primes q = 3 mod 4 up to 31 the certificate is valid, the rebuilt array passes an exhaustive
check written here (up to q = 23) and has the rows of an independent build and, from q = 11 on, of the array in the
folder of submission psl-pairs-t3-v6-v16-2026-12; the first k columns are valid too. Rejected: q = 1 mod 4, q not
prime, v not (q + 1)/2, k above q + 1, a wrong hash (by sha256 alone), an array with a row missing (psl_symmetry) and
an array that keeps its symmetry without covering (psl_coverage)."""
import hashlib, itertools, json, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import construction_cert as cc


def independent(q):
    """the rows as a set, from 2 x 2 matrices of determinant 1 over GF(q)"""
    inf, inv = q, {x: pow(x, q - 2, q) for x in range(1, q)}
    z = {0: inf, inf: 0, **{x: -inv[x] % q for x in range(1, q)}}
    num, n = {}, 0
    for x in list(range(q)) + [inf]:
        if x not in num:
            num[x] = num[z[x]] = n; n += 1
    rows = {(s,) * (q + 1) for s in range(n)}
    for a, b, c in itertools.product(range(q), repeat=3):
        if a:
            ds = [(1 + b * c) * inv[a] % q]
        elif b * c % q == q - 1:
            ds = range(q)
        else:
            continue
        for d in ds:
            row = []
            for x in range(q):
                m = (c * x + d) % q
                row.append(num[inf] if m == 0 else num[(a * x + b) * inv[m] % q])
            row.append(num[inf] if c == 0 else num[a * inv[c] % q])
            rows.add(tuple(row))
    return rows, n


def covers(rows, v):
    return all(len({(r[a], r[b], r[c]) for r in rows}) == v ** 3 for a, b, c in itertools.combinations(range(len(rows[0])), 3))


def main():
    t0 = time.time(); fails = 0

    def report(ok, what):
        nonlocal fails
        fails += not ok
        print("%s: %s" % (what, "PASS" if ok else "FAIL"))

    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "p.json")

        def run(q, v, N, k, h):
            json.dump({"format": cc.FORMAT, "construction": "pslpair-1", "t": 3, "v": v, "q": q,
                       "expected": {"N": N, "k": k, "array_sha256": h}}, open(path, "w"))
            out = os.path.join(d, "a.txt")
            r = cc.run(path, out)
            return r, [tuple(map(int, x.split())) for x in open(out)] if r["sha256"] else None

        def names(r):
            return sorted({f[0] for f in r["failures"]})

        good = {}
        for q in (3, 7, 11, 19, 23, 31):
            want, v = independent(q)
            N = q * (q * q - 1) // 4 + v
            r, A = run(q, v, N, q + 1, "0" * 64)
            only_hash = names(r) == ["sha256"]
            r, A = run(q, v, N, q + 1, r["sha256"])
            good[q] = r["sha256"]
            ok = only_hash and r["ok"] and len(A) == N and set(A) == want and len(want) == N and (q > 23 or covers(A, v))
            f = os.path.join(REPO, "submissions", "psl-pairs-t3-v6-v16-2026-12", "CA_%d_3_%d_%d.txt" % (N, q + 1, v))
            if q >= 11:
                ok = ok and set(tuple(map(int, x.split())) for x in open(f)) == want
            report(ok, "q = %d: CA(%d; 3, %d, %d) valid, the rows of an independent build, covering" % (q, N, q + 1, v))
        r, A = run(11, 6, 336, 9, "0" * 64)
        r, A = run(11, 6, 336, 9, r["sha256"])
        report(r["ok"] and len(A[0]) == 9 and covers(A, 6), "the first 9 of 12 columns")
        for q, v, k, why in ((13, 7, 14, "q = 1 mod 4"), (15, 8, 16, "q not prime"), (11, 5, 12, "v not (q + 1)/2"), (11, 6, 13, "k above q + 1")):
            r, A = run(q, v, 336, k, "0" * 64)
            report(not r["ok"] and "psl_params" in names(r), "%s rejected by psl_params" % why)
        real = cc.pslpair_rows
        try:
            cc.pslpair_rows = lambda c: real(c)[:-1]
            r, A = run(11, 6, 335, 12, "0" * 64)
            report("psl_symmetry" in names(r), "a missing row rejected by psl_symmetry")
            cc.pslpair_rows = lambda c: real(c)[c["v"]:]              # without the constant rows: symmetric, not covering
            r, A = run(11, 6, 330, 12, "0" * 64)
            report("psl_symmetry" not in names(r) and "psl_coverage" in names(r) and not covers(A, 6),
                   "a symmetric array that does not cover rejected by psl_coverage")
        finally:
            cc.pslpair_rows = real
    print("%d failure(s), %.0f s" % (fails, time.time() - t0))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
