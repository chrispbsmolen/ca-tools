#!/usr/bin/env python3
"""pr_contact: the empty template, placeholders, a pseudonym, a missing name or affiliation and a bad ORCID fail;
complete details pass, in plain and bold Markdown, for one person or several. No email is asked for in the text.
A first-time contributor is reminded to email the contact address; a returning one is not. An email
address in the text gets a note but does not fail the check."""
import contextlib, io, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pr_contact as pc
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATE = open(os.path.join(REPO, ".github", "pull_request_template.md")).read()
cases = [
    ("the empty template", TEMPLATE, False),
    ("placeholders", "Name: <your name>\nAffiliation: <affiliation>", False),
    ("a pseudonym", "Name: SOMA (pseudonym)\nAffiliation: Independent researcher", False),
    ("anonymous", "Name: Anonymous\nAffiliation: Independent researcher", False),
    ("no affiliation", "Name: Jane Smith", False),
    ("no name", "Affiliation: MIT", False),
    ("a bad ORCID", "Name: Jane Smith\nAffiliation: MIT\nORCID: 1234", False),
    ("complete, no email", "Name: Jane Smith\nAffiliation: Independent researcher\nORCID: \n\ntext", True),
    ("two people", "Name: Jane Smith and Bo Li\nAffiliation: ETH Zurich", True),
    ("bold Markdown", "**Name:** Jane Smith\n**Affiliation:** MIT\n**ORCID:** 0000-0002-9537-7961", True),
    ("an old pull request with an Email line", "Name: Jane Smith\nEmail: jane@example.org\nAffiliation: MIT", True),
]
fails = 0
def check(label, ok):
    global fails
    fails += not ok
    print("%s: %s" % (label, "PASS" if ok else "FAIL"))

for name, text, want in cases:
    check("%s %s" % (name, "passes" if want else "fails"), (not pc.problems(text)) == want)

check("the template asks for no email", "Email:" not in TEMPLATE)

def run_main(text, *extra):
    buf = io.StringIO()
    old = sys.stdin
    sys.stdin = io.StringIO(text)
    try:
        with contextlib.redirect_stdout(buf):
            rc = pc.main(["-"] + list(extra))
    finally:
        sys.stdin = old
    return rc, buf.getvalue()

good = "Name: Jane Smith\nAffiliation: Independent researcher"
for assoc in ("FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"):
    rc, out = run_main(good, assoc)
    check("%s passes with the email reminder" % assoc, rc == 0 and "Your contact email" in out and pc.CONTACT_EMAIL in out)
for assoc in ("CONTRIBUTOR", "COLLABORATOR", "MEMBER", "OWNER", ""):
    rc, out = run_main(good, assoc)
    check("%r passes without the reminder" % assoc, rc == 0 and "Your contact email" not in out)
rc, out = run_main(good + "\n\nReach me at jane@example.org", "CONTRIBUTOR")
check("an email in the text passes with a note", rc == 0 and "Note:" in out and "public" in out)
rc, out = run_main(good, "CONTRIBUTOR")
check("no note without an email", "Note:" not in out)
rc, out = run_main("Name: SOMA (pseudonym)\nAffiliation: x", "FIRST_TIME_CONTRIBUTOR")
check("missing details still fail", rc == 1 and "FAIL" in out)

print("%d failure(s)" % fails)
sys.exit(1 if fails else 0)
