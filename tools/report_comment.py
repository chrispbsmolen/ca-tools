#!/usr/bin/env python3
"""report_comment - what verify-report.yml may post on a pull request.

A pull request runs its own copy of verify-submission.yml, so the report of that run can be trusted only when the
pull request changes nothing outside submissions/<slug>/. When it does change something else, everything its run
wrote is the author's text, and none of it is posted: the comment is a fixed FAIL message, the paths, and a link
to the run. The report is then not even downloaded.

  report_comment.py paths FILES --count N --assoc ASSOC --run-url URL --out comment.md
        FILES: one JSON object per line, filename and previous_filename, from the API's list of the pull request's
        files. N: the number of changed files the API gives for the pull request itself. Prints one word:
          skip       the maintainer's own pull request that changes no submission: no comment
          trusted    only submission folders changed: the report of the run may be posted
          untrusted  anything else, or a list that is not complete: the comment is in --out
  report_comment.py report FILE --assoc ASSOC --out comment.md
        the report of a trusted run, cut to MAX_BYTES, in which no @name notifies anybody. When ASSOC, GitHub's
        author_association, says the author has no merged pull request here, the link to the contributor sign-up
        comes first (since 2026-12-25; before, only the log of the Contact details check had it)

Standard library only. Tests: tools/tests_report/test_report_comment.py.
"""
import argparse
import json
import re
import sys

MAX_BYTES = 60000        # GitHub takes a comment of at most 65,536 characters
MAX_CHARS = 65000
MAX_PATHS = 20
INSIDE = re.compile(r"submissions/[^/]+/.")
DOCUMENTS = ("submissions/README.md", "submissions/_example/", "submissions/example/")
# the contributor sign-up of tools/pr_contact.py, and the associations that get it (this workflow checks out this file only)
SIGNUP = "https://docs.google.com/forms/d/e/1FAIpQLSdDRHzErA-mZHYkOq7RYRXo2Dp3WdFUqzsNWoMQBjatKS1fVA/viewform"
NEW = {"FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"}
WELCOME = ("**First submission here?** Please fill in the [contributor sign-up](%s) once, so the maintainer can reach you. "
           "Your email stays private and is never published. If you have done this already, there is nothing to do.\n\n" % SIGNUP)
PLAIN = re.compile(r"[A-Za-z0-9._/+-]{1,200}")


def is_submission(path):
    """a path inside a submission folder (not the README or the example, which are documents)"""
    return bool(INSIDE.match(path)) and not path.startswith(DOCUMENTS)


def paths_of(lines):
    """every path the changes touch: a renamed file counts under its old name too"""
    out = []
    n = 0
    for line in lines:
        if not line.strip():
            continue
        d = json.loads(line)
        n += 1
        out += [p for p in (d["filename"], d.get("previous_filename")) if p]
    return n, out


def shown(path):
    """a path as the comment shows it. A file name is the author's text too, so an unusual one is not repeated."""
    return "`%s`" % path if PLAIN.fullmatch(path) else "(a path with unusual characters, not shown)"


def decide(lines, count, assoc, run_url):
    """(word, comment or None)"""
    n, paths = paths_of(lines)
    complete = n == count
    if assoc == "OWNER" and complete and not any(is_submission(p) for p in paths):
        return "skip", None
    bad = sorted({p for p in paths if not is_submission(p)})
    if complete and paths and not bad:
        return "trusted", None
    L = ["## Covering array submission check", ""]
    if bad:
        L += ["**FAIL.** A submission pull request may only add files under `submissions/<slug>/`. "
              "These paths are outside it:", ""]
        L += ["- " + shown(p) for p in bad[:MAX_PATHS]]
        if len(bad) > MAX_PATHS:
            L.append("- and %d more" % (len(bad) - MAX_PATHS))
    else:
        L.append("**FAIL.** The list of changed files is not complete (%d of %d), so it is not known whether this pull "
                 "request changes anything outside `submissions/<slug>/`." % (n, count))
    L += ["", "The report of this run is not shown here, because the pull request could have changed the workflow that "
          "wrote it. The run: %s" % run_url, ""]
    return "untrusted", "\n".join(L)


def quiet(text):
    """no @name in the text notifies anybody (a zero-width space after the @, also when it is written as an entity)"""
    return re.sub(r"(@|&#0*64;?|&#[xX]0*40;?|&commat;)(?=[A-Za-z0-9])", "@\u200b", text)


def report(data, assoc=""):
    text = data[:MAX_BYTES].decode("utf-8", errors="ignore")
    return (WELCOME if assoc in NEW else "") + quiet(text)[:MAX_CHARS - len(WELCOME)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("paths")
    p.add_argument("files")
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--assoc", default="")
    p.add_argument("--run-url", required=True)
    p.add_argument("--out", required=True)
    r = sub.add_parser("report")
    r.add_argument("file")
    r.add_argument("--assoc", default="")
    r.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "paths":
        with open(a.files, encoding="utf-8") as f:
            word, text = decide(f, a.count, a.assoc, a.run_url)
        print(word)
    else:
        with open(a.file, "rb") as f:
            text = report(f.read(), a.assoc)
    if text is not None:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
