#!/usr/bin/env python3
"""Tests of the second check in tools/check_submission.py (second_check, run_crosscheck, the kept verdicts).

After ca_verify passes a full check, ca_crosscheck checks the array again, and the array enters only when both pass it:
- it agrees: the claim stays verified and its notes say the second check agrees;
- it finds a tuple missing: the claim fails with "THE TWO CHECKERS DISAGREE" and the uncovered tuple it names;
- it cannot run: it is run again on one thread with more memory; if that fails too the claim fails, as a fault of the
  check and not of the array;
- it runs out of time: on the pull request the claim waits for the longer run after the merge; there it does not enter;
- a kept verdict of one checker only is not used;
- no second checker (tests only): nothing happens.
The real ca_crosscheck is built and run on a good array and on a broken copy; stand-in programs give the
timeout and the errors. The last part runs check_submission.py itself on a small submission.
"""
import json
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
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + str(detail)))
    fails += 0 if ok else 1


def claim():
    return dict(seconds={}, notes_out=[], status="verified")


def whole_program(d, cx, stand_ins):
    """check_submission.py on a submission of one good array, as the pull request check and as the check job on main"""
    sys.path.insert(0, HERE)
    from test_above_rule import small_table
    table = os.path.join(d, "table")
    os.makedirs(table)
    small_table(table, [])                              # (3, 2): 8 at k = 4
    cav = os.path.join(d, "ca_verify")
    subprocess.run(["cc", "-O3", "-pthread", "-o", cav, os.path.join(REPO, "ca_verify.c")], check=True)
    sub = os.path.join(d, "doe-2026")
    os.makedirs(sub)
    with open(os.path.join(sub, "HOW.md"), "w") as f:
        f.write("Construction: test array\nBuilt from: nothing\nProgram: this test\n")
    with open(os.path.join(sub, "a.txt"), "w") as f:    # CA(8; 3, 4, 2)
        for x in range(8):
            r = [x >> 2 & 1, x >> 1 & 1, x & 1]
            f.write(" ".join(map(str, r + [sum(r) % 2])) + "\n")
    with open(os.path.join(sub, "claims.csv"), "w") as f:
        f.write(",".join(cs.CLAIMS_HEADER) + "\n3,2,4,8,a.txt,test recipe,parity,new https://example.org/x,Test Person,\n")

    def run(prog, *extra):
        out = os.path.join(d, "out")
        env = dict(os.environ)
        for x in ("CA_TOOLS_TEST_ALLOW_ABOVE", "CA_TOOLS_MERGED"):
            env.pop(x, None)
        p = subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_submission.py"), sub, "--table-dir", table,
                            "--ca-verify", cav, "--crosscheck", prog, "--threads", "2", "--out", out, "--credit-offline",
                            "--budget-minutes", "0.05"] + list(extra), env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True)
        with open(os.path.join(out, "report.md"), encoding="utf-8") as f:
            return p.returncode, f.read(), json.load(open(os.path.join(out, "summary.json")))

    rc, text, sm = run(cx)
    check("whole check, both agree: passes, and the report counts it", rc == 0 and "`ca_crosscheck`): 1 agreed." in text
          and sm["second_check"] == {"verified": 1}, (rc, text[:900]))
    rc, text, sm = run(stand_ins["broken"])
    check("whole check, cannot run: the pull request check fails as a fault of the check", rc == 1
          and "fault of the check, not of the array" in text and "1 could not run." in text, (rc, text[:900]))
    rc, text, sm = run(stand_ins["sleeper"])
    check("whole check, out of time: green, and the report says it is finished after the merge", rc == 0
          and "The second check is finished after the merge" in text and "1 did not finish." in text
          and sm["claims"][0]["status"] == "deferred" and sm["second_pending"] == [2] and not sm["deferred"], (rc, text[:900]))
    keep = os.path.join(d, "kept.json")
    rc, text, sm = run(stand_ins["broken"], "--verify-only", "--keep-out", keep)
    check("the check job on main, cannot run: nothing is kept, and the job fails (exit 5)", rc == 5
          and json.load(open(keep))["arrays"] == {}, rc)
    rc, text, sm = run(cx, "--verify-only", "--keep-out", keep)
    arrays = json.load(open(keep))["arrays"]
    check("the check job on main, both agree: the verdict is kept with it", rc == 0
          and [x["crosscheck"] for x in arrays.values()] == ["verified"], (rc, arrays))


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

        def failure(ctx, budget=60):
            cl = claim()
            try:
                cs.second_check(ctx, cl, good, 2, 2, budget, dl)
                return cl, None
            except cs.ClaimError as e:
                return cl, str(e)

        cl, err = failure(dict(crosscheck=sleeper, threads=1), 1)
        check("out of time on the pull request: the claim waits, it is not verified", err is None
              and cl["crosscheck"] == "timeout" and cl["status"] == "deferred" and cl.get("second_pending")
              and any("only if both pass it" in n for n in cl["notes_out"]), str((cl, err)))

        cl, err = failure(dict(crosscheck=sleeper, threads=1, apply=True), 1)
        check("out of time on main: the claim fails, and not as the array's fault", err is not None
              and "says nothing against the array" in err and not cs.keepable_failure(err), str((cl, err)))

        late = cs.SECOND_LATE
        cs.SECOND_LATE = 4.0
        t0 = time.monotonic()
        cl, err = failure(dict(crosscheck=sleeper, threads=1, apply=True, verify_only=True, started=time.monotonic()), 1)
        took = time.monotonic() - t0
        cs.SECOND_LATE = late
        check("the check job after the merge gives the second check longer", err is not None and 3.5 < took < 20, took)

        cl, err = failure(dict(crosscheck=broken, threads=2))
        check("cannot run, twice: the claim fails as a fault of the check", err is not None and cl["crosscheck"] == "error"
              and "fault of the check, not of the array" in err and "4 GB" in err and not cs.keepable_failure(err),
              str((cl, err)))

        small = os.path.join(d, "small")    # refuses two threads, as for an array whose intersections need much memory
        with open(small, "w") as f:
            f.write("#!/bin/sh\n[ \"$4\" = 1 ] && [ -n \"$5\" ] && exec '%s' \"$@\"\n"
                    "echo 'CROSSCHECK ERROR: more than the 4 GB allowed'\nexit 2\n" % cx)
        os.chmod(small, 0o755)
        cl, err = failure(dict(crosscheck=small, threads=2))
        check("cannot run on two threads: one thread with more memory decides", err is None and cl["status"] == "verified"
              and cl["crosscheck"] == "verified" and any("run again on one thread" in n for n in cl["notes_out"]),
              str((cl, err)))

        liar = os.path.join(d, "liar")
        with open(liar, "w") as f:
            f.write("#!/bin/sh\necho 'nothing checked'\nexit 0\n")
        os.chmod(liar, 0o755)
        cl, err = failure(dict(crosscheck=liar, threads=1))
        check("exit 0 without the line VERIFIED is no pass", err is not None and cl["crosscheck"] == "error", str((cl, err)))

        # kept verdicts
        def kept(**kw):
            kv = dict(t=2, v=2, k=3, N=4, outcome="pass", status="verified", notes=[])
            kv.update(kw)
            return cs.kept_verdict(dict(kept={"s": kv}), "s", 2, 2, 3, 4) is not None
        check("a kept pass of both checkers is used", kept(crosscheck="verified"))
        check("one kept before 2026-12-24 that says both agree is used",
              kept(notes=["second check (ca_crosscheck) agrees: every tuple covered, 0.1 s"]))
        check("a kept pass of ca_verify alone is not", not kept(crosscheck="timeout") and not kept()
              and not kept(notes=["second check (ca_crosscheck) did not finish in 15.0 min; the array stands on ca_verify's full check"]))
        check("a kept screen and a kept failure are used", kept(status="screened") and kept(outcome="fail", status="failed"))

        cl = claim()
        cs.second_check(dict(crosscheck=None, threads=1), cl, good, 2, 2, 60, dl)
        check("no second checker: nothing happens", "crosscheck" not in cl and not cl["notes_out"], str(cl))

        # a missing binary stops the check run itself instead of passing quietly
        rc = subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_submission.py"), d,
                             "--ca-verify", cx, "--crosscheck", os.path.join(d, "nothing_here")],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        check("a missing ca_crosscheck stops the run", rc.returncode == 2 and "ca_crosscheck not found" in rc.stderr,
              "rc=%d %s" % (rc.returncode, rc.stderr[-200:]))
        whole_program(d, cx, dict(broken=broken, sleeper=sleeper))
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
