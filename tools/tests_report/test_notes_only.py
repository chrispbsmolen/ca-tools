#!/usr/bin/env python3
"""Tests of tools/notes_only.py: which pull requests change only the notes of a submission in the table, what the comment
says, and the step of verify-submission.yml that uses it, run in bash with a stand-in for gh. Standard library; no network."""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))
import notes_only as no  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + str(detail)[:700]))
    fails += 0 if ok else 1


def files(*items):
    return [json.dumps(dict(filename=f, status=s)) + "\n" for f, s in items]


def step(name):
    """the script of a step of verify-submission.yml"""
    text = open(os.path.join(REPO, ".github", "workflows", "verify-submission.yml"), encoding="utf-8").read()
    block = [b for b in re.split(r"\n      - (?=name: )", text) if b.startswith("name: " + name)][0]
    return re.sub(r"^          ", "", re.search(r"run: \|\n((?:          .*\n|\n)+)", block + "\n").group(1), flags=re.M)


GH = '''#!/usr/bin/env python3
import json, os, sys
F = json.load(open(os.environ["FAKE"]))
a = " ".join(sys.argv[1:])
if "/files" in a and "tojson" in a:
    print("\\n".join(json.dumps(x) for x in F["files"]))
elif "/files" in a:
    print("\\n".join(x["filename"] for x in F["files"]))
elif a.startswith("api repos/o/r/pulls/349 "):
    print("doe")
else:
    sys.exit("unexpected gh call " + a)
'''


def workflow(d, changed, author="doe", assoc="CONTRIBUTOR"):
    """the two steps that find and check the submissions: (STATUS, comment, slugs given to the checker)"""
    w = tempfile.mkdtemp(dir=d)
    os.symlink(os.path.join(d, "base"), os.path.join(w, "base"))
    for f, s in changed:
        p = os.path.join(w, "pr", f)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("x")
    subprocess.run("git init -q pr && git -C pr add -A && git -C pr -c user.name=x -c user.email=x@x commit -qm x",
                   shell=True, cwd=w, check=True)
    head = subprocess.run(["git", "-C", os.path.join(w, "pr"), "rev-parse", "HEAD"], stdout=subprocess.PIPE,
                          universal_newlines=True).stdout.strip()
    fake = os.path.join(w, "fake.json")
    json.dump(dict(files=[dict(filename=f, status=s) for f, s in changed]), open(fake, "w"))
    env = dict(os.environ, FAKE=fake, PATH=os.path.join(d, "bin") + os.pathsep + os.environ["PATH"], ASSOC=assoc,
               AUTHOR=author, PR="9", HEAD_SHA=head, GITHUB_REPOSITORY="o/r", THREADS="1", BUDGET_MINUTES="1",
               TOTAL_BUDGET_MINUTES="9", SCREEN_THRESHOLD="0", GITHUB_ENV=os.path.join(w, "env"))
    for name in ("Find the submissions changed", "Check each submission"):
        open(env["GITHUB_ENV"], "a").close()
        p = subprocess.run(["bash", "-e", "-c", step(name)], cwd=w, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, universal_newlines=True)
        if p.returncode:
            return "STEP FAILED", p.stdout, ""
        for line in open(env["GITHUB_ENV"]):
            k, _, v = line.rstrip("\n").partition("=")
            env[k] = v
    ran = os.path.join(w, "ran.txt")
    return env["STATUS"], open(os.path.join(w, "comment.md")).read(), open(ran).read().split() if os.path.exists(ran) else []


def main():
    how = "submissions/doe-1/HOW.md"
    for name, fl, want in (
            ("HOW.md changed", [(how, "modified")], ["HOW.md"]),
            ("an array changed too", [(how, "modified"), ("submissions/doe-1/CA_4_2_3_2.txt", "modified")], None),
            ("claims.csv changed too", [(how, "modified"), ("submissions/doe-1/claims.csv", "modified")], None),
            ("a new note", [("submissions/doe-1/MORE.md", "added")], None),
            ("HOW.md removed", [(how, "removed")], None),
            ("a file renamed to a note", [(how, "renamed")], None),
            ("NOT_APPLIED.md", [("submissions/doe-1/NOT_APPLIED.md", "modified")], None),
            ("a note in a subfolder", [("submissions/doe-1/a/HOW.md", "modified")], None),
            ("a name that ends in .md of another folder", [("submissions/doe-12/HOW.md", "modified")], None)):
        got = no.notes_changed(files(*fl), "doe-1")
        check(name, got == want, got)
    t = no.text("doe-1", ["HOW.md"], ["pr-349"], "Doe", lambda n: "doe")
    check("the comment: no arrays changed, and where the submission came from", "No arrays changed" in t and "(#349)" in t
          and "FAIL" not in t and "another GitHub account" not in t, t)
    check("another account is named as such", "another GitHub account than #349" in no.text(
        "doe-1", ["HOW.md"], ["pr-349"], "eve", lambda n: "doe"))
    check("an account that cannot be read says nothing", "another" not in no.text("doe-1", ["HOW.md"], ["pr-349"], "eve", lambda n: ""))

    with tempfile.TemporaryDirectory() as d:
        base = os.path.join(d, "base")
        os.makedirs(os.path.join(base, "table"))
        os.makedirs(os.path.join(base, "tools"))
        os.makedirs(os.path.join(d, "bin"))
        with open(os.path.join(base, "table", "ca_table.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["snapshot_id", "source_detail", "notes"])
            w.writerow(["pr-349", "x", "credit: Doe; submission doe-1"])
            w.writerow(["pr-350", "x", "credit: Doe; submission doe-10; more"])
            w.writerow(["pr-351", "x", "credit: S; submission smolen-1"])
        for s in ("doe-1", "doe-2", "smolen-1"):
            os.makedirs(os.path.join(base, "submissions", s))
            open(os.path.join(base, "submissions", s, "HOW.md"), "w").write("old")
        open(os.path.join(base, "submissions", "ENTERED_BY_MAINTAINER.txt"), "w").write("# none\n")
        os.symlink(os.path.join(REPO, "tools", "notes_only.py"), os.path.join(base, "tools", "notes_only.py"))
        with open(os.path.join(base, "tools", "check_submission.py"), "w") as f:      # a stand-in that always fails
            f.write("import os, sys\ns = os.path.basename(sys.argv[1])\nopen('ran.txt', 'a').write(s + '\\n')\n"
                    "o = sys.argv[sys.argv.index('--out') + 1]\nos.makedirs(o)\nopen(o + '/report.md', 'w').write('CHECKED ' + s + '\\n')\n"
                    "sys.exit(1)\n")
        subprocess.run("git init -q . && git add -A && git -c user.name=x -c user.email=x@x commit -qm x", shell=True,
                       cwd=base, check=True)
        gh = os.path.join(d, "bin", "gh")
        open(gh, "w").write(GH)
        os.chmod(gh, 0o755)
        st, c, ran = workflow(d, [(how, "modified")])
        check("workflow: only the notes of an entered submission: passes, nothing checked",
              st == "0" and not ran and "No arrays changed" in c and "No submission directories" not in c, (st, c, ran))
        st, c, ran = workflow(d, [(how, "modified")], author="eve")
        check("workflow: from another account: the comment says so", st == "0" and "another GitHub account" in c, (st, c))
        st, c, ran = workflow(d, [(how, "modified"), ("submissions/doe-1/claims.csv", "modified")])
        check("workflow: claims.csv too: checked in full", st == "1" and ran == ["doe-1"] and "No arrays" not in c, (st, c, ran))
        st, c, ran = workflow(d, [("submissions/doe-2/HOW.md", "modified")])
        check("workflow: a submission not in the table: checked in full", ran == ["doe-2"] and "No arrays" not in c, (st, c, ran))
        st, c, ran = workflow(d, [(how, "modified"), ("submissions/new-3/HOW.md", "added"), ("submissions/new-3/claims.csv", "added")])
        check("workflow: a new submission beside it is still checked", ran == ["new-3"] and st == "1" and "No arrays changed" in c
              and "CHECKED new-3" in c, (st, c, ran))
        st, c, ran = workflow(d, [(how, "modified"), ("README.md", "modified")])
        check("workflow: a file outside submissions/ still fails", st == "1" and "**FAIL.**" in c, (st, c, ran))
        st, c, ran = workflow(d, [("submissions/smolen-1/HOW.md", "modified")])
        check("workflow: the maintainer's folders still cannot be changed by others", st == "1" and "**FAIL.**" in c, (st, c, ran))
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
