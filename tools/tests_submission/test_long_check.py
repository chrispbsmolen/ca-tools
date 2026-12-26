#!/usr/bin/env python3
"""tools/long_check.py: the full check of a large array in parts over several runs. Small arrays go the whole way: the
work is found in the repository, a part that broke off is run again and the finished ones are not, the combined result
enters the table through check_upgrades.py and external_array.py, and an array with a gap does not enter."""
import csv, json, os, random, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS); sys.path.insert(0, HERE)
import check_submission as cs
import check_upgrades as cu
import long_check as lc
import test_deposit_shards as ds

UP, EXT, LONG = (os.path.join(TOOLS, x) for x in ("check_upgrades.py", "external_array.py", "long_check.py"))
WEB = "https://zenodo.org/records/1/files/"
OVER = "- over_budget: over the budget of this request; the entry stays SCREENED\n"


def empty_table(td):
    """the lists of table/ that the checks read (references and the like), and the table itself without its rows"""
    for f in os.listdir(os.path.join(REPO, "table")):
        if f.endswith((".csv", ".py")):
            shutil.copy(os.path.join(REPO, "table", f), td)
    for f in ("ca_table.csv", "MANIFEST.csv", "EXTERNAL.csv", "derived.csv", "ca_frame.csv"):
        path = os.path.join(td, f)
        with open(path, encoding="utf-8", newline="") as fh:
            header = fh.readline()
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(header)


def main():
    fails = 0

    def check(name, ok, info=""):
        nonlocal fails
        print("%s: %s" % (name, "PASS" if ok else "FAIL"))
        if not ok:
            fails += 1; print("   ", str(info)[-900:])

    rng = random.Random(5)
    os.environ["CA_TOOLS_MERGED"] = "1"          # as in table-page.yml
    with tempfile.TemporaryDirectory(prefix="long-") as d:
        place, files, state = os.path.join(d, "repo"), os.path.join(d, "files"), os.path.join(d, "long")
        td, subs = os.path.join(place, "table"), os.path.join(place, "submissions")
        os.makedirs(td); os.makedirs(subs); os.makedirs(files)
        empty_table(td)
        git = lambda *a: subprocess.run(["git", "-C", place, "-c", "user.name=T", "-c", "user.email=t@example.org"] + list(a), check=True, stdout=subprocess.DEVNULL)
        git("init", "-q"); git("add", "."); git("commit", "-q", "-m", "x")
        exe = os.path.join(d, "ca_verify")
        subprocess.check_call(["cc", "-O2", "-pthread", "-o", exe, os.path.join(REPO, "ca_verify.c")])
        subprocess.check_call(["cc", "-O2", "-pthread", "-o", os.path.join(d, "ca_crosscheck"), os.path.join(TOOLS, "ca_crosscheck.c")])

        def rows():
            return list(csv.DictReader(open(os.path.join(td, "ca_table.csv"), newline="")))

        def wide(gap=False):
            """27 rows, 4 columns, strength 2 over 3 symbols, with its rows in random order; gap: one pair missing"""
            r = [x for _ in range(3) for x in ds.oa9(rng)]
            if gap:
                r = [x if x[:2] != [0, 0] else [0, 1] + x[2:] for x in r]
            return r

        def screened(slug, claims):
            """the claims as SCREENED rows of a deposit, and the request that table-page.yml queues for them"""
            header = list(csv.reader(open(os.path.join(td, "ca_table.csv"))))[0]
            for c in claims:
                row = dict.fromkeys(header, "")
                row.update(t=c["t"], v=c["v"], k=c["k"], N=c["N"], tier="SCREENED", source_id="S7", source_detail="test",
                           array_sha256=c["sha256"], verify_stamp="screen", entered="2026-12-26", construction="test array",
                           builds_on="oa-bush1952", notes="credit: Test Person; from submissions/%s/external.csv" % slug)
                with open(os.path.join(td, "ca_table.csv"), "a", newline="") as f:
                    csv.DictWriter(f, header, lineterminator="\n").writerow(row)
                with open(os.path.join(td, "EXTERNAL.csv"), "a", newline="") as f:
                    csv.writer(f, lineterminator="\n").writerow([c["sha256"], c["t"], c["v"], c["k"], c["N"], 1, WEB + c["location"][6:], "screened", "test", "screen"])
            sub = os.path.join(subs, slug + "-exact"); os.makedirs(sub)
            with open(os.path.join(sub, "upgrade.csv"), "w") as f:
                f.write("kind,sha256,credit,notes\n" + "".join("array,%s,Test Person,\n" % c["sha256"] for c in claims))
            with open(os.path.join(sub, "NOT_APPLIED.md"), "w") as f:
                f.write("# Not added to the table\n\n" + OVER)
            return sub

        def parts(x, only=None):
            """run the parts still to run (or only these) as long-check.yml does, and return their folder"""
            out = tempfile.mkdtemp(dir=d)
            sub, plan = os.path.join(subs, x["slug"]), os.path.join(state, x["sha"][:12], "plan.json")
            for task in only or json.loads(call("batch", x["sha"][:12])[1]):
                rc, txt = ds.run([UP, sub, "--run", plan, "--task", task, "--out", out, "--threads", "1", "--local-root", files, "--table-dir", td])
                assert rc == 0, txt
            return out

        def call(*a):
            return ds.run([LONG] + list(a) + ["--root", place, "--state", state])

        def planned(x):
            """the plan, cut into two parts for the first checker and two for the second"""
            rc, txt = call("plan", x["sha"][:12])
            path = os.path.join(state, x["sha"][:12], "plan.json")
            doc = json.load(open(path)); e = doc["entries"][0]
            e["shards"] = e["second"]["shards"] = 2
            e["source"]["location"] = e["source"]["location"].replace(WEB, "local:")
            doc["tasks"] = cu.tasks_of([e]); json.dump(doc, open(path, "w"))
            return doc, txt

        # --- an upgrade request with two arrays -------------------------------------------------------------
        a, b = ds.claim(files, "a.txt", wide()), ds.claim(files, "b.txt", wide(gap=True))
        up = screened("test-long", [a, b])
        got = lc.items(place)
        check("both arrays of the request are found, each on its own", {(x["slug"], x["index"], x["sha"]) for x in got}
              == {("test-long-exact", 0, a["sha256"]), ("test-long-exact", 1, b["sha256"])}, got)
        xa, xb = (next(x for x in got if x["sha"] == c["sha256"]) for c in (a, b))
        doc, txt = planned(xa)
        check("a plan of four parts, with the commit all of them run at", doc["tasks"] == ["u0-s0", "u0-s1", "u0-x0", "u0-x1"]
              and len(doc["commit"]) == 40, txt)
        n12 = a["sha256"][:12]
        out = parts(xa, ["u0-s0", "u0-x1"])
        broken = os.path.join(out, "u0-s1.txt")
        text = open(os.path.join(out, "u0-s0.txt")).read()
        open(broken, "w").write(text.replace("u0-s0", "u0-s1").rsplit("# exit", 1)[0])             # stopped half way
        open(os.path.join(out, "u0-x0.txt"), "w").write("# task: u0-x0\n# error: download incomplete\n# exit: 2\n")
        rc, txt = call("collect", n12, "--new", out)
        check("the finished parts are kept, the broken ones are not", txt.split() == ["2", "2"], txt)
        check("only the parts left are run again", json.loads(call("batch", n12)[1]) == ["u0-s1", "u0-x0"])
        rc, txt = call("result", n12)
        check("no verdict while parts are left", rc != 0 and "2 parts are left" in txt, txt)
        rc, txt = call("collect", n12, "--new", out)
        check("a run in which nothing new finished says so", txt.split() == ["0", "2"], txt)
        call("collect", n12, "--new", parts(xa))
        rc, txt = call("plan", n12)
        check("the plan is not made again", json.load(open(os.path.join(state, n12, "plan.json"))) == doc, txt)
        rc, txt = call("result", n12)
        check("all parts there: verified by both checkers", rc == 0 and txt.startswith("verified: ") and "ca_crosscheck" in txt, txt)

        res = os.path.join(state, n12, "result")
        rc, txt = ds.run([UP, up, "--table-dir", td, "--apply-result", res, "--apply", "--out", os.path.join(d, "o1"), "--local-root", files])
        ver = [r for r in rows() if r["tier"] == "VERIFIED" and r["array_sha256"] == a["sha256"]]
        check("the array enters as VERIFIED with its credit, the other one is not touched", rc == 0 and len(ver) == 1
              and "credit: Test Person" in ver[0]["notes"], txt)
        check("the folder keeps its note while an array waits", call("settle", "test-long-exact")[1] == ""
              and os.path.exists(os.path.join(up, "NOT_APPLIED.md")))
        check("the array entered is off the list", [x["sha"] for x in lc.items(place)] == [b["sha256"]])

        planned(xb); b12 = b["sha256"][:12]
        call("collect", b12, "--new", parts(xb))
        rc, txt = call("result", b12)
        check("an array with a gap: failed", txt.startswith("failed: "), txt)
        before = open(os.path.join(td, "ca_table.csv")).read()
        rc, txt = ds.run([UP, up, "--table-dir", td, "--apply-result", os.path.join(state, b12, "result"), "--apply",
                          "--out", os.path.join(d, "o2"), "--local-root", files])
        check("it does not enter", rc == 1 and open(os.path.join(td, "ca_table.csv")).read() == before, txt)
        open(os.path.join(d, "why.txt"), "w").write("a gap")
        rc, txt = call("refuse", b12, "--why", os.path.join(d, "why.txt"))
        check("and is not checked again", rc == 0 and not lc.items(place)
              and "did not pass: " + b12 in open(os.path.join(up, "NOT_APPLIED.md")).read(), txt)

        # --- a result that was changed ----------------------------------------------------------------------
        p = os.path.join(res, "tasks", "u0-s1.txt"); keep = open(p).read()
        os.remove(p)
        c = ds.claim(files, "c.txt", wide()); up2 = screened("test-long-2", [c])
        xc = lc.items(place)[0]; planned(xc); c12 = c["sha256"][:12]
        call("collect", c12, "--new", parts(xc)); call("result", c12)
        rc2 = os.path.join(state, c12, "result")
        os.remove(os.path.join(rc2, "tasks", "u0-x1.txt"))
        rc, txt = ds.run([UP, up2, "--table-dir", td, "--apply-result", rc2, "--apply", "--out", os.path.join(d, "o3"), "--local-root", files])
        check("a result with a part missing is refused when it is entered", rc == 1 and "the shard outputs say incomplete" in txt, txt)

        # --- claims of a deposit left out as too large ------------------------------------------------------
        two = lambda: ds.oa9(rng) + ds.oa9(rng)          # 18 rows: a tie with the arrays above would not enter
        e, f, g = (ds.claim(files, n, two()) for n in ("e.txt", "f.txt", "g.txt"))
        sub = os.path.join(subs, "test-left"); os.makedirs(sub)
        with open(os.path.join(sub, "external.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=ds.ea.EXT_CLAIMS_HEADER, lineterminator="\n"); w.writeheader(); w.writerows([e, f, g])
        note = os.path.join(sub, "NOT_APPLIED.md")
        open(note, "w").write("claim 1: x\n  LEFT OUT download incomplete: 0 of 9 bytes\nclaim 2: y\nnote: builds_on: z\n"
                              "  LEFT OUT too large to screen here: 1 of 20 windows done in the time per array\nclaim 3: z\n  PASS verified\n")
        want = [x for x in lc.items(place) if x["slug"] == "test-left"]
        check("of a deposit, the claim left out as too large is taken, and no other", [(x["index"], x["sha"], x["kind"]) for x in want]
              == [(1, f["sha256"], "deposit")], want)
        planned(want[0]); f12 = f["sha256"][:12]
        call("collect", f12, "--new", parts(want[0])); call("result", f12)
        rc, txt = ds.run([EXT, sub, "--table-dir", td, "--ca-verify", exe, "--threads", "1", "--budget-minutes", ds.TINY,
                          "--local-root", files, "--exact-result", os.path.join(state, f12, "result"), "--apply"])
        new = [r for r in rows() if "from submissions/test-left/external.csv" in r["notes"]]
        check("it enters as VERIFIED, the other claims are left as they are", rc == 0 and [(r["array_sha256"], r["tier"]) for r in new]
              == [(f["sha256"], "VERIFIED")], txt)

        # --- the larger ones --------------------------------------------------------------------------------
        for dims in ((741310, 5, 90, 10), (763880, 5, 100, 10), (8060, 3, 10000, 10), (48528, 3, 3120, 20)):
            N, t, k, v = dims
            p = cu.exact_plan(N, t, v, k, True, lc.budget())
            check("CA(%d; %d, %d, %d) can be checked in full, in %d parts" % (dims + (p["shards"] + p["second"]["shards"],)),
                  p["exact"] and lc.size(p) <= lc.MAX_CORE_HOURS)

        # --- which artifacts count --------------------------------------------------------------------------
        def art(i, **kw):
            r = dict(id=i, name="long-state-x", expired=False, created_at="2026-12-26T0%d:00:00Z" % i,
                     workflow_run=dict(id=i, head_branch="main", repository_id=1, head_repository_id=1))
            r["workflow_run"].update({k: x for k, x in kw.items() if k in r["workflow_run"]})
            r.update({k: x for k, x in kw.items() if k in ("expired",)}); return r
        arts = [art(1), art(2), art(3, head_repository_id=9), art(4, head_branch="other"), art(5, expired=True), art(6)]
        runs = {1: ".github/workflows/long-check.yml", 2: ".github/workflows/long-check.yml", 6: ".github/workflows/other.yml"}
        took = []

        def fake(*a):
            if a[0] == "run":
                took.append(a[2]); return ""
            if "artifacts?" in a[1]:
                return json.dumps(dict(artifacts=arts))
            return json.dumps(dict(path=runs[int(a[1].rsplit("/", 1)[1])], event="workflow_dispatch"))
        real, lc.gh = lc.gh, fake
        try:
            check("the newest artifact of this workflow on main counts, not one of a fork, a branch or another workflow",
                  lc.fetch("o/r", "long-state-x", d) and took == ["2"], took)
        finally:
            lc.gh = real
    print("%s" % ("long check: all passed" if not fails else "%d FAILED" % fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
