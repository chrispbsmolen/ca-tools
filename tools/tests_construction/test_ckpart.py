#!/usr/bin/env python3
"""ckpart-1 (partial doubling at strength 3), on a small table that the test writes itself: for v = 2 to 9, with one
column, some and all of the columns doubled, and with only some of A's columns used, the certificate is valid, the array
has the rows of an independent build written here, and an exhaustive check written here finds every triple covered. The
same with A expanded from a hash family, checked by ca_verify. Rejected: a wrong hash or N, A of strength 2, a B with too
few columns, a B over other symbols, d above h or 0, h above A's columns, a hash that is no row of the table, a retracted
row, an unknown key, a hash family that is not the listed file, the same with its line in the list changed to fit, and one
whose rule leaves rows out (pairs)."""
import csv, hashlib, itertools, json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import construction_cert as cc
FAMILY = os.path.join(REPO, "submissions", "canli-2026-11-cphf-full", "families", "CA_605_3_247_5.txt")
FAMILY_K, FAMILY_V, FAMILY_N = 247, 5, 605           # the affine expansion of this CPHF(5; 247, 5, 3)
COLS = ["t", "v", "k", "N", "tier", "source_detail", "verify_stamp", "array_sha256", "family_sha256"]


def oa(t, v):
    """an orthogonal array of index one and strength t: polynomials over GF(v) for a prime v above t, with v + 1 columns
    (Bush 1952), otherwise every t-tuple followed by its sum mod v"""
    tup = itertools.product(range(v), repeat=t)
    if v > t and all(v % p for p in range(2, v)):
        return [tuple(sum(c * x ** i for i, c in enumerate(r)) % v for x in range(v)) + (r[-1],) for r in tup]
    return [r + (sum(r) % v,) for r in tup]


def build(A, B, v, h, d):
    """the rows by the definition, entry by entry"""
    out = [tuple(r[c] if c < h else r[c - h] for c in range(h + d)) for r in A]
    for s in range(1, v):
        for b in B:
            out.append(tuple(b[c] if c < d else b[d] if c < h else (b[c - h] + s) % v for c in range(h + d)))
    return out


def covers(rows, v):
    cols = list(zip(*rows))
    return all(len(set(zip(*t))) == v ** 3 for t in itertools.combinations(cols, 3))


def text(rows):
    return "".join(" ".join(map(str, r)) + "\n" for r in rows)


def sha(s):
    return hashlib.sha256(s if isinstance(s, bytes) else s.encode()).hexdigest()


def write_csv(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, head, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time(); fails = 0

    def check(name, ok):
        nonlocal fails
        fails += not ok
        print("%s: %s" % (name, "PASS" if ok else "FAIL"), flush=True)

    with tempfile.TemporaryDirectory() as T:
        td = os.path.join(T, "small")
        os.makedirs(os.path.join(td, "arrays")); os.makedirs(os.path.join(td, "certificates"))
        rows, man, arr = [], [], {}
        for v in range(2, 10):
            for t in (2, 3):
                M = oa(t, v)
                s, f = sha(text(M)), "CA_%d_%d_%d_%d.txt" % (len(M), t, len(M[0]), v)
                open(os.path.join(td, "arrays", f), "w").write(text(M))
                rows.append(dict(t=t, v=v, k=len(M[0]), N=len(M), tier="VERIFIED", array_sha256=s, verify_stamp="test"))
                man.append(dict(file=f, sha256=s))
                arr[t, v] = (M, s)
        # the hash family and the array it expands to
        cph, exe, a, out = (os.path.join(T, x) for x in ("cphfcheck", "ca_verify", "A.txt", "CA.txt"))
        subprocess.run(["cc", "-O3", "-o", cph, os.path.join(REPO, "tools", "cphf", "cphfcheck.c"), "-lm"], check=True)
        subprocess.run(["cc", "-O3", "-pthread", "-o", exe, os.path.join(REPO, "ca_verify.c")], check=True)
        subprocess.run([cph, FAMILY, "3", str(FAMILY_V), "expand", a, "affine"], check=True, stdout=subprocess.DEVNULL)
        fam = open(FAMILY, "rb").read()
        F = [tuple(map(int, ln.split())) for ln in open(a)]
        fsha = sha(open(a, "rb").read())
        rows.append(dict(t=3, v=FAMILY_V, k=FAMILY_K, N=FAMILY_N, tier="VERIFIED", array_sha256=fsha, verify_stamp="test"))
        line = dict(file="fam.txt", t=3, v=FAMILY_V, k=FAMILY_K, N=FAMILY_N, sha256=sha(fam), array_sha256=fsha,
                    expansion="smc-1-affine")
        head = ["file", "t", "v", "k", "N", "family", "sha256", "array_sha256", "check", "family_sha256", "expansion"]
        fp, lp = os.path.join(td, "certificates", "fam.txt"), os.path.join(td, "certificates", "CERTIFICATES.csv")

        def family(data=fam, **change):
            open(fp, "wb").write(data)
            write_csv(lp, head, [dict(line, **change)])
        family()
        write_csv(os.path.join(td, "ca_table.csv"), COLS, rows)
        write_csv(os.path.join(td, "MANIFEST.csv"), ["file", "sha256"], man)

        def run(v, h, d, A, B, N, sha=None, write=None, **more):
            """the result for a certificate; without sha the hash the checker computes is put in first"""
            p = os.path.join(T, "c.cert.json")
            for s in ([sha] if sha else ["0" * 64, None]):
                s = s or res["sha256"]
                json.dump(dict({"format": cc.FORMAT, "construction": "ckpart-1", "t": 3, "v": v, "h": h, "d": d,
                                "A": {"table": A}, "B": {"table": B},
                                "expected": {"N": N, "k": h + d, "array_sha256": s}}, **more), open(p, "w"))
                res = cc.run(p, write, table_dir=td)
            return res

        def refused(name, how, *a, **kw):
            """how: the name of the check that fails, or None for a certificate that is malformed"""
            try:
                res = run(*a, **kw)
                check(name, how is not None and not res["ok"] and how in {f[0] for f in res["failures"]})
            except cc.CertError:
                check(name, how is None)

        for v in range(2, 10):
            (A, sA), (B, sB) = arr[3, v], arr[2, v]
            for h in range(3, len(A[0]) + 1):
                for d in range(1, h + 1):
                    if d + (d < h) > len(B[0]):
                        continue
                    want = build(A, B, v, h, d)
                    res = run(v, h, d, sA, sB, len(want), write=out)
                    check("v = %d, %d of %d columns doubled" % (v, d, h),
                          res["ok"] and (res["N"], res["k"]) == (len(want), h + d) and open(out).read() == text(want)
                          and res["sha256"] == sha(text(want)) and covers(want, v))

        (A, sA), (B, sB) = arr[3, 5], arr[2, 5]
        N = len(A) + 4 * len(B)
        ok = run(5, 6, 3, sA, sB, N)
        check("the certificate the next ones are changed from is valid", ok["ok"])
        good = ok["sha256"]
        refused("a wrong hash", "sha256", 5, 6, 3, sA, sB, N, sha="1" * 64)
        refused("a wrong N", "N", 5, 6, 3, sA, sB, N + 1, sha=good)
        refused("A of strength 2", "ingredient_table", 5, 6, 3, sB, sB, 5 * len(B), sha=good)
        refused("a B with too few columns", "ckpart_ingredients", 4, 4, 3, arr[3, 4][1], arr[2, 4][1], 112, sha=good)
        refused("a B over 4 symbols", "ingredient_table", 5, 6, 2, sA, arr[2, 4][1], N, sha=good)
        refused("h above A's columns", "ckpart_ingredients", 5, 7, 3, sA, sB, N, sha=good)
        refused("d above h", None, 5, 6, 7, sA, sB, N, sha=good)
        refused("d = 0", None, 5, 6, 0, sA, sB, N, sha=good)
        refused("A that is no row of the table", None, 5, 6, 3, "a" * 64, sB, N, sha=good)
        refused("an unknown key", None, 5, 6, 3, sA, sB, N, sha=good, extra=1)

        # A from the hash family
        want = build(F, B, 5, FAMILY_K, 3)
        args = (5, FAMILY_K, 3, fsha, sB, len(want))
        res = run(*args, write=out)
        ver = subprocess.run([exe, out, "3", "5"], stdout=subprocess.PIPE, universal_newlines=True).stdout
        check("A expanded from a hash family: valid, the rows of the independent build, VERIFIED by ca_verify",
              res["ok"] and open(out).read() == text(want) and "VERIFIED:" in ver)
        good = res["sha256"]
        res = run(5, 100, 5, fsha, sB, len(want), write=out)
        check("only 100 of its columns used", res["ok"] and open(out).read() == text(build(F, B, 5, 100, 5)))
        src = fam.decode().split("\n")
        i = [j for j, ln in enumerate(src) if ln.strip() and not ln.startswith("#")][-1]
        w = src[i].split(); w[0], w[1] = w[1], w[0]; src[i] = " ".join(w)
        other = "\n".join(src).encode()
        family(other)
        refused("a hash family that is not the listed file", "assembly", *args, sha=good)
        family(other, sha256=sha(other))
        refused("the same with its line in the list changed to fit (the array's own hash stops it)", "assembly", *args, sha=good)
        family(expansion="smc-1-affine+pairs 2")
        refused("a hash family with the pairs rule", None, *args, sha=good)
        family()
        check("the family as it was: valid again", run(*args, sha=good)["ok"])
        write_csv(os.path.join(td, "ca_table.csv"), COLS, rows + [dict(rows[-1], tier="RETRACTED")])
        refused("a hash family whose row is retracted", None, *args, sha=good)
    print("total %d s" % (time.time() - t0))
    print("ALL TESTS PASSED" if not fails else "%d TEST(S) FAILED" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
