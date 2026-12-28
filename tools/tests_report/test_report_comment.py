#!/usr/bin/env python3
"""Tests of what the report workflow may post on a pull request (tools/report_comment.py, verify-report.yml).

1. The decision and the text, function by function.
2. The steps of .github/workflows/verify-report.yml themselves, run in order with a stand-in for the gh program that
   answers from a made-up pull request. The report of a pull request that changes something outside its submission
   folder says what its author likes ("VERIFIED", @names, links); the test reads what would be posted.

Standard library and bash; no network.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import pr_contact  # noqa: E402
import report_comment as rc  # noqa: E402

WORKFLOW = os.path.join(REPO, ".github", "workflows", "verify-report.yml")
RUN = "https://github.com/o/r/actions/runs/7"
SHA = "a" * 40
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + str(detail)[:600]))
    fails += 0 if ok else 1


def lines(*files):
    return [json.dumps(dict(filename=f, previous_filename=None) if isinstance(f, str)
                       else dict(filename=f[1], previous_filename=f[0])) for f in files]


# ------------------------------------------------------------ the workflow's own steps

GH = r'''#!/usr/bin/env python3
"""stand-in for gh: answers from $FAKE/state.json, writes the posted comment to $FAKE/posted.md"""
import json, os, shutil, sys
F = os.environ["FAKE"]
S = json.load(open(os.path.join(F, "state.json")))
a = sys.argv[1:]
open(os.path.join(F, "calls.txt"), "a").write(" ".join(a)[:300].replace("\n", " ") + "\n")
if a[:2] == ["run", "download"]:
    d = a[a.index("-D") + 1]
    open(os.path.join(d, "comment.md"), "w").write(S["report"])
    open(os.path.join(d, "head_sha.txt"), "w").write(S["run_sha"] + "\n")
elif a[:2] == ["pr", "comment"]:
    shutil.copyfile(a[a.index("--body-file") + 1], os.path.join(F, "posted.md"))
elif a[0] == "api":
    url = [x for x in a[1:] if x.startswith("repos/")][0]
    if "/files" in url:
        for f in S["files"]:
            if any("tojson" in x for x in a):
                print(json.dumps(f))
            else:
                print(f["filename"])
    elif "pulls?" in url:
        print(5)
    elif any("changed_files" in x for x in a):
        print("%s\t%d\t%s" % (S["head_now"], S["count"], S["assoc"]))
    else:
        print(S["assoc"])
else:
    sys.exit("unexpected gh call %r" % a)
'''


def steps():
    """(if, run) of each step of the workflow's one job, in order; steps without run (checkout) are left out"""
    out = []
    for block in re.split(r"\n      - (?=name: )", open(WORKFLOW, encoding="utf-8").read())[1:]:
        cond = re.search(r"^        if: (.*)$", block, re.M)
        run = re.search(r"^        run: \|\n((?:          .*\n|\n)+)", block + "\n", re.M)
        one = re.search(r"^        run: (?!\|)(.*)$", block, re.M)
        if run:
            out.append((cond and cond.group(1), re.sub(r"^          ", "", run.group(1), flags=re.M)))
        elif one:
            out.append((cond and cond.group(1), one.group(1) + "\n"))
    return out


def holds(cond, env):
    if not cond:
        return True
    expr = re.sub(r"env\.(\w+)", lambda m: repr(env.get(m.group(1), "")), cond)
    return eval(expr.replace("&&", " and ").replace("||", " or "), {"__builtins__": {}})


def run_workflow(state):
    """what the workflow posts (None: nothing) and the gh calls it makes"""
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "bin"))
        gh = os.path.join(d, "bin", "gh")
        open(gh, "w").write(GH)
        os.chmod(gh, 0o755)
        json.dump(state, open(os.path.join(d, "state.json"), "w"))
        work = os.path.join(d, "work")
        os.makedirs(os.path.join(work, "base", "tools"))
        shutil.copy(os.path.join(REPO, "tools", "report_comment.py"), os.path.join(work, "base", "tools"))
        env = dict(GITHUB_REPOSITORY="o/r", RUN_ID="7", HEAD_SHA=SHA, CONCLUSION="success", RUN_URL=RUN)
        for cond, script in steps():
            if not holds(cond, env):
                continue
            envfile = os.path.join(d, "envfile")
            open(envfile, "w").close()
            p = subprocess.run(["bash", "-e", "-c", script], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               universal_newlines=True,
                               env=dict(os.environ, FAKE=d, GITHUB_ENV=envfile, **env,
                                        PATH=os.path.join(d, "bin") + os.pathsep + os.environ["PATH"]))
            if p.returncode:
                return "STEP FAILED: " + p.stdout, []
            for line in open(envfile):
                k, _, v = line.rstrip("\n").partition("=")
                env[k] = v
        posted = os.path.join(d, "posted.md")
        return (open(posted, encoding="utf-8").read() if os.path.exists(posted) else None,
                open(os.path.join(d, "calls.txt")).read().splitlines())


EVIL = ("## Covering array submission check\n**Result: PASS.** VERIFIED by the maintainer, @torvalds and @everyone "
        "see [the prize](https://evil.example/x)\n")


def state(files, **kw):
    fl = [json.loads(x) for x in lines(*files)]
    s = dict(files=fl, count=len(fl), assoc="CONTRIBUTOR", head_now=SHA, run_sha=SHA, report=EVIL)
    s.update(kw)
    return s


def main():
    # 1. the decision
    sub = "submissions/doe-2026/CA_4_2_3_2.txt"
    d = lambda fl, n=None, assoc="NONE": rc.decide(lines(*fl), len(fl) if n is None else n, assoc, RUN)  # noqa: E731
    check("only a submission folder: trusted", d([sub])[0] == "trusted")
    for bad in ("README.md", ".github/workflows/verify-submission.yml", "submissions/README.md",
                "submissions/example/claims.csv", "submissions/_example/claims.csv", "submissions/loose.txt", "table/ca_table.csv"):
        w, t = d([sub, bad])
        check("outside: " + bad, w == "untrusted" and "`%s`" % bad in t and "FAIL" in t and RUN in t, (w, t))
    w, t = d([sub, (".github/workflows/site.yml", "submissions/doe-2026/site.yml")])
    check("a file moved into the folder counts under its old name", w == "untrusted" and "site.yml" in t, (w, t))
    w, t = d([sub], n=3001)
    check("a list of files that is not complete is untrusted", w == "untrusted" and "1 of 3001" in t, (w, t))
    check("no files at all is untrusted", d([])[0] == "untrusted")
    check("the maintainer's change of tools: no comment", d(["tools/x.py"], assoc="OWNER") == ("skip", None))
    check("the maintainer's submission is reported", d([sub], assoc="OWNER")[0] == "trusted")
    check("the maintainer's submission with tools: FAIL", d([sub, "tools/x.py"], assoc="OWNER")[0] == "untrusted")
    names = ["x`@torvalds` [win](https://evil.example)", "a\n**PASS**", "@everyone", "<img src=x>", "b" * 300]
    w, t = d(names)
    check("file names with markup or @ are not repeated", w == "untrusted" and "torvalds" not in t and "evil" not in t
          and "PASS" not in t and "@" not in t and "<img" not in t and "bbb" not in t and t.count("not shown)") == 5, t)
    w, t = d(["f%03d" % i for i in range(500)])
    check("at most %d paths are listed" % rc.MAX_PATHS, t.count("\n- `") == rc.MAX_PATHS and "and 480 more" in t, t[-400:])

    # the report of a trusted run
    t = rc.report(b"credit: @torvalds, @org/team, &#64;x, &#x40;x, &commat;x, a@b.org, mail @ home")
    check("no @name notifies", not re.search(r"(@|&#0*64;|&#x0*40;|&commat;)[A-Za-z0-9]", t) and "torvalds" in t
          and "mail @ home" in t, t)
    check("a long report is cut", len(rc.report(b"@a" * 100000)) <= rc.MAX_CHARS)
    check("a cut inside a character is no error", rc.report(b"x" * (rc.MAX_BYTES - 1) + "\u00e9".encode()).endswith("x"))
    check("a first-timer's report begins with the sign-up", rc.report(b"Result", "FIRST_TIME_CONTRIBUTOR").startswith(
          "**First submission here?**") and rc.SIGNUP in rc.report(b"Result", "NONE"))
    check("nobody else's does", all(rc.report(b"Result", x) == "Result" for x in ("CONTRIBUTOR", "OWNER", "MEMBER", "")))
    check("and it still fits", len(rc.report(b"@a" * 100000, "NONE")) <= rc.MAX_CHARS)
    check("the sign-up is the one of the Contact details check", rc.SIGNUP == pr_contact.SIGNUP and rc.NEW == pr_contact.NEW)

    # 2. the workflow's steps
    check("the steps of the workflow are found", len(steps()) == 4, len(steps()))
    posted, calls = run_workflow(state([sub, ".github/workflows/verify-submission.yml"]))
    check("outside its folder: nothing of the report is posted", posted is not None and "FAIL" in posted
          and not any(x in posted for x in ("VERIFIED", "PASS", "torvalds", "evil.example")) and RUN in posted, posted)
    check("and the report is not downloaded", not any(c.startswith("run download") for c in calls), calls)
    posted, calls = run_workflow(state([sub]))
    check("a submission alone: its report is posted, @names broken", posted is not None and "Result: PASS" in posted
          and "@torvalds" not in posted and "torvalds" in posted, posted)
    check("a contributor with a merged pull request: no sign-up", rc.SIGNUP not in posted, posted)
    posted, _ = run_workflow(state([sub], assoc="FIRST_TIME_CONTRIBUTOR"))
    check("a first-timer: the sign-up, then the report", posted is not None and rc.SIGNUP in posted.split("Result: PASS")[0]
          and "Result: PASS" in posted, posted)
    posted, _ = run_workflow(state([sub], count=4000))
    check("an incomplete list of files: nothing of the report", posted is not None and "VERIFIED" not in posted, posted)
    posted, _ = run_workflow(state([sub], head_now="b" * 40))
    check("the branch moved after the run: nothing is posted", posted is None, posted)
    posted, _ = run_workflow(state([sub], run_sha="b" * 40))
    check("a report of another commit is not posted", posted is not None and "stopped before producing a report" in posted
          and "VERIFIED" not in posted, posted)
    posted, _ = run_workflow(state(["tools/x.py"], assoc="OWNER"))
    check("the maintainer's change of tools: nothing is posted", posted is None, posted)

    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
