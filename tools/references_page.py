#!/usr/bin/env python3
"""references_page.py - table/REFERENCES.md, the bibliography of table/references.csv as a page to read.

  python3 tools/references_page.py            write table/REFERENCES.md
  python3 tools/references_page.py --check    exit 1 when the page does not match references.csv

The works are grouped by method and sorted by author and year. The page is made from references.csv, so change that
file and run this again. An id that GROUPS does not name goes under "Other methods". Standard library only.
"""
import csv
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(REPO, "table", "references.csv")
PAGE = os.path.join(REPO, "table", "REFERENCES.md")

# method -> the ids, or the first words of ids, that belong to it. A work can be under two methods.
GROUPS = [
    ("Affine and projective planes", "mobius orthogoval polychrome"),
    ("Augmentation, projection and quilting", "afso augment proj quilt"),
    ("Binary arrays, direct constructions", "binary codes cube cyclic direct fixedcore invtrace orbitfree paley semilinear"),
    ("Cover starters and groups", "starter group ck-cck1999 dca hdm pgl-macc2018 pgl-s2026 product-cmmssy2006 psl"),
    ("Covering perfect hash families", "cphf epv gbush ipo-wcs2022 pcphf singer tabu-wc2009 thesis"),
    ("Cyclotomy", "cyclotomy"),
    ("Elliptic curves", "twoblock"),
    ("Exact search, backtracking and SAT", "bt sat"),
    ("Fusing symbols", "fuse"),
    ("Greedy methods, one row or one column at a time", "density ipogf mipog sipo twostage"),
    ("Linear feedback shift registers", "lfsr"),
    ("Orthogonal arrays and Latin squares", "mols oa s5"),
    ("Post-optimization", "postop"),
    ("Products, power and tower", "pca power product tower"),
    ("Roux-type, doubling and other recursive constructions", "ck-ck2002 recur roux"),
    ("Simulated annealing, tabu search and other local search", "caex excursion sa sbst search tabu"),
    ("Tables, deposits and surveys", "deposit survey web"),
]
OTHER = "Other methods"
BOUNDS = "Lower bounds (not for builds_on)"


def load(path=SOURCE):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def groups_of(rid):
    if rid.startswith("lb-"):
        return [BOUNDS]
    return [name for name, ids in GROUPS if any(rid == i or rid.startswith(i + "-") for i in ids.split())] or [OTHER]


def sort_key(r):
    """Surname of the first author, then year, then id."""
    first = re.split(r", | and ", r["reference"])[0]
    words = first.split(" ")
    while len(words) > 1 and words[0].endswith("."):       # the initials
        words.pop(0)
    surname = " ".join(words)
    year = re.search(r"(\d{4})$", r["id"])
    return (surname.lower(), year.group(1) if year else "", r["id"])


def cell(s):
    return s.replace("|", "\\|").replace("*", "\\*").replace("_", "\\_").replace("<", "&lt;").replace("\n", " ").strip()


def link(doi):
    if not doi:
        return ""
    if doi.startswith("arXiv:"):
        return "[%s](https://arxiv.org/abs/%s)" % (doi, doi[6:])
    if doi.startswith("report:"):
        return "report " + cell(doi[7:])
    return "[doi](https://doi.org/%s)" % doi.replace("(", "%28").replace(")", "%29").replace("<", "%3C").replace(">", "%3E")


def page(refs):
    by = {}
    for r in refs:
        for g in groups_of(r["id"]):
            by.setdefault(g, []).append(r)
    names = [n for n, _ in GROUPS if n in by] + [n for n in (OTHER, BOUNDS) if n in by]
    out = ["# Works the table builds on", "",
           "Find the method you used and put its id in the `builds_on` column of your claims, with semicolons between ids. "
           "The works are grouped by method and sorted by first author. A work can be under two methods.", "",
           "If your method is not here, describe it in words in `construction` and ask in your pull request. "
           "Most ids are the method, the first letters of the authors' surnames and the year.", "",
           "This page is made from [references.csv](references.csv) by `tools/references_page.py`.", ""]
    for n in names:
        out.append("- [%s](#%s)" % (n, re.sub(r"[^a-z0-9 _-]", "", n.lower()).replace(" ", "-")))
    for n in names:
        out += ["", "## " + n, "", "| id | work | link |", "|---|---|---|"]
        out += ["| `%s` | %s | %s |" % (r["id"], cell(r["reference"]), link(r["doi"])) for r in sorted(by[n], key=sort_key)]
    return "\n".join(out) + "\n"


def current():
    """None when the page matches references.csv, or what is wrong."""
    try:
        with open(PAGE, encoding="utf-8") as f:
            have = f.read()
    except OSError:
        have = None
    return None if have == page(load()) else \
        "table/REFERENCES.md does not match table/references.csv; run python3 tools/references_page.py"


def main():
    if "--check" in sys.argv[1:]:
        bad = current()
        print(bad or "table/REFERENCES.md is current")
        return 1 if bad else 0
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(page(load()))
    print("wrote table/REFERENCES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
