#!/usr/bin/env python3
"""Tests of tools/references_page.py: the page made from references.csv holds every work, once in each of its groups.

Run: python3 tools/tests_credit/test_references_page.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import references_page as rp  # noqa: E402

FAILS = []


def check(what, ok):
    print("%s %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        FAILS.append(what)


def ref(rid, text, doi=""):
    return dict(id=rid, keywords="", reference=text, doi=doi)


def main():
    refs = [ref("tabu-z2006", "L. Zekaoui, A thesis (2006)"),
            ref("tabu-n2004", "K. J. Nurmela, A paper (2004)", "10.1016/S0166-218X(03)00291-9"),
            ref("product-cmmssy2006", "C. J. Colbourn and G. L. Mullen, Products (2006)"),
            ref("lb-x2020", "A. Lima, A bound | with a bar (2020)", "arXiv:2001.00001"),
            ref("unheard-q2030", "Q. Nobody, Something else (2030)")]
    p = rp.page(refs)
    check("sorted by the first author's surname", p.index("`tabu-n2004`") < p.index("`tabu-z2006`"))
    check("a work can be under two methods", p.count("| `product-cmmssy2006` |") == 2)
    check("an id no group names is under Other methods", p.index("## " + rp.OTHER) < p.index("`unheard-q2030`"))
    check("a lower bound is kept apart", p.index("## " + rp.BOUNDS) < p.index("`lb-x2020`"))
    check("a bar in a title does not break the table", "bound \\| with" in p)
    check("parentheses in a DOI do not break the link", "S0166-218X%2803%2900291-9)" in p)
    check("an arXiv id links to arXiv", "(https://arxiv.org/abs/2001.00001)" in p)
    live = rp.load()
    page = rp.page(live)
    check("every work of references.csv is on the page", all("| `%s` |" % r["id"] in page for r in live))
    check("every group name has an entry in the list at the top", page.count("\n- [") == page.count("\n## "))
    check("the page in the repository matches references.csv", rp.current() is None)
    print("\n%d failed" % len(FAILS) if FAILS else "\nall passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
