#!/usr/bin/env python3
"""Tests of ca_verify.py, the portable checker.

Usage: test_ca_verify_py.py CA_VERIFY_C [cases] [seed]

1. Every bad input exits 2 with a message, never 1 ("gaps found") or 0: an empty file, a bad entry,
   ragged rows, a missing file, a non-number t or v, t < 1, v < 2, fewer columns than t, and a
   symbol out of range. ca_verify.c gives 2 on the same inputs, and the test checks that too.
2. A covering array exits 0, an array one tuple short exits 1, and an array of don't-cares only
   exits 1 (it covers nothing).
3. Random small arrays (t = 1..4, some with don't-cares): ca_verify.py and ca_verify.c give the same
   exit code, the same number of column sets with gaps and the same number of missing tuples.
"""
import itertools
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PY = os.path.join(REPO, "ca_verify.py")
COUNTS = re.compile(r"(\d+) (?:of \d+ )?column sets have gaps \((\d+) missing tuples total\)")

fails = 0


def check(name, ok, detail=""):
    global fails
    if not ok:
        print("FAIL " + name + ": " + detail)
        fails += 1


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=300)
    return p.returncode, p.stdout + p.stderr


def counts(out):
    m = COUNTS.search(out)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def main():
    cv = sys.argv[1]
    cases = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 20261222)
    with tempfile.TemporaryDirectory() as d:
        def f(name, text):
            p = os.path.join(d, name)
            with open(p, "w") as fh:
                fh.write(text)
            return p
        ok2 = f("ok.txt", "0 0\n0 1\n1 0\n1 1\n")

        # 1. errors
        bad = [("empty file", f("e.txt", ""), "2", "2"),
               ("bad entry", f("m.txt", "0 1\nx y\n"), "2", "2"),
               ("ragged rows", f("r.txt", "0 1\n1\n"), "2", "2"),
               ("missing file", os.path.join(d, "nothing.txt"), "2", "2"),
               ("t not a number", ok2, "x", "2"),
               ("v not a number", ok2, "2", "y"),
               ("t < 1", ok2, "0", "2"),
               ("v < 2", ok2, "2", "1"),
               ("fewer columns than t", ok2, "5", "2"),
               ("symbol out of range", f("big.txt", "0 7\n1 0\n"), "2", "2")]
        for name, path, t, v in bad:
            rc, out = run([sys.executable, PY, path, t, v])
            check("ca_verify.py exits 2 on " + name, rc == 2 and out.strip() != "", "rc=%d %s" % (rc, out.strip()[-120:]))
            check("ca_verify.py prints no traceback on " + name, "Traceback" not in out, out[-200:])
            rc_c, _ = run([cv, path, t, v])
            check("ca_verify.c exits 2 on " + name, rc_c == 2, "rc=%d" % rc_c)
        rc, out = run([sys.executable, PY, ok2, "2"])
        check("ca_verify.py exits 2 with the wrong number of arguments", rc == 2, "rc=%d" % rc)

        # 2. verdicts
        rc, out = run([sys.executable, PY, ok2, "2", "2"])
        check("a covering array exits 0", rc == 0 and out.startswith("VERIFIED"), "rc=%d %s" % (rc, out))
        rc, out = run([sys.executable, PY, f("short.txt", "0 0\n0 1\n1 0\n"), "2", "2"])
        check("an array one tuple short exits 1", rc == 1 and counts(out) == (1, 1), "rc=%d %s" % (rc, out))
        rc, out = run([sys.executable, PY, f("w.txt", "NA NA\nNA NA\n"), "2", "2"])
        check("an array of don't-cares only exits 1", rc == 1 and counts(out) == (1, 4), "rc=%d %s" % (rc, out))
        nb = fails
        print("errors and verdicts: %d checks, %d failures" % (len(bad) * 3 + 4, nb))

        # 3. random arrays against ca_verify.c
        path = os.path.join(d, "a.txt")
        for i in range(cases):
            t = rng.randint(1, 4)
            v = rng.randint(2, 4 if t <= 2 else 3)
            k = rng.randint(t, t + 4)
            if rng.random() < 0.5:
                rows = [list(p) + [rng.randrange(v) for _ in range(k - t)] for p in itertools.product(range(v), repeat=t)]
                rows += [[rng.randrange(v) for _ in range(k)] for _ in range(rng.randint(0, 2 * v ** t))]
                if rng.random() < 0.5:
                    rows.pop(rng.randrange(len(rows)))
            else:
                rows = [[rng.randrange(v) for _ in range(k)] for _ in range(rng.randint(1, v ** t + 6))]
            if rows and rng.random() < 0.25:
                rows[rng.randrange(len(rows))][rng.randrange(k)] = None
            if not rows:
                continue
            with open(path, "w") as fh:
                fh.write("".join(" ".join("NA" if x is None else str(x) for x in r) + "\n" for r in rows))
            rp, op = run([sys.executable, PY, path, str(t), str(v)])
            rc_, oc = run([cv, path, str(t), str(v), "1"])
            if rp != rc_ or (rp == 1 and counts(op) != counts(oc)):
                check("random case %d (t=%d v=%d k=%d N=%d)" % (i, t, v, k, len(rows)), False,
                      "ca_verify.py rc=%d %s, ca_verify.c rc=%d %s" % (rp, counts(op), rc_, counts(oc)))
                if fails - nb > 10:
                    break
        print("random arrays: %d cases against ca_verify.c, %d failures" % (cases, fails - nb))
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
