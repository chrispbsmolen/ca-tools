#!/usr/bin/env python3
"""Tests of tools/ca_crosscheck.c, the second exact check.

Usage: test_crosscheck.py CA_CROSSCHECK CA_VERIFY [cases] [seed]

1. Random small arrays (t = 1..5, v = 2..5, some with don't-cares, some covering, some one tuple short): the
   verdict, the number of column sets with gaps and the number of missing tuples must equal those of a plain
   Python count and of ca_verify, and every example ca_crosscheck prints must really be missing.
2. Copies of small arrays of the table, strengths 2 to 6 (tools/tests_crosscheck/arrays): each passes, and a copy with one entry
   changed so that a tuple goes missing is caught at that column set.
3. Malformed input is an error (exit 2), not a verdict.
4. A program whose threads do not run says so (exit 2). Until 2026-12-24 ca_crosscheck and ca_count then checked no
   column set at all and printed VERIFIED. ca_crosscheck, ca_verify and ca_count are built here with a pthread_create
   that fails, and with one that says it started a thread and did not.
5. The two forms of the intersections (sets, lists) print the same, and the shards of either, by smallest column or by
   first two columns, merge (tools/ca_shard_merge.py) to the whole verdict; a missing, repeated or altered shard
   proves nothing, and one checker's output is not read as the other's.
"""
import glob
import itertools
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ca_shard_merge as sm  # noqa: E402
MISS = re.compile(r"missing: columns \(([0-9,]+)\) tuple \(([0-9,]+)\)")
HEAD = re.compile(r"^CROSSCHECK GAPS: (\d+) of (\d+) column sets have gaps \((\d+) missing tuples total\)")
VHEAD = re.compile(r"^NOT A COVERING ARRAY: (\d+) of (\d+) column sets have gaps \((\d+) missing tuples total\)")


def write(rows, path):
    with open(path, "w", newline="\n") as f:
        for r in rows:
            f.write(" ".join("NA" if x is None else str(x) for x in r) + "\n")


def reference(rows, t, v):
    k = len(rows[0])
    gaps = missing = 0
    for cols in itertools.combinations(range(k), t):
        seen = set()
        for r in rows:
            tup = tuple(r[c] for c in cols)
            if None not in tup:
                seen.add(tup)
        m = v ** t - len(seen)
        if m:
            gaps += 1
            missing += m
    return gaps, missing


def run(prog, path, t, v, threads):
    p = subprocess.run([prog, path, str(t), str(v), str(threads)], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
    return p.returncode, p.stdout


NO_THREADS = """#include <pthread.h>
#include <errno.h>
static int stub_create(pthread_t *t, const pthread_attr_t *a, void *(*f)(void *), void *x) {
    (void)t; (void)a; (void)f; (void)x; return %s;
}
static int stub_join(pthread_t t, void **r) { (void)t; (void)r; return 0; }
#define pthread_create stub_create
#define pthread_join stub_join
"""


def shards(cx, cv, d, rng, cases):
    """random arrays in both forms and in every kind of shard, against the plain count"""
    path = os.path.join(d, "s.txt")

    def out(prog, *args):
        p = subprocess.run([prog, path] + [str(x) for x in args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True, timeout=600)
        return p.returncode, p.stdout
    f = refused = 0
    for i in range(cases):
        rows, t, v = random_array(rng)
        k = len(rows[0])
        write(rows, path)
        g, m = reference(rows, t, v)
        whole = {out(cx, t, v, rng.choice([1, 2]), 4, form) for form in ("sets", "lists")}
        bad = len(whole) != 1 or next(iter(whole))[0] != (1 if g else 0)
        n = rng.randint(1, 5) if t >= 2 else 1
        pairs = t >= 3 and rng.random() < 0.6
        specs = ["%d/%d%s" % (j, n, "/p" if pairs else "") for j in range(n)]
        if t == 1:
            specs = [""]
        texts = [out(cx, t, v, 2, 4, *([s] if s else []), rng.choice(["sets", "lists"]))[1] for s in specs]
        rng.shuffle(texts)
        try:
            r = sm.merge(texts, t, k, len(rows), v, checker="ca_crosscheck")
            bad = bad or (r["gaps"], r["missing"], r["shards"]) != (g, m, n) or r["verified"] != (g == 0)
        except sm.MergeError as err:
            bad = True
            print(err)
        wrong = [texts + [texts[0]], [x.replace(" column sets have", "1 column sets have", 1) if "GAPS" in x else x.replace("- all ", "- all 1") for x in texts]]
        if n > 1:
            wrong.append(texts[1:])
        for w in wrong:
            try:
                sm.merge(w, t, k, len(rows), v, checker="ca_crosscheck")
                bad = True
            except sm.MergeError:
                refused += 1
        for ts, name in ((texts, "ca_verify"), ([out(cv, t, v, 1)[1]], "ca_crosscheck")):
            try:
                sm.merge(ts, t, k, len(rows), v, checker=name)
                bad = True
            except sm.MergeError:
                refused += 1
        if bad:
            f += 1
            print("FAIL shards case %d: t=%d v=%d k=%d N=%d, %s" % (i, t, v, k, len(rows), specs))
    for args in ((1, 2, 1, 4, "0/2"), (2, 2, 1, 4, "0/2/p"), (3, 2, 1, 4, "2/2"), (3, 2, 1, 4, "0/2/x"), (3, 2, 1, 4, "0/2/"), (3, 2, 1, 4, "0/2/pp"),
                 (3, 2, 1, 4, "-1/2"), (3, 2, 1, 4, "0/2", "1/2"), (3, 2, 1, 4, "sets", "lists"), (3, 2, 1, 4, 5)):
        write([[0, 0, 0, 0], [1, 1, 1, 1]], path)
        rc, text = out(cx, *args)
        if rc != 2 or "VERIFIED" in text:
            f += 1
            print("FAIL bad arguments %s: rc=%d %s" % (args, rc, text[:80]))
    print("forms and shards: %d arrays, %d wrong sets of outputs refused, %d failures" % (cases, refused, f))
    return f


def no_threads(d):
    """the three checkers with threads that fail, or that silently do not run, on an array with gaps and on a good one"""
    repo = os.path.dirname(os.path.dirname(HERE))
    good, bad = os.path.join(d, "good4.txt"), os.path.join(d, "bad4.txt")
    write([[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]], good)
    write([[0, 0, 0], [0, 1, 1]], bad)
    n = f = 0
    for kind, ret in (("fails", "EAGAIN"), ("does nothing", "0")):
        h = os.path.join(d, "stub.h")
        with open(h, "w") as g:
            g.write(NO_THREADS % ret)
        for src in ("tools/ca_crosscheck.c", "ca_verify.c", "ca_count.c"):
            exe = os.path.join(d, "stubbed")
            subprocess.run(["cc", "-O1", "-pthread", "-include", h, "-o", exe, os.path.join(repo, src)], check=True)
            for path in (good, bad):
                for extra in ([], ["0/2"]) if "crosscheck" not in src else ([], ["4", "0/2"], ["4", "lists"]):
                    p = subprocess.run([exe, path, "2", "2", "2"] + extra, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, universal_newlines=True)
                    n += 1
                    if p.returncode != 2 or "VERIFIED" in p.stdout:
                        f += 1
                        print("FAIL %s with a pthread_create that %s: rc=%d %s" % (src, kind, p.returncode, p.stdout.strip()))
    print("threads that do not run: %d runs, %d failures" % (n, f))
    return f


def parse(out, head):
    first = out.splitlines()[0] if out else ""
    m = head.match(first)
    ex = [(tuple(int(c) for c in a.split(",")), tuple(int(s) for s in b.split(",")))
          for a, b in MISS.findall(out)]
    return (int(m.group(1)), int(m.group(3))) if m else (0, 0), ex


def random_array(rng):
    t = rng.randint(1, 5)
    v = rng.randint(2, 5 if t <= 3 else 3)
    k = rng.randint(t, t + rng.randint(0, 6))
    kind = rng.random()
    if kind < 0.4:
        n = rng.randint(1, v ** t + 10)
        rows = [[rng.randrange(v) for _ in range(k)] for _ in range(n)]
    else:
        # all tuples of the first t columns, extended at random: covering when k == t, else often near
        rows = [list(p) + [rng.randrange(v) for _ in range(k - t)] for p in itertools.product(range(v), repeat=t)]
        rows += [[rng.randrange(v) for _ in range(k)] for _ in range(rng.randint(0, 3 * v ** t))]
        if kind < 0.7 and len(rows) > 1:
            rows.pop(rng.randrange(len(rows)))
    if rng.random() < 0.3:
        for _ in range(rng.randint(1, 4)):
            rows[rng.randrange(len(rows))][rng.randrange(k)] = None
    rng.shuffle(rows)
    return rows, t, v


def main():
    cx, cv = sys.argv[1], sys.argv[2]
    cases = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 20261220
    rng = random.Random(seed)
    fails = 0
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "a.txt")
        # 1. random arrays
        verified = gapped = 0
        for i in range(cases):
            rows, t, v = random_array(rng)
            write(rows, path)
            g, m = reference(rows, t, v)
            threads = rng.choice([1, 2, 3])
            rc, out = run(cx, path, t, v, threads)
            (cg, cm), ex = parse(out, HEAD)
            want = 0 if g == 0 else 1
            ok = rc == want and (g == 0 or (cg, cm) == (g, m))
            if g == 0 and not out.startswith("CROSSCHECK VERIFIED"):
                ok = False
            for cols, tup in ex:
                if any(tuple(r[c] for c in cols) == tup for r in rows):
                    ok = False
            if g and not ex:
                ok = False
            vrc, vout = run(cv, path, t, v, 1)
            (vg, vm), _ = parse(vout, VHEAD)
            if vrc != rc or (g and (vg, vm) != (cg, cm)):
                ok = False
            if not ok:
                fails += 1
                print("FAIL random case %d: t=%d v=%d k=%d N=%d reference %s crosscheck rc=%d %s ca_verify rc=%d %s"
                      % (i, t, v, len(rows[0]), len(rows), (g, m), rc, (cg, cm), vrc, (vg, vm)))
                if fails > 10:
                    break
            verified += g == 0
            gapped += g > 0
        print("random arrays: %d cases (%d covering, %d with gaps), %d failures" % (cases, verified, gapped, fails))

        # 2. table arrays and one-entry mutants
        picks = []
        for f in sorted(glob.glob(os.path.join(HERE, "arrays", "CA_*.txt"))):
            m = re.match(r"CA_(\d+)_(\d+)_(\d+)_(\d+)(?:_[0-9a-f]+)?\.txt$", os.path.basename(f))
            if not m:
                continue
            N, t, k, v = map(int, m.groups())
            picks.append((f, N, t, k, v))
        tf = 0
        for f, N, t, k, v in picks:
            text = open(f).read().split("\n")
            rows = [[int(x) for x in line.split()] for line in text if line.strip()]
            if min(min(r) for r in rows) == 1:
                rows = [[x - 1 for x in r] for r in rows]
            write(rows, path)
            rc, out = run(cx, path, t, v, 2)
            if rc != 0:
                tf += 1
                print("FAIL table array %s: %s" % (os.path.basename(f), out.splitlines()[0] if out else rc))
                continue
            # break one tuple: change an entry of a row that is the only one to hold some tuple
            done = False
            for _ in range(200):
                cols = tuple(sorted(rng.sample(range(k), t)))
                holders = {}
                for ri, r in enumerate(rows):
                    holders.setdefault(tuple(r[c] for c in cols), []).append(ri)
                single = [(tup, h[0]) for tup, h in holders.items() if len(h) == 1]
                if not single:
                    continue
                tup, ri = rng.choice(single)
                c = rng.choice(cols)
                bad = [list(r) for r in rows]
                bad[ri][c] = (bad[ri][c] + 1) % v
                write(bad, path)
                rc, out = run(cx, path, t, v, 2)
                (cg, cm), ex = parse(out, HEAD)
                g, m = reference(bad, t, v)
                if rc != 1 or (cg, cm) != (g, m) or not any(e[0] == cols for e in ex) and cg <= 20:
                    tf += 1
                    print("FAIL mutant of %s at columns %s: rc=%d %s, reference %s" % (os.path.basename(f), cols, rc, (cg, cm), (g, m)))
                done = True
                break
            if not done:
                print("note: no single-holder tuple found in %s (every tuple held twice); mutant skipped" % os.path.basename(f))
        print("table arrays: %d checked with a mutant each, %d failures" % (len(picks), tf))
        fails += tf

        # 3. malformed input
        mf = 0
        for bad in ["0 1\n1\n", "0  1\n", "0 x\n", "0 1\n\n1 0\n", "0 5\n", "N 1\n"]:
            with open(path, "w") as f:
                f.write(bad)
            rc, out = run(cx, path, 2, 2, 1)
            if rc != 2 or not out.startswith("CROSSCHECK ERROR"):
                mf += 1
                print("FAIL malformed %r gave rc=%d %s" % (bad, rc, out.strip()))
        print("malformed inputs: 6 checked, %d failures" % mf)
        fails += mf

        # 4. threads that do not run
        fails += no_threads(os.path.dirname(path))
        fails += shards(cx, cv, os.path.dirname(path), rng, max(200, cases // 5))
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
