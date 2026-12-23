#!/usr/bin/env python3
"""pr_contact - check that a submission pull request names the people responsible (submissions/README.md, rule 5).

The pull request text must hold, each on its own line (the template .github/pull_request_template.md has them):

  Name: the real name of every person responsible (several separated by commas or "and")
  Affiliation: an affiliation ("Independent researcher" is an affiliation)
  ORCID: optional

The pull request text is public, so it must hold no email address (since 2026-12-23): an address in it fails the
check. A first-time contributor gives the email once, privately, on the contributor sign-up form (SIGNUP below); the
report links it. Someone with a pull request merged before is not asked again.
Anonymous and pseudonymous submissions are not accepted (since 2026-11-28). Usage:

  pr_contact.py FILE [ASSOCIATION]

FILE holds the pull request text (- reads stdin). ASSOCIATION is GitHub's author_association of the pull request
(FIRST_TIME_CONTRIBUTOR, FIRST_TIMER, NONE, CONTRIBUTOR, ...); the sign-up link is shown when it is one of the first
three, or when it is left out. Prints a Markdown report. Exit status 0 when everything is in order, 1 otherwise.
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
LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*)?\s*(name|names|email|emails|e-mail|affiliation|affiliations|orcid)\s*(?:\*\*)?\s*:"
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
        val = m.group(2).strip().strip("*").strip()
        if val and key not in found:
            found[key] = val
    return found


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
    if not 1 <= len(argv) <= 2:
        print(__doc__)
        return 2
    text = sys.stdin.read() if argv[0] == "-" else open(argv[0], encoding="utf-8").read()
    first = len(argv) < 2 or argv[1].upper() in NEW
    out = problems(text, first)
    print("## Contact details\n")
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
