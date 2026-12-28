#!/usr/bin/env python3
"""pr_contact - check that a submission pull request names the people responsible (submissions/README.md, rule 5).

The pull request text must hold, each on its own line (the template .github/pull_request_template.md has them):

  Name: the real name of every person responsible (several separated by commas or "and")
  Affiliation: an affiliation ("Independent researcher" is an affiliation)
  ORCID: optional
  Zenodo (table or own): who posts the files above 1 MiB on Zenodo, asked only when there are such files

The pull request text is public, so it must hold no email address (since 2026-12-23): an address in it fails the
check. A first-time contributor gives the email once, privately, on the contributor sign-up form (SIGNUP below); the
report links it. Someone with a pull request merged before is not asked again.
Anonymous and pseudonymous submissions are not accepted (since 2026-11-28). Usage:

  pr_contact.py FILE [ASSOCIATION] [--large FILE]

FILE holds the pull request text (- reads stdin). ASSOCIATION is GitHub's author_association of the pull request
(FIRST_TIME_CONTRIBUTOR, FIRST_TIMER, NONE, CONTRIBUTOR, ...); the sign-up link is shown when it is one of the first
three, or when it is left out. --large names the output of tools/array_lock.py --dry-run for the pull request: when it
says pending, there are files above 1 MiB and the Zenodo line must be answered (since 2026-12-28). Prints a Markdown report. Exit status 0 when everything is in order, 1 otherwise.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import provenance  # noqa: E402

FIELDS = ("name", "affiliation", "orcid")
SIGNUP = "https://docs.google.com/forms/d/e/1FAIpQLSdDRHzErA-mZHYkOq7RYRXo2Dp3WdFUqzsNWoMQBjatKS1fVA/viewform"
OWN = {"contact@coveringarraytools.org"}
NEW = {"FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"}     # no pull request merged here before
ALREADY = re.compile(r"\balready\s+(given|sent|provided)\b|\bgiven\s+(in|on|by)\b", re.I)
LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*)?\s*(name|names|email|emails|e-mail|affiliation|affiliations|orcid|zenodo(?:\s*\([^)]*\))?)\s*(?:\*\*)?\s*:"
                  r"\s*(?:\*\*)?(.*?)\s*$", re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ORCID = re.compile(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b")
PLACEHOLDER = re.compile(r"^\s*(<.*>|\[.*\]|_+|\.\.\.|tbd|todo|-+|your .*|n/?a|none)?\s*$", re.I)


def parse(text):
    found = {}
    text = re.sub(r"<!--.*?-->", "", text or "", flags=re.S)       # the template's own instructions
    for line in text.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        key = m.group(1).lower().rstrip("s").replace("e-mail", "email")
        key = "zenodo" if key.startswith("zenodo") else key
        val = m.group(2).strip().strip("*").strip()
        if val and key not in found:
            found[key] = val
    return found


def zenodo_problem(text, large):
    """What is missing for the files above 1 MiB (their paths in large), or None."""
    if not large:
        return None
    a = re.sub(r"[^a-z ]", "", parse(text).get("zenodo", "").lower()).strip()
    if re.match(r"^(the )?table('?s)?\b", a) and "own" not in a.split():
        return None
    if re.match(r"^(my )?own\b|^me$|^mine$", a):
        return None                 # the status "array size" holds the merge until the files are in a record
    return ("**Zenodo:** this pull request has files above 1 MiB, and those are kept in a Zenodo record, which is permanent. "
            "Say who posts it. Write `Zenodo: table` and the table posts it with you as the creator, once the maintainer "
            "accepts the submission. Write `Zenodo: own` and you have 3 days from opening this pull request to post it "
            "yourself and list your record here. After 3 days the table posts it.")


def large_files(path):
    """The paths in the output of tools/array_lock.py --dry-run."""
    lines = open(path, encoding="utf-8").read().splitlines()
    if not lines or not lines[0].startswith(("success:", "pending:")):
        raise SystemExit("cannot read the sizes of the files (%s)" % path)
    return [ln.split(" MiB  ", 1)[1] for ln in lines[1:] if " MiB  " in ln] if lines[0].startswith("pending:") else []


def problems(text, first=True):        # first is kept for callers; no field depends on it now
    f = parse(text)
    out = []
    name = f.get("name", "")
    if not name or PLACEHOLDER.match(name):
        out.append("**Name:** missing. Give the real name of every person responsible.")
    else:
        p = provenance.credit_problem(name)
        if p:
            out.append("**Name:** %s" % p)
    text_nc = re.sub(r"<!--.*?-->", "", text or "", flags=re.S)
    if any(e.lower() not in OWN for e in EMAIL.findall(text_nc)):
        out.append("**Email address in the pull request:** remove it. This text is public, so no email goes here. "
                   "On your first pull request, give it privately on the contributor sign-up form instead: " + SIGNUP)
    aff = f.get("affiliation", "")
    if not aff or PLACEHOLDER.match(aff):
        out.append("**Affiliation:** missing (\"Independent researcher\" is an affiliation).")
    orcid = f.get("orcid", "")
    if orcid and not PLACEHOLDER.match(orcid) and not ORCID.search(orcid):
        out.append("**ORCID:** %r is not an ORCID iD (0000-0000-0000-0000); leave it empty if you have none." % orcid)
    return out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    large = []
    if "--large" in argv[:-1]:
        i = argv.index("--large")
        large = large_files(argv[i + 1])
        del argv[i:i + 2]
    if not 1 <= len(argv) <= 2:
        print(__doc__)
        return 2
    text = sys.stdin.read() if argv[0] == "-" else open(argv[0], encoding="utf-8").read()
    first = len(argv) < 2 or argv[1].upper() in NEW
    out = problems(text, first)
    z = zenodo_problem(text, large)
    print("## Contact details\n")
    if z and not out:
        print("**FAIL.** Name and affiliation are given. One answer is missing for the large files. Edit the pull request "
              "description, and this check runs again:\n\n- " + z)
        return 1
    out += [z] if z else []
    if out:
        print("**FAIL.** The pull request text must name the people responsible (submissions/README.md, rule 5). "
              "Edit the pull request description so it has these lines, and this check runs again:\n")
        print("```\nName: \nAffiliation: \nORCID: (optional)\n```\n")
        for p in out:
            print("- " + p)
        print("\nAnonymous and pseudonymous submissions are not accepted.")
        return 1
    print("**PASS.** Name and affiliation are given.")
    if first:
        print("\nFirst pull request here? Please fill in the contributor sign-up once, so the maintainer can reach "
              "you. Your email stays private and is never put in a pull request: " + SIGNUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
