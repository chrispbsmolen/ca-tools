#!/usr/bin/env python3
"""Tests of the check of a merged submission on main (CA_TOOLS_MERGED=1, set by table-page.yml on the steps that
enter merged submissions): an array that tied or beat the table when its pull request was checked, but has since
fallen behind arrays entered in the meantime, still enters, marked above table best. Without the variable (the
check of a pull request) the same array fails as not an improvement. A wrong array fails either way.

Cases, on a small synthetic table (tools/tests_submission/test_above_rule.py's small_table): CA(40; 3, 8, 2), above
the table's 12 at k = 10, fails without CA_TOOLS_MERGED and passes with it as above_table; the same array with a
row changed so that a triple is missing fails with CA_TOOLS_MERGED; a tie where the table holds no array enters with
CA_TOOLS_MERGED, and a tie with an array the table already holds still fails (a tie goes to whoever submitted
first).

Usage: test_merged_above.py   (prints PASS/FAIL lines and a summary; exit 1 on a failure)
"""

import csv
import json
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)

import check_submission as cs  # noqa: E402
from test_above_rule import small_table, random_ca, trow  # noqa: E402

RESULTS = {"pass": 0, "fail": 0}


def check(cond, what):
    RESULTS["pass" if cond else "fail"] += 1
    print("%s  %s" % ("PASS" if cond else "FAIL", what), flush=True)
    return cond


def submit(W, TD, cav, name, arrays, merged):
    """runs tools/check_submission.py as a program (the variable is read when it is imported); returns
    (rc, summary)"""
    S = os.path.join(W, name)
    os.makedirs(S)
    open(os.path.join(S, "HOW.md"), "w").write("Construction: test array\nBuilt from: nothing\nProgram: this test\n")
    with open(os.path.join(S, "claims.csv"), "w") as f:
        f.write(",".join(cs.CLAIMS_HEADER) + "\n")
        for i, (t, v, k, N, rows) in enumerate(arrays):
            fn = "a%d.txt" % i
            with open(os.path.join(S, fn), "w") as g:
                g.write(cs.canon_serialize(rows))
            f.write("%d,%d,%d,%d,%s,test recipe,random search test,new https://example.org/x,Test Person,\n"
                    % (t, v, k, N, fn))
    out = os.path.join(W, name + "-out")
    env = dict(os.environ)
    env.pop("CA_TOOLS_TEST_ALLOW_ABOVE", None)
    env.pop("CA_TOOLS_MERGED", None)
    if merged:
        env["CA_TOOLS_MERGED"] = "1"
    rc = subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_submission.py"), S, "--table-dir", TD,
                         "--ca-verify", cav, "--threads", "2", "--out", out, "--credit-offline",
                         "--date", "2026-12-23"], env=env, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL).returncode
    return rc, json.load(open(os.path.join(out, "summary.json")))


def main():
    rng = random.Random(20261223)
    with tempfile.TemporaryDirectory(prefix="camerged-") as W:
        cav = os.path.join(W, "ca_verify")
        subprocess.run(["cc", "-O3", "-pthread", "-o", cav, os.path.join(REPO, "ca_verify.c")], check=True)
        subprocess.run(["cc", "-O3", "-pthread", "-o", os.path.join(W, "ca_crosscheck"),
                        os.path.join(REPO, "tools", "ca_crosscheck.c")], check=True)
        TD = os.path.join(W, "t")
        os.makedirs(TD)
        small_table(TD, [])                              # (3, 2): 8 at k = 4, 12 at k = 10
        B = random_ca(rng, cav, 40, 3, 8, 2, W)          # CA(40; 3, 8, 2), above the table's 12

        rc, sm = submit(W, TD, cav, "pr", [(3, 2, 8, 40, B)], merged=False)
        c = sm["claims"][0]
        check(rc != 0 and not sm["passed"] and any("not an improvement" in r for r in c["reasons"]),
              "the pull request check: CA(40; 3, 8, 2) above the table's 12 fails as not an improvement")

        rc, sm = submit(W, TD, cav, "main", [(3, 2, 8, 40, B)], merged=True)
        c = sm["claims"][0]
        check(rc == 0 and sm["passed"] and c["comparison"] == "above_table",
              "on main (CA_TOOLS_MERGED=1): the same array passes, compared as above_table")

        bad = [row[:] for row in B]
        # make a triple uncovered: columns 0, 1 and 2 are 0 in every row
        for r in bad:
            r[0] = r[1] = r[2] = 0
        rc, sm = submit(W, TD, cav, "wrong", [(3, 2, 8, 40, bad)], merged=True)
        check(rc != 0 and not sm["passed"],
              "on main: an array with an uncovered triple still fails")

        T = random_ca(rng, cav, 8, 3, 4, 2, W)           # a tie with the table's 8 at k = 4, no array held
        rc, sm = submit(W, TD, cav, "tie", [(3, 2, 4, 8, T)], merged=True)
        check(rc == 0 and sm["passed"] and sm["claims"][0]["comparison"] == "equals_best",
              "on main: a tie where the table holds no array enters as equals_best")

        TD2 = os.path.join(W, "t2")
        os.makedirs(TD2)
        small_table(TD2, [])
        with open(os.path.join(TD2, "ca_table.csv"), "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, cs.TABLE_HEADER, lineterminator="\r\n").writerow(
                trow(3, 2, 4, 8, tier="VERIFIED", snap="earlier", sha="ab" * 32, entered="2026-12-20"))
        rc, sm = submit(W, TD2, cav, "tieheld", [(3, 2, 4, 8, T)], merged=True)
        check(rc != 0 and not sm["passed"] and any("ties an array the table already holds" in r
                                                   for r in sm["claims"][0]["reasons"]),
              "on main: a tie with an array the table already holds still fails (whoever submitted first)")
    print("%d passed, %d failed" % (RESULTS["pass"], RESULTS["fail"]))
    return 1 if RESULTS["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
