#!/usr/bin/env python3
"""ckpart-1 (partial doubling at strength 3): on stored arrays of the table for v = 2 to 9, with one column, some and all
of the columns doubled, and with only some of A's columns used, the certificate is valid, the array has the rows of an
independent build written here, and an exhaustive check written here finds every triple covered. The same with A expanded
from a hash family of table/certificates, checked by ca_verify. Rejected: a wrong hash, A of strength 2, a B with too
few columns, a B over other symbols, d above h, h above A's columns, a hash that is no row of the table, an unknown key,
a hash family that is not the listed file, and one whose rule leaves rows out (pairs)."""
import csv, gzip, hashlib, itertools, json, os, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools")); sys.path.insert(0, os.path.join(REPO, "table"))
import construction_cert as cc
from ca_table import counted
TD = os.path.join(REPO, "table")


def build(A, B, v, h, d):
    """the rows by the definition, entry by entry"""
    A = [r[:h] for r in A]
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


def main():
    t0 = time.time(); fails = 0

    def check(name, ok):
        nonlocal fails
        fails += not ok
        print("%s: %s" % (name, "PASS" if ok else "FAIL"), flush=True)
    with open(os.path.join(TD, "ca_table.csv"), newline="", encoding="utf-8") as f:
        rows = [r for r in counted(list(csv.DictReader(f))) if r["tier"] == "VERIFIED"]
    with open(os.path.join(TD, "MANIFEST.csv"), newline="", encoding="utf-8") as f:
        man = {m["sha256"]: m["file"] for m in csv.DictReader(f)}
    has = {}
    for r in rows:
        if r["array_sha256"] in man:
            has.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"]), r["array_sha256"]))

    def read(sha):
        p = os.path.join(TD, "arrays", man[sha])
        with (gzip.open if p.endswith(".gz") else open)(p, "rt") as f:
            return [tuple(map(int, ln.split())) for ln in f]

    def pair(v, k):
        return min((x for x in has[2, v] if x[0] >= k), key=lambda x: (x[1], x[0], x[2]))

    with tempfile.TemporaryDirectory() as T:
        def run(v, h, d, A, B, N, sha=None, write=None, td=None, **more):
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
                got = {f[0] for f in res["failures"]}
                check(name, how is not None and not res["ok"] and how in got)
            except cc.CertError:
                check(name, how is None)

        out = os.path.join(T, "CA.txt")
        for v in range(2, 10):
            if v == 6:
                small = [x for x in has[3, v] if x[0] <= 12]
            else:
                small = [x for x in has[3, v] if 5 <= x[0] <= 14]
            k, NA, A = min(small)
            rA = read(A)
            for h, d in sorted({(k, 1), (k, k // 2), (k, k - 1), (k, k), (k - 1, 2), (4, 4)}):
                kb, NB, B = pair(v, d + (d < h))
                want = build(rA, read(B), v, h, d)
                res = run(v, h, d, A, B, NA + (v - 1) * NB, write=out)
                ok = (res["ok"] and (res["N"], res["k"]) == (len(want), h + d) and open(out).read() == text(want)
                      and res["sha256"] == hashlib.sha256(text(want).encode()).hexdigest() and covers(want, v))
                check("v = %d, %d of %d columns of CA(%d; 3, %d, %d) doubled" % (v, d, h, NA, k, v), ok)
        # rejections, on v = 3
        v = 3
        k, NA, A = min(x for x in has[3, 3] if x[0] >= 6)
        kb, NB, B = pair(3, 4)
        N = NA + 2 * NB
        good = run(v, k, 3, A, B, N)
        check("the certificate the next ones are changed from is valid", good["ok"])
        refused("a wrong hash", "sha256", v, k, 3, A, B, N, sha="1" * 64)
        refused("a wrong N", "N", v, k, 3, A, B, N + 1, sha=good["sha256"])
        k2, N2, A2 = min(x for x in has[2, 3] if x[0] >= k)
        refused("A of strength 2", "ingredient_table", v, k, 3, A2, B, N2 + 2 * NB, sha=good["sha256"])
        few = max((x for x in has[2, 3] if x[0] < k), key=lambda x: x[0])
        refused("a B with too few columns", "ckpart_ingredients", v, k, k - 1 if few[0] < k else k, A, few[2],
                NA + 2 * few[1], sha=good["sha256"])
        refused("a B over 4 symbols", "ingredient_table", v, k, 3, A, pair(4, 4)[2], N, sha=good["sha256"])
        refused("h above A's columns", "ckpart_ingredients", v, k + 1, 3, A, B, N, sha=good["sha256"])
        refused("d above h", None, v, k, k + 1, A, B, N, sha=good["sha256"])
        refused("d = 0", None, v, k, 0, A, B, N, sha=good["sha256"])
        refused("A that is no row of the table", None, v, k, 3, "a" * 64, B, N, sha=good["sha256"])
        refused("an unknown key", None, v, k, 3, A, B, N, sha=good["sha256"], extra=1)
        # A from a hash family
        with open(os.path.join(TD, "certificates", "CERTIFICATES.csv"), newline="", encoding="utf-8") as f:
            fam = [m for m in csv.DictReader(f) if m["t"] == "3" and os.path.exists(os.path.join(TD, "certificates", m["file"]))
                   and m["array_sha256"] not in man]
        live = {r["array_sha256"] for r in rows}
        size = lambda m: int(m["k"]) * int(m["N"])
        m = min((m for m in fam if m["expansion"] == "smc-1-affine" and m["array_sha256"] in live), key=size)
        v, k, NA, d = int(m["v"]), int(m["k"]), int(m["N"]), 3
        kb, NB, B = pair(v, d + 1)
        res = run(v, k, d, m["array_sha256"], B, NA + (v - 1) * NB, write=out)
        exe, cph, a = os.path.join(T, "ca_verify"), os.path.join(T, "cphfcheck"), os.path.join(T, "A.txt")
        subprocess.run(["cc", "-O3", "-pthread", "-o", exe, os.path.join(REPO, "ca_verify.c")], check=True)
        subprocess.run(["cc", "-O3", "-o", cph, os.path.join(REPO, "tools", "cphf", "cphfcheck.c"), "-lm"], check=True)
        subprocess.run([cph, os.path.join(TD, "certificates", m["file"]), "3", str(v), "expand", a, "affine"], check=True,
                       stdout=subprocess.DEVNULL)
        rA = [tuple(map(int, ln.split())) for ln in open(a)]
        ver = subprocess.run([exe, out, "3", str(v)], stdout=subprocess.PIPE, universal_newlines=True).stdout
        check("A expanded from %s: valid, the rows of the independent build, VERIFIED by ca_verify" % m["file"],
              res["ok"] and open(out).read() == text(build(rA, read(B), v, k, d)) and "VERIFIED:" in ver)
        # a copy of the table whose family file is another one
        td = os.path.join(T, "table")
        os.makedirs(os.path.join(td, "certificates")); os.makedirs(os.path.join(td, "arrays"))
        for f in ("ca_table.csv", "MANIFEST.csv", "certificates/CERTIFICATES.csv", "certificates/" + m["file"], "arrays/" + man[B]):
            shutil.copy(os.path.join(TD, f), os.path.join(td, f))
        args = (v, k, d, m["array_sha256"], B, NA + (v - 1) * NB)
        check("the copy of the table gives the same", run(*args, sha=res["sha256"], td=td)["ok"])
        fp = os.path.join(td, "certificates", m["file"])
        src = open(fp).read().split("\n")
        i = [j for j, ln in enumerate(src) if ln.strip() and not ln.startswith("#")][-1]
        w = src[i].split(); w[0], w[1] = w[1], w[0]; src[i] = " ".join(w)
        open(fp, "w").write("\n".join(src))
        refused("a hash family that is not the listed file", "assembly", *args, sha=res["sha256"], td=td)
        lst = os.path.join(td, "certificates", "CERTIFICATES.csv")
        t = open(lst).read()
        open(lst, "w").write(t.replace(m["sha256"], hashlib.sha256(open(fp, "rb").read()).hexdigest()))
        refused("the same with its hash in the list changed too (the array's own hash stops it)", "assembly", *args,
                sha=res["sha256"], td=td)
        p = min((x for x in fam if "pairs" in x["expansion"] and x["array_sha256"] in live), key=size, default=None)
        if p:
            refused("a hash family with the pairs rule", None, int(p["v"]), int(p["k"]), 3, p["array_sha256"],
                    pair(int(p["v"]), 4)[2], 1, sha="0" * 64)
    print("total %d s" % (time.time() - t0))
    print("ALL TESTS PASSED" if not fails else "%d TEST(S) FAILED" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
