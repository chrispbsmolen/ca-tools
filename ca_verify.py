#!/usr/bin/env python3
"""ca_verify.py - portable strength-t coverage checker for covering arrays.

Same semantics as ca_verify.c (use that one for speed; this one runs anywhere
Python does, no compiler needed). Verifies that an N x k array over v symbols
covers every t-way interaction. A don't-care entry ('-', '*', 'x', 'NA', or
-1) contributes nothing to a projection that contains it: coverage must hold
on the concrete entries alone (the rule of caverify 0.2.0).

Usage: ca_verify.py FILE t v
Exit status: 0 = verified, 1 = gaps found, 2 = error.
"""
import sys
from itertools import combinations, product

WILD = -1

def read_array(path, v=None):
    rows = []
    with open(path) as f:
        for line in f:
            toks = line.replace(",", " ").split()
            if not toks:
                continue
            row = []
            for tok in toks:
                tl = tok.strip().lower()
                if tl in ("-", "*", "x", "na", "-1"):
                    row.append(WILD)
                else:
                    try:
                        row.append(int(tok))
                    except ValueError:
                        raise ValueError("bad entry %r (expected a symbol or a don't-care)" % tok)
            rows.append(row)
    if not rows:
        raise ValueError("empty file")
    k = len(rows[0])
    if any(len(r) != k for r in rows):
        raise ValueError("ragged rows")
    vals = [x for r in rows for x in r if x != WILD]
    # auto-shift 1-based symbols, as ca_verify.c does: only when they span exactly 1..v
    if vals and min(vals) == 1 and (v is None or max(vals) == v):
        rows = [[x - 1 if x != WILD else x for x in r] for r in rows]
    return rows

def verify(rows, t, v, max_report=10):
    k = len(rows[0])
    vt = v ** t
    gaps = 0
    missing_total = 0
    examples = []
    for cols in combinations(range(k), t):
        seen = set()
        for r in rows:
            vals = [r[c] for c in cols]
            if WILD in vals or any(not 0 <= x < v for x in vals):
                continue
            seen.add(tuple(vals))
        miss = vt - len(seen)
        if miss:
            gaps += 1
            missing_total += miss
            if len(examples) < max_report:
                for tup in product(range(v), repeat=t):
                    if tup not in seen:
                        examples.append((cols, tup))
                        break
    return gaps, missing_total, examples

def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    # every error exits 2, as in ca_verify.c, so that a bad input is never read as "gaps found" (1)
    try:
        path, t, v = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
        if t < 1 or v < 2:
            raise ValueError("bad parameters (need t >= 1 and v >= 2)")
        rows = read_array(path, v)
    except (ValueError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    n, k = len(rows), len(rows[0])
    if k < t:
        # no t columns to check: this is an error, not a vacuous pass
        print("error: fewer columns than t (k=%d, t=%d)" % (k, t), file=sys.stderr)
        return 2
    # reject symbols outside 0..v-1, as ca_verify.c does (issue #2): an out-of-range
    # tuple must not stand in for a missing one
    bad = [x for r in rows for x in r if x != WILD and not 0 <= x < v]
    if bad:
        print(f"symbols out of range for v={v} (saw {min(bad)}..{max(bad)})", file=sys.stderr)
        return 2
    gaps, mt, ex = verify(rows, t, v)
    if gaps == 0:
        print(f"VERIFIED: CA(N={n}; t={t}, k={k}, v={v})")
        return 0
    print(f"NOT A COVERING ARRAY: {gaps} column sets have gaps "
          f"({mt} missing tuples total)")
    for cols, tup in ex:
        print(f"  missing: columns {cols} tuple {tup}")
    return 1

if __name__ == "__main__":
    sys.exit(main())
