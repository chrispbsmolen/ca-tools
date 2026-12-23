#!/usr/bin/env python3
"""pr_contact: the empty template, placeholders, a pseudonym, a missing name or affiliation and a bad ORCID fail;
complete details pass, in plain and bold Markdown, for one person or several. No email address may appear in the
pull request text (it is public): any address fails, except the table's own contact address and the template's own
comments. A first-time contributor is shown the contributor sign-up link; nobody is asked for an email in the text."""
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

cases = [
    ("the empty template", TEMPLATE, False),
    ("placeholders", "Name: <your name>\nAffiliation: <affiliation>", False),
    ("a pseudonym", "Name: SOMA (pseudonym)\nAffiliation: Independent researcher", False),
    ("anonymous", "Name: Anonymous\nAffiliation: Independent researcher", False),
    ("no affiliation", "Name: Jane Smith", False),
    ("a bad ORCID", "Name: Jane Smith\nAffiliation: MIT\nORCID: 1234", False),
    ("an email line", "Name: Jane Smith\nEmail: jane@example.org\nAffiliation: MIT", False),
    ("an email in the text", "Name: Jane Smith\nAffiliation: MIT\n\nContact me at jane@example.org.", False),
    ("complete", "Name: Jane Smith\nAffiliation: Independent researcher\nORCID: \n\ntext", True),
    ("two people", "Name: Jane Smith and Bo Li\nAffiliation: ETH Zurich", True),
    ("bold Markdown", "**Name:** Jane Smith\n**Affiliation:** MIT\n**ORCID:** 0000-0002-9537-7961", True),
    ("an old 'Email: already given' line", "Name: Jane Smith\nEmail: already given\nAffiliation: MIT", True),
    ("the table's own address", "Name: Jane Smith\nAffiliation: MIT\n\nAs agreed with contact@coveringarraytools.org", True),
    ("an address inside an HTML comment", "<!-- x@example.org -->\nName: Jane Smith\nAffiliation: MIT", True),
]
for first in (True, False):
    for name, text, want in cases:
        check("%s pull request, %s %s" % ("first" if first else "later", name, "passes" if want else "fails"),
              (not pc.problems(text, first)) == want)

check("the template has no Email line", "\nEmail:" not in TEMPLATE)
check("the template links the sign-up form", pc.SIGNUP in TEMPLATE)

def run_main(text, *extra):
    buf = io.StringIO(); old = sys.stdin; sys.stdin = io.StringIO(text)
    try:
        with contextlib.redirect_stdout(buf):
            rc = pc.main(["-"] + list(extra))
    finally:
        sys.stdin = old
    return rc, buf.getvalue()

ok = "Name: Jane Smith\nAffiliation: Independent researcher"
for assoc in ("FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"):
    rc, out = run_main(ok, assoc)
    check("%s passes and is shown the sign-up link" % assoc, rc == 0 and pc.SIGNUP in out)
    rc, out = run_main(ok + "\nEmail: jane@example.org", assoc)
    check("%s with an email in the text fails and is pointed to the form" % assoc, rc == 1 and pc.SIGNUP in out)
for assoc in ("CONTRIBUTOR", "COLLABORATOR", "MEMBER"):
    rc, out = run_main(ok, assoc)
    check("%s passes with no sign-up link" % assoc, rc == 0 and pc.SIGNUP not in out)
rc, out = run_main(ok)
check("no association given: passes and shows the link", rc == 0 and pc.SIGNUP in out)

print("%d failure(s)" % fails)
sys.exit(1 if fails else 0)
