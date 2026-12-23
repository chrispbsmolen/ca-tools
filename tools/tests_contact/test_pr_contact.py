#!/usr/bin/env python3
"""pr_contact: the empty template, placeholders, a pseudonym, a missing name, email or affiliation and a bad ORCID
fail; complete details pass, in plain and bold Markdown, for one person or several. The email is asked for only on a
first pull request, and "already given" counts as one."""
import contextlib, io, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pr_contact as pc
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATE = open(os.path.join(REPO, ".github", "pull_request_template.md")).read()
fails = 0
def check(label, ok):
    global fails
    fails += not ok
    print("%s: %s" % (label, "PASS" if ok else "FAIL"))

first_cases = [
    ("the empty template", TEMPLATE, False),
    ("placeholders", "Name: <your name>\nEmail: <email>\nAffiliation: <affiliation>", False),
    ("a pseudonym", "Name: SOMA (pseudonym)\nEmail: d@example.org\nAffiliation: Independent researcher", False),
    ("anonymous", "Name: Anonymous\nEmail: d@example.org\nAffiliation: Independent researcher", False),
    ("no email", "Name: Jane Smith\nAffiliation: MIT", False),
    ("an empty email line", "Name: Jane Smith\nEmail: \nAffiliation: MIT", False),
    ("no affiliation", "Name: Jane Smith\nEmail: jane@example.org", False),
    ("a bad ORCID", "Name: Jane Smith\nEmail: j@example.org\nAffiliation: MIT\nORCID: 1234", False),
    ("complete", "Name: Jane Smith\nEmail: jane@example.org\nAffiliation: Independent researcher\nORCID: \n\ntext", True),
    ("two people", "Name: Jane Smith and Bo Li\nEmail: jane@example.org, bo@example.org\nAffiliation: ETH Zurich", True),
    ("bold Markdown", "**Name:** Jane Smith\n**Email:** jane@example.org\n**Affiliation:** MIT\n**ORCID:** 0000-0002-9537-7961", True),
    ("already given", "Name: Jane Smith\nEmail: already given\nAffiliation: MIT", True),
    ("already given in #358", "Name: Jane Smith\nEmail: already given in #358\nAffiliation: MIT", True),
    ("given by email", "Name: Jane Smith\nEmail: given by email\nAffiliation: MIT", True),
    ("already sent", "Name: Jane Smith\nEmail: Already sent on my earlier pull request\nAffiliation: MIT", True),
]
for name, text, want in first_cases:
    check("first pull request, %s %s" % (name, "passes" if want else "fails"), (not pc.problems(text, True)) == want)

check("returning contributor without an email passes", not pc.problems("Name: Jane Smith\nAffiliation: MIT", False))
check("returning contributor still needs a name", bool(pc.problems("Affiliation: MIT", False)))
check("the template has the Email line", "Email:" in TEMPLATE and "already given" in TEMPLATE)

def run_main(text, *extra):
    buf = io.StringIO(); old = sys.stdin; sys.stdin = io.StringIO(text)
    try:
        with contextlib.redirect_stdout(buf):
            rc = pc.main(["-"] + list(extra))
    finally:
        sys.stdin = old
    return rc, buf.getvalue()

noemail = "Name: Jane Smith\nAffiliation: Independent researcher"
for assoc in ("FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"):
    rc, out = run_main(noemail, assoc)
    check("%s without an email fails" % assoc, rc == 1 and "Email:" in out)
    rc, out = run_main(noemail + "\nEmail: jane@example.org", assoc)
    check("%s with an email passes and is told it is removed" % assoc, rc == 0 and "removes it" in out)
for assoc in ("CONTRIBUTOR", "COLLABORATOR", "MEMBER", "OWNER"):
    rc, out = run_main(noemail, assoc)
    check("%s without an email passes" % assoc, rc == 0)
rc, out = run_main(noemail)
check("no association given: email asked for", rc == 1)

print("%d failure(s)" % fails)
sys.exit(1 if fails else 0)
