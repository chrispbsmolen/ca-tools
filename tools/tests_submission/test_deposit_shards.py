#!/usr/bin/env python3
"""Deposit claims whose full check does not fit the table workflow's budget per array: planned by
check_upgrades.py (kind "deposit"), checked in shards, combined, and entered by external_array.py with
--exact-result. Without a result the submission waits (exit 4, nothing entered); a result whose outcome
does not match its shard outputs is refused; an array shown not to be covering fails (exit 1). Every array is
checked by ca_verify and by ca_crosscheck, in shards or in the table workflow, and enters only when both pass it."""
import contextlib, csv, io, json, os, random, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import external_array as ea
import check_upgrades as cu
import check_submission as cs
import builds_on as bo

TINY = "0.000001"


def oa9(rng):
    rows = [[a, b, (a + b) % 3, (a + 2 * b) % 3] for a in range(3) for b in range(3)]
    rng.shuffle(rows)
    return rows


def write_array(path, rows):
    with open(path, "w") as f:
        f.write("".join(" ".join(map(str, r)) + "\n" for r in rows))


def claim(root, name, rows):
    p = os.path.join(root, name)
    write_array(p, rows)
    _, _, sha, _ = ea.canonicalize_stream(p, 3, p + ".canon")
    return dict(t="2", v="3", k="4", N=str(len(rows)), location="local:" + name, sha256=sha,
                source_detail="test deposit", construction="test array",
                builds_on="oa-bush1952", credit="Test Person", notes="")


def make_sub(base, slug, claims):
    sub = os.path.join(base, "submissions", slug)
    os.makedirs(sub)
    with open(os.path.join(sub, "external.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ea.EXT_CLAIMS_HEADER, lineterminator="\n")
        w.writeheader(); w.writerows(claims)
    return sub


def run(args):
    p = subprocess.run([sys.executable] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


def shards(sub, root, td, out, plan_path, nshards, budget=TINY):
    up = os.path.join(TOOLS, "check_upgrades.py")
    rc, txt = run([up, sub, "--plan", plan_path, "--table-budget-minutes", budget, "--local-root", root, "--table-dir", td])
    assert rc == 0, txt
    doc = json.load(open(plan_path))
    for e in doc["entries"]:
        e["shards"] = nshards
        e["second"]["shards"] = 2          # the second check in shards of its own
    doc["tasks"] = cu.tasks_of(doc["entries"])
    json.dump(doc, open(plan_path, "w"))
    for task in doc["tasks"]:
        rc, txt = run([up, sub, "--run", plan_path, "--task", task, "--out", os.path.join(out, "tasks"),
                       "--threads", "1", "--local-root", root, "--table-dir", td])
        assert rc == 0, txt
    rc, txt = run([up, sub, "--results", plan_path, "--tasks", os.path.join(out, "tasks"), "--out", os.path.join(out, "res")])
    return rc, txt, doc


def enter(sub, root, td, exe, res=None, budget=TINY):
    args = [os.path.join(TOOLS, "external_array.py"), sub, "--table-dir", td, "--ca-verify", exe, "--threads", "1",
            "--budget-minutes", budget, "--local-root", root, "--apply"]
    if res:
        args += ["--exact-result", res]
    return run(args)


def rows_from(td, slug):
    return [r for r in csv.DictReader(open(os.path.join(td, "ca_table.csv"))) if "submissions/%s/external.csv" % slug in r["notes"]]


def _too_large(path, exe):
    with tempfile.TemporaryDirectory() as tmp:
        for stop in (-1.0, 0.0):
            try:
                ea.screen_stream(path, 4, 2, 3, "ab" * 32, exe, 1, 2, 3, stop, tmp)
                return False
            except ea.LeftOut:
                pass
    return True


def main():
    fails = 0
    def check(name, ok, detail=""):
        nonlocal fails
        print("%s: %s" % (name, "PASS" if ok else "FAIL " + detail[-1500:]))
        fails += not ok
    rng = random.Random(11)
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "deposit"); os.makedirs(root)
        td = os.path.join(d, "table"); os.makedirs(td)
        for fn, hdr, rows in (("ca_table.csv", cs.TABLE_HEADER, []), ("EXTERNAL.csv", ea.EXTERNAL_HEADER, []),
                              ("references.csv", bo.HEADER, [["oa-bush1952", r"\bbush\b", "K. A. Bush, Orthogonal arrays of "
                                                             "index unity, Ann. Math. Statist. 23 (1952) 426-434", ""]])):
            with open(os.path.join(td, fn), "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n"); w.writerow(hdr); w.writerows(rows)
        exe = os.path.join(d, "ca_verify")
        subprocess.run(["cc", "-O3", "-pthread", "-o", exe, os.path.join(REPO, "ca_verify.c")], check=True)
        subprocess.run(["cc", "-O3", "-pthread", "-o", os.path.join(d, "ca_crosscheck"),
                        os.path.join(REPO, "tools", "ca_crosscheck.c")], check=True)

        def env(fn, name):
            m = re.search(r'^  %s: "([^"]+)"' % name, open(os.path.join(REPO, ".github", "workflows", fn)).read(), re.M)
            return m and m.group(1)
        same = (env("table-page.yml", "THREADS") == env("certificate-check.yml", "TABLE_THREADS") == str(ea.TABLE_THREADS)
                and float(env("table-page.yml", "BUDGET_MINUTES")) == float(env("certificate-check.yml", "TABLE_BUDGET_MINUTES"))
                == ea.TABLE_BUDGET_MINUTES)
        check("table-page.yml, certificate-check.yml and external_array.py use the same budget per array", same)
        check("deferred under a tiny budget", ea.deferred(9, 2, 3, 4, 2, 1e-4))
        check("not deferred under the table budget", not ea.deferred(9, 2, 3, 4))

        good = [claim(root, "a.txt", oa9(rng)), claim(root, "b.txt", oa9(rng))]
        sub = make_sub(d, "test-deposit-good", good)
        rc, txt = enter(sub, root, td, exe)
        check("no result yet: waiting, exit 4", rc == 4 and "WAITING" in txt, txt)
        check("no result yet: nothing entered", not rows_from(td, "test-deposit-good"))

        out = os.path.join(d, "good")
        rc, txt, doc = shards(sub, root, td, out, os.path.join(d, "good.json"), 3)
        check("plan of kind deposit, every claim deferred, 3 shards each",
              doc["kind"] == "deposit" and len(doc["entries"]) == 2 and len(doc["tasks"]) == 10, json.dumps(doc)[:500])
        check("shards combined: both claims verified", rc == 0 and txt.count("(VERIFIED)") == 2, txt)

        # what the shards of the two checkers prove together (check_upgrades.decide)
        e0 = doc["entries"][0]
        texts = dict(cu.read_tasks(os.path.join(out, "tasks"), 0))
        cross = {n: x for n, x in texts.items() if "-x" in n}
        first = {n: x for n, x in texts.items() if "-s" in n}
        gap = {n: re.sub(r"^CROSSCHECK VERIFIED( \(.*?\)): .*all (\d+) column sets.*$",
                         r"CROSSCHECK GAPS\1: 1 of \2 column sets have gaps (1 missing tuples total)", x, flags=re.M)
               for n, x in cross.items()}
        def dec(*parts, entry=e0):
            return cu.decide(entry, [x for p in parts for x in p.values()])
        check("both checkers prove it: verified, and the text names both", dec(first, cross)[0] == "verified"
              and "ca_verify" in dec(first, cross)[1] and "ca_crosscheck" in dec(first, cross)[1], str(dec(first, cross)))
        check("the first checker alone: incomplete", dec(first)[0] == "incomplete")
        check("the second checker alone: incomplete", dec(cross)[0] == "incomplete")
        check("a shard of the second check missing: incomplete", dec(first, dict(list(cross.items())[1:]))[0] == "incomplete")
        check("the second check finds a gap: failed, the checkers disagree",
              dec(first, gap)[0] == "failed" and "THE TWO CHECKERS DISAGREE" in dec(first, gap)[1], str(dec(first, gap)))
        check("the first check's shards passed off as the second's: incomplete", dec(first, {
            n: x.replace("# kind: array", "# kind: array\n# checker: ca_crosscheck") for n, x in first.items()})[0] == "incomplete")
        check("a plan without a second check (made before 2026-12-24): incomplete",
              dec(first, cross, entry={k: x for k, x in e0.items() if k != "second"})[0] == "incomplete")

        bad_res = os.path.join(d, "tampered")
        shutil.copytree(os.path.join(out, "res"), bad_res)
        r = json.load(open(os.path.join(bad_res, "result.json")))
        r["entries"][0]["outcome"] = "incomplete"
        json.dump(r, open(os.path.join(bad_res, "result.json"), "w"))
        rc, txt = enter(sub, root, td, exe, bad_res)
        check("result that disagrees with its shard outputs: refused", rc not in (0, 4) and "the result says incomplete" in txt and not rows_from(td, "test-deposit-good"), txt)

        rc, txt = enter(sub, root, td, exe, os.path.join(out, "res"))
        got = rows_from(td, "test-deposit-good")
        check("entered with the result: exit 0, two VERIFIED rows", rc == 0 and len(got) == 2
              and all(x["tier"] == "VERIFIED" and "certificate-check.yml" in x["notes"] for x in got), txt)

        broken = oa9(rng); broken[0] = list(broken[1])
        sub2 = make_sub(d, "test-deposit-broken", [claim(root, "c.txt", broken)])
        out2 = os.path.join(d, "broken")
        rc, txt, _ = shards(sub2, root, td, out2, os.path.join(d, "broken.json"), 2)
        check("array with a gap: the shard check fails it", rc == 1 and "NOT A COVERING ARRAY" in txt, txt)
        rc, txt = enter(sub2, root, td, exe, os.path.join(out2, "res"))
        check("array with a gap: not entered, exit 1", rc == 1 and "NOT A COVERING ARRAY" in txt and not rows_from(td, "test-deposit-broken"), txt)

        small, large = oa9(rng), oa9(rng) * 100000
        lo, hi = (max(cs.predict_verify_seconds(len(x), 2, 3, 4, 1, w) for w in (False, True)) for x in (small, large))
        mid = "%.9f" % ((lo + hi) / 2 / cs.FULL_FRACTION / 60)
        mixed = [claim(root, "d.txt", small), claim(root, "e.txt", large)]
        sub3 = make_sub(d, "test-deposit-mixed", mixed)
        out3 = os.path.join(d, "mixed")
        up = os.path.join(TOOLS, "check_upgrades.py")
        plan3 = os.path.join(d, "mixed.json")
        rc, txt = run([up, sub3, "--plan", plan3, "--table-budget-minutes", mid, "--table-threads", "1", "--local-root", root, "--table-dir", td])
        doc = json.load(open(plan3)) if rc == 0 else {}
        check("first claim fits the table workflow, second is planned: one entry, index 1, a task for each checker",
              rc == 0 and [e["index"] for e in doc["entries"]] == [1] and doc["tasks"] == ["u1-s0", "u1-x0"], txt)
        rc, txt = run([up, sub3, "--run", plan3, "--task", "u1-s0", "--out", os.path.join(out3, "tasks"),
                       "--threads", "1", "--local-root", root, "--table-dir", td])
        check("the task of the second claim runs when an earlier claim is not in the plan", rc == 0, txt)
        rc, txt = run([up, sub3, "--results", plan3, "--tasks", os.path.join(out3, "tasks"), "--out", os.path.join(out3, "one")])
        rep = open(os.path.join(out3, "one", "report.md")).read()
        check("ca_verify alone does not enter it: incomplete", "(VERIFIED)" not in rep
              and "second check (ca_crosscheck) did not come to a verdict" in rep, rep)
        rc, txt = run([up, sub3, "--run", plan3, "--task", "u1-x0", "--out", os.path.join(out3, "tasks"),
                       "--threads", "1", "--local-root", root, "--table-dir", td])
        check("the second check of the second claim runs", rc == 0, txt)
        rc, txt = run([up, sub3, "--results", plan3, "--tasks", os.path.join(out3, "tasks"), "--out", os.path.join(out3, "res")])
        check("its shard checked the array of its own row: verified", rc == 0 and txt.count("(VERIFIED)") == 1, txt)

        # an array that is not deferred is checked twice in the table workflow itself
        def fake(text, code):
            p = os.path.join(d, "fake_crosscheck")
            with open(p, "w") as f:
                f.write("#!/bin/sh\necho '%s'\nexit %d\n" % (text, code))
            os.chmod(p, 0o755)
            return p
        sub4 = make_sub(d, "test-deposit-direct", [claim(root, "g.txt", oa9(rng))])
        with open(os.path.join(td, "ca_table.csv"), "w", newline="") as f:     # an empty table: not a tie
            csv.writer(f, lineterminator="\n").writerow(cs.TABLE_HEADER)
        def direct(cross=None):
            rc, txt = run([os.path.join(TOOLS, "external_array.py"), sub4, "--table-dir", td, "--ca-verify", exe, "--threads",
                           "1", "--budget-minutes", "15", "--local-root", root, "--apply"]
                          + (["--crosscheck", cross] if cross else []))
            return rc, txt, rows_from(td, "test-deposit-direct")
        rc, txt, got = direct(fake("CROSSCHECK GAPS: 1 of 6 column sets have gaps (1 missing tuples total)", 1))
        check("the second check disagrees: exit 1, nothing entered", rc == 1 and "THE TWO CHECKERS DISAGREE" in txt and not got, txt)
        rc, txt, got = direct(fake("CROSSCHECK ERROR: out of memory", 2))
        check("the second check cannot run: exit 5, nothing entered, not the array's fault",
              rc == 5 and "says nothing against the array" in txt and not got, txt)
        rc, txt, got = direct()
        check("both checkers agree: entered VERIFIED, and the row names both", rc == 0 and len(got) == 1
              and got[0]["tier"] == "VERIFIED" and "checked exactly by ca_verify and ca_crosscheck" in got[0]["notes"], txt)

        # a claim whose check cannot be finished is left out and the others enter; a claim that fails keeps all out
        def entry(sub, td=td):
            rc, txt = run([os.path.join(TOOLS, "external_array.py"), sub, "--table-dir", td, "--ca-verify", exe, "--threads",
                           "1", "--budget-minutes", "15", "--local-root", root, "--apply"])
            return rc, txt, rows_from(td, os.path.basename(sub))
        def empty():
            with open(os.path.join(td, "ca_table.csv"), "w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerow(cs.TABLE_HEADER)
        empty()
        two = [claim(root, "h.txt", oa9(rng)), claim(root, "i.txt", oa9(rng) + [[0, 0, 0, 0]])]
        two[1]["N"] = "10"
        late = dict(two[1])
        def left(ctx_claims, name, stub):
            """external_array.main in this process, with the second download failing as the stub says"""
            sub = make_sub(d, name, ctx_claims) if not os.path.isdir(os.path.join(d, "submissions", name)) else os.path.join(d, "submissions", name)
            real = ea.download
            ea.download = lambda loc, tmp, lr=None: stub(loc) or real(loc, tmp, lr)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc = ea.main([sub, "--table-dir", td, "--ca-verify", exe, "--threads", "1", "--budget-minutes", "15",
                                  "--local-root", root, "--apply"])
            finally:
                ea.download = real
            return rc, buf.getvalue(), rows_from(td, name)
        def refuse(loc):
            if loc.endswith("h.txt"): raise ea.DownloadFault("download incomplete: 0 of 9 bytes")
        rc, txt, got = left(two, "test-deposit-left", refuse)
        check("a download that never arrives: left out, the other array enters, exit 6", rc == 6 and len(got) == 1
              and got[0]["array_sha256"] == late["sha256"] and "1 claim left out, which says nothing against the arrays: claim 1, CA(9; 2, 4, 3)" in txt, txt)
        rc, txt = run([up, os.path.join(d, "submissions", "test-deposit-left"), "--plan", os.path.join(d, "left.json"),
                       "--table-budget-minutes", TINY, "--local-root", root, "--table-dir", td])
        check("checked again: only the array left out is planned", rc == 0
              and [e["index"] for e in json.load(open(os.path.join(d, "left.json")))["entries"]] == [0], txt)
        rc, txt, got = left(two, "test-deposit-left", refuse)
        check("left out again: nothing new enters, exit 6", rc == 6 and len(got) == 1 and "Applied" not in txt, txt)
        rc, txt, got = left(two, "test-deposit-left", lambda loc: None)
        check("checked again and delivered: the array left out enters too, the other is passed over", rc == 0 and len(got) == 2
              and "IN THE TABLE already" in txt, txt)
        empty()
        brk = oa9(rng); brk[0] = list(brk[1])
        rc, txt, got = left(two[:1] + [claim(root, "j.txt", brk)], "test-deposit-left-bad", refuse)
        check("one left out and one not covering: nothing enters, exit 1", rc == 1 and not got, txt)
        check("too large to screen in the time: left out, not failed", _too_large(os.path.join(root, "h.txt"), exe))
        check("a second check too slow for the table workflow defers the claim",
              cs.predict_verify_seconds(288, 4, 2, 1000, 2) < cs.FULL_FRACTION * 900 and ea.deferred(288, 4, 2, 1000))
    # a claim whose numbers are no size of an array (a typing error) takes no checking time and is left to the check
    # that names the error: it must never stop the program (it did on 2026-12-24, for k below t)
    odd = [(100, 3, 2, 2), (100, 6, 2, 3), (100, 3, 2, 1), (100, 3, 2, 0), (100, 0, 2, 5), (100, -1, 2, 5), (0, 2, 2, 5),
           (100, 2, 1, 5), (100, 2, 300, 5), (100, 2, 2, 10 ** 12), (100, 40, 2, 50)]
    good = (9, 2, 3, 4)
    dims = [cs.claim_dims(dict(zip(("N", "t", "v", "k"), map(str, d)))) for d in odd + [good]]
    check("sizes that cannot be are left out of the time estimate", dims == [None] * len(odd) + [good]
          and cs.overflow_indices(dims, 2, 900) == set(), str(dims))
    check("sizes that cannot be are not deferred", not any(cs.sharded_after_merge(*d, 2, 900) or ea.deferred(*d) for d in odd))
    print("deposit shards: %s" % ("all passed" if not fails else "%d failed" % fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
