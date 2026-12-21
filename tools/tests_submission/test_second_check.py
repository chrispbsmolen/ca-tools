#!/usr/bin/env python3
"""Tests of the second check in tools/check_submission.py (second_check, run_crosscheck).

After ca_verify passes a full check, ca_crosscheck checks the array again:
- it agrees: the claim stays verified and its notes say the second check agrees;
- it finds a tuple missing: the claim fails with "THE TWO CHECKERS DISAGREE" and the uncovered tuple it names;
- it runs out of time or cannot run: the claim keeps ca_verify's pass and its notes say so;
- no second checker (tests only): nothing happens.
The real ca_crosscheck is built and run on a good array and on a broken copy; stand-in programs give the
timeout and the error.
"""
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import check_submission as cs  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + detail))
    fails += 0 if ok else 1


def claim():
    return dict(seconds={}, notes_out=[], status="verified")


def main():
    dl = lambda: time.monotonic() + 600
    with tempfile.TemporaryDirectory() as d:
        cx = os.path.join(d, "ca_crosscheck")
        subprocess.run(["cc", "-O3", "-pthread", "-o", cx, os.path.join(REPO, "tools", "ca_crosscheck.c")], check=True)
        good = os.path.join(d, "good.txt")
        with open(good, "w") as f:      # CA(4; 2, 3, 2)
            f.write("0 0 0\n0 1 1\n1 0 1\n1 1 0\n")
        bad = os.path.join(d, "bad.txt")
        with open(bad, "w") as f:       # (1,1) missing on columns 0,1
            f.write("0 0 0\n0 1 1\n1 0 1\n1 0 0\n")
        sleeper = os.path.join(d, "sleeper")
        with open(sleeper, "w") as f:
            f.write("#!/bin/sh\nsleep 30\n")
        os.chmod(sleeper, 0o755)
        broken = os.path.join(d, "broken")
        with open(broken, "w") as f:
            f.write("#!/bin/sh\necho 'CROSSCHECK ERROR: the kept intersections would need more than 4 GB'\nexit 2\n")
        os.chmod(broken, 0o755)

        ctx = dict(crosscheck=cx, threads=2)
        cl = claim()
        cs.second_check(ctx, cl, good, 2, 2, 60, dl)
        check("agrees on a covering array", cl["crosscheck"] == "verified" and cl["status"] == "verified"
              and any("agrees" in n for n in cl["notes_out"]), str(cl))

        cl = claim()
        try:
            cs.second_check(ctx, cl, bad, 2, 2, 60, dl)
            check("disagreement fails the claim", False, "no ClaimError")
        except cs.ClaimError as e:
            check("disagreement fails the claim", "THE TWO CHECKERS DISAGREE" in str(e)
                  and cl.get("uncovered") == dict(columns=[0, 1], tuple=[1, 1]), str(e) + " " + str(cl.get("uncovered")))

        cl = claim()
        cs.second_check(dict(crosscheck=sleeper, threads=1), cl, good, 2, 2, 1, dl)
        check("timeout keeps the pass with a note", cl["crosscheck"] == "timeout" and cl["status"] == "verified"
              and any("did not finish" in n for n in cl["notes_out"]), str(cl))

        cl = claim()
        cs.second_check(dict(crosscheck=broken, threads=1), cl, good, 2, 2, 60, dl)
        check("cannot run keeps the pass with a note", cl["crosscheck"] == "error"
              and any("could not run" in n and "4 GB" in n for n in cl["notes_out"]), str(cl))

        cl = claim()
        cs.second_check(dict(crosscheck=None, threads=1), cl, good, 2, 2, 60, dl)
        check("no second checker: nothing happens", "crosscheck" not in cl and not cl["notes_out"], str(cl))

        # a missing binary stops the check run itself instead of passing quietly
        rc = subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_submission.py"), d,
                             "--ca-verify", cx, "--crosscheck", os.path.join(d, "nothing_here")],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        check("a missing ca_crosscheck stops the run", rc.returncode == 2 and "ca_crosscheck not found" in rc.stderr,
              "rc=%d %s" % (rc.returncode, rc.stderr[-200:]))
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
