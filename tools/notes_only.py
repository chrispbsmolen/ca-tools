#!/usr/bin/env python3
"""notes_only - which submissions of a pull request change only their notes (verify-submission.yml, since 2026-12-25).

Someone who corrects the credit in the HOW.md of a submission that is already in the table changes no array. Checking
the folder again would only report its arrays as duplicates of themselves, a FAIL. Such a folder is not checked again,
and the comment says that no array changed.

  notes_only.py FILES --base DIR --author LOGIN --out comment.md SLUG...
        FILES: one JSON object per line, filename and status, from the API's list of the pull request's files.
        DIR: a checkout of the base branch. Prints the slugs that change only notes, one per line, and adds the text
        about each to --out.

A folder counts only when it is in the table and every file the pull request changes in it is a .md file directly in the
folder that is there already (status "modified"; NOT_APPLIED.md, which the table workflow writes, does not count). A new,
removed or renamed file, or any other file, and the folder is checked in full as before. When the pull request
comes from another GitHub account than the one that brought the submission, the text says so.

Uses the gh command line for that last question only. Tests: tools/tests_report/test_notes_only.py.
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys

SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,200}")


def notes_changed(lines, slug):
    """the names of the notes the pull request changes in the folder, or None when it changes anything else there"""
    out = []
    for line in lines:
        if not line.strip():
            continue
        d = json.loads(line)
        head = "submissions/%s/" % slug
        if not d["filename"].startswith(head):
            continue
        name = d["filename"][len(head):]
        if d.get("status") != "modified" or not re.fullmatch(r"[A-Za-z0-9._-]+\.md", name) or name == "NOT_APPLIED.md":
            return None
        out.append(name)
    return sorted(out) or None


def entered_by(slug, table):
    """the snapshot_ids of the submission's rows (pr-349, say); empty when it has none"""
    mark = re.compile(r"submission %s([;,]|$)|submissions/%s/constructions\.csv" % (re.escape(slug), re.escape(slug)))
    with open(table, newline="", encoding="utf-8") as f:
        return sorted({r["snapshot_id"] for r in csv.DictReader(f) if mark.search(r["notes"]) or mark.search(r["source_detail"])})


def login_of(number):
    """the account that opened a pull request of this repository, '' when it cannot be read"""
    p = subprocess.run(["gh", "api", "repos/%s/pulls/%d" % (os.environ.get("GITHUB_REPOSITORY", ""), number),
                        "--jq", ".user.login"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def text(slug, names, ids, author, login=login_of):
    prs = [int(x[3:]) for x in ids if re.fullmatch(r"pr-\d+", x)]
    came = " (#%d)" % prs[0] if len(prs) == 1 else ""
    out = ["## Covering array submission check: `%s`" % slug, "",
           "**No arrays changed.** This pull request changes only %s of a submission that is already in the table%s. Its "
           "arrays and its rows stay as they are, so there is nothing to check again. The maintainer reads the change "
           "before merging." % (" and ".join("`%s`" % n for n in names), came), ""]
    who = login(prs[0]) if came else ""
    if who and who.lower() != author.lower():
        out += ["**For the maintainer:** this pull request comes from another GitHub account than #%d." % prs[0], ""]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files")
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--base", required=True)
    ap.add_argument("--author", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.files, encoding="utf-8") as f:
        lines = f.readlines()
    for slug in a.slugs:
        names = notes_changed(lines, slug) if SAFE.fullmatch(slug) else None
        ids = entered_by(slug, os.path.join(a.base, "table", "ca_table.csv")) if names else []
        if not ids or not all(os.path.isfile(os.path.join(a.base, "submissions", slug, n)) for n in names):
            continue
        with open(a.out, "a", encoding="utf-8") as f:
            f.write(text(slug, names, ids, a.author))
        print(slug)
    return 0


if __name__ == "__main__":
    sys.exit(main())
