#!/usr/bin/env python3
"""Tests of tools/cphf/gbush_cert.py (fast, standard library and a C compiler).

  - its field table is the one of cphfcheck.c (read from the C source);
  - on small generalized Bush families (q = 2..9, n = 1..3, t = 2..4) every family it certifies is a CPHF by
    cphfcheck full, the exact check of every t-set, so the theorem is tested against brute force;
  - with one row fewer than the theorem needs it refuses, and for some of those cphfcheck finds an uncovered
    t-set (the bound is used, not loose by accident);
  - it refuses a family with one code changed, a reducible g, repeated alpha, a column dropped, a field
    cphfcheck does not have, a header that names no family, and a family whose sha256 is not the row's;
  - its families agree with programs/gen.py of the submission (an independent build of the same construction);
  - tools/check_upgrades.py enters a family only when the job's output shows every check passed on the row's family.
"""
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CPHF = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(CPHF))
sys.path.insert(0, CPHF)
sys.path.insert(0, os.path.dirname(CPHF))
import gbush_cert as gb  # noqa: E402

GEN = os.path.join(REPO, "submissions", "shokri-moura-stevens-2026-12-bush-cphf", "programs", "gen.py")
FAILS = []


def check(cond, name):
    print(("ok    " if cond else "FAIL  ") + name)
    if not cond:
        FAILS.append(name)


def write(path, kind, t, q, n, g, alphas, rows):
    with open(path, "w") as f:
        f.write("# Shokri-Moura-Stevens 2026 (arXiv 2612.15106) Construction 2.4, %s, t=%d q=%d n=%d, g=%s (low->high), "
                "alphas=%s\n" % (kind, t, q, n, g, alphas))
        for r in rows:
            f.write(" ".join(map(str, r)) + "\n")


def first_irreducible(F, n):
    import itertools
    for tail in itertools.product(range(F.q), repeat=n):
        g = list(tail) + [1]
        if g[0] and gb.irreducible(F, g)[0]:
            return g


def first_reducible(F, n):
    import itertools
    for tail in itertools.product(range(F.q), repeat=n):
        g = list(tail) + [1]
        if not gb.irreducible(F, g)[0]:
            return g


def cphfcheck_full(exe, path, t, q):
    r = subprocess.run([exe, path, str(t), str(q), "full", "1"], capture_output=True, text=True)
    m = re.search(r"uncovered (\d+)", r.stdout)
    return r.returncode, int(m.group(1)) if m else None


def main():
    src = open(os.path.join(CPHF, "cphfcheck.c")).read()
    found = {}
    for e, p, body in re.findall(r"e == (\d) && p == (\d)\) \{([^}]*)\}", src):
        coef = [0] * int(e)
        for i, v in re.findall(r"f\[(\d)\] = (\d)", body):
            coef[int(i)] = int(v)
        found[(int(p), int(e))] = tuple(coef)
    check(found == gb.CPHFCHECK_FIELDS, "the field table is the one of cphfcheck.c")
    for q in (2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32):
        if gb.Field(q).axioms() is not None:
            check(False, "GF(%d) passes every field axiom" % q)
    check(True, "every field of cphfcheck.c passes every axiom")

    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "cphfcheck")
        subprocess.run(["cc", "-O2", "-o", exe, os.path.join(CPHF, "cphfcheck.c"), "-lm"], check=True)
        rng = random.Random(7)
        certified, refused_short, short_uncovered, cases = 0, 0, 0, 0
        for q in (2, 3, 4, 5, 7, 8, 9):
            F = gb.Field(q)
            for n in (1, 2, 3):
                if q ** n > 400:
                    continue
                g = first_irreducible(F, n) if n > 1 else [rng.randrange(q), 1]
                for t in (2, 3, 4):
                    m = (n - 1) * (t - 1) + 1
                    for kind in ("cphf", "scphf"):
                        for rows_m in (m, m - 1):
                            if rows_m < 1 or rows_m > q:
                                continue
                            alphas = sorted(rng.sample(range(q), rows_m))
                            fam = gb.build(F, t, n, g, alphas, kind == "cphf")
                            if len(fam[0]) < t:
                                continue
                            cases += 1
                            path = os.path.join(tmp, "f.txt")
                            write(path, kind, t, q, n, g, alphas, fam)
                            ok, _, _ = gb.certify(path)
                            rc, unc = cphfcheck_full(exe, path, t, q)
                            if rows_m == m:
                                if not ok:
                                    check(False, "certified: q=%d n=%d t=%d %s" % (q, n, t, kind))
                                elif unc != 0:
                                    check(False, "q=%d n=%d t=%d %s certified but cphfcheck finds %s uncovered" % (q, n, t, kind, unc))
                                else:
                                    certified += 1
                            else:
                                if ok:
                                    check(False, "refused with one row short: q=%d n=%d t=%d" % (q, n, t))
                                else:
                                    refused_short += 1
                                    short_uncovered += bool(unc)
        check(certified > 40, "%d small families certified, each a CPHF by cphfcheck full" % certified)
        check(refused_short > 10 and short_uncovered > 0,
              "%d families one row short refused; cphfcheck finds uncovered t-sets in %d of them" % (refused_short, short_uncovered))

        # refusals
        F = gb.Field(7)
        g = first_irreducible(F, 3)
        fam = gb.build(F, 4, 3, g, [0, 1, 2, 3, 4, 5, 6], True)
        path = os.path.join(tmp, "g.txt")
        write(path, "cphf", 4, 7, 3, g, [0, 1, 2, 3, 4, 5, 6], fam)
        ok, _, info = gb.certify(path)
        check(ok, "a good family of the submission's shape is certified")
        good_sha = info["family_sha256"]
        ok, checks, _ = gb.certify(path, good_sha)
        check(ok, "and matches its own family_sha256")
        ok, checks, _ = gb.certify(path, "0" * 64)
        check(not ok and any(c[0] == "row" and not c[1] for c in checks), "a family_sha256 that is not the row's is refused")
        bad = [r[:] for r in fam]
        bad[3][100] = (bad[3][100] + 1) % (7 ** 4)
        write(path, "cphf", 4, 7, 3, g, [0, 1, 2, 3, 4, 5, 6], bad)
        ok, checks, _ = gb.certify(path)
        check(not ok and any(c[0] == "family" and not c[1] for c in checks), "a family with one code changed is refused")
        write(path, "cphf", 4, 7, 3, g, [0, 1, 2, 3, 4, 5, 6], [r[:-1] for r in fam])
        ok, checks, _ = gb.certify(path)
        check(not ok and any(c[0] == "columns" and not c[1] for c in checks), "a family with a column dropped is refused")
        rg = first_reducible(F, 3)
        write(path, "cphf", 4, 7, 3, rg, [0, 1, 2, 3, 4, 5, 6], fam)
        ok, checks, _ = gb.certify(path)
        check(not ok and any(c[0] == "g_irreducible" and not c[1] for c in checks), "a reducible g is refused")
        write(path, "cphf", 4, 7, 3, g, [0, 1, 2, 3, 4, 5, 5], fam)
        ok, checks, _ = gb.certify(path)
        check(not ok and any(c[0] == "rows" and not c[1] for c in checks), "a repeated alpha is refused")
        write(path, "cphf", 4, 6, 3, g, [0, 1, 2, 3, 4, 5], fam)
        try:
            gb.certify(path)
            check(False, "q = 6 is refused")
        except gb.GbushError:
            check(True, "q = 6 is refused")
        write(path, "cphf", 3, 64, 2, [1, 1, 1], [0, 1, 2], [[1, 2, 3]])
        try:
            gb.certify(path)
            check(False, "a field cphfcheck does not have is refused")
        except gb.GbushError:
            check(True, "a field cphfcheck does not have is refused")
        with open(path, "w") as f:
            f.write("# some other family\n1 2 3\n")
        try:
            gb.certify(path)
            check(False, "a header that names no family is refused")
        except gb.GbushError:
            check(True, "a header that names no family is refused")

        # agreement with the submission's own generator
        same = 0
        for (t, q, n, kind) in ((5, 13, 3, "cphf"), (4, 9, 3, "scphf"), (6, 8, 2, "cphf"), (3, 16, 2, "scphf")):
            out = os.path.join(tmp, "gen.txt")
            subprocess.run([sys.executable, GEN, str(t), str(q), str(n), kind, out], check=True, capture_output=True)
            ok, _, info = gb.certify(out)
            same += ok
        check(same == 4, "families written by programs/gen.py are certified (independent builds agree)")

        # the upgrade route's decision on a job's output (tools/check_upgrades.py decide_gbush)
        import check_upgrades as cu
        F = gb.Field(7)
        g = first_irreducible(F, 3)
        path = os.path.join(tmp, "u.txt")
        write(path, "cphf", 4, 7, 3, g, [0, 1, 2, 3, 4, 5, 6], gb.build(F, 4, 3, g, [0, 1, 2, 3, 4, 5, 6], True))
        sha = gb.certify(path)[2]["family_sha256"]
        out = subprocess.run([sys.executable, os.path.join(CPHF, "gbush_cert.py"), path, sha], capture_output=True, text=True)
        text = ("# family_sha256: %s\n# tool: %s\n# method: gbush_cert\n" % (sha, gb.tool_hash())) + out.stdout + "# exit: %d\n" % out.returncode
        p = dict(sha256=sha, method="gbush_cert")
        dec = lambda x: cu.decide_gbush(p, [x], [cu.meta_of(x)])[0]  # noqa: E731
        check(dec(text) == "verified", "the upgrade route enters a family the job proved")
        check(dec(text.replace("ok   g_irreducible", "FAIL g_irreducible")) == "failed", "a failed check fails the entry")
        check(dec(text.replace("passed\n", "")) == "incomplete", "a job that did not finish leaves the entry SCREENED")
        check(dec(text.replace(sha, "0" * 64, 1)) == "incomplete", "a job on another family leaves the entry SCREENED")
        check(dec(text.replace("ok   row:", "ok   rowx:")) == "incomplete", "a job missing a check leaves the entry SCREENED")
    # the check method of the rows these families enter with (table/ca_table.py, check_method)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(CPHF)), "table"))
    import ca_table
    row = lambda stamp: dict(tier="VERIFIED", verify_stamp=stamp)  # noqa: E731
    check(ca_table.check_method(row("gbush_cert %s 2026-12-24 github-actions (CPHF certificate, exact by theorem: %s)"
                                    % (gb.tool_hash(), gb.THEOREM))) == "certificate by theorem",
          "a row stamped gbush_cert has the check method certificate by theorem")
    check(ca_table.check_method(row("cphfcheck 7853c4ae856c 2026-11-01 github-actions (CPHF certificate, exact)"))
          == "certificate", "a family checked exactly by cphfcheck stays a certificate")
    check(ca_table.check_method(row("ca_verify cfa905d 2026-11-02 github-actions")) == "direct"
          and ca_table.check_method(dict(tier="CITED", verify_stamp="")) is None,
          "an array checked column set by column set is direct, and a CITED row has no method")
    check("certificate by theorem" in ca_table.METHODS and len(set(ca_table.METHODS)) == len(ca_table.METHODS) == 5,
          "the list of methods names the five kinds once each")
    print("\n%d failed" % len(FAILS) if FAILS else "\nall passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
