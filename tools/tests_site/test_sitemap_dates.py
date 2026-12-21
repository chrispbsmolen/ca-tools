#!/usr/bin/env python3
"""Tests of the sitemap dates in tools/build_site.py.

Each page of the site is dated in sitemap.xml by the build in which its content last changed. The footer line naming
the build's commit and date is left out of a page's fingerprint, so a page whose only change is that line keeps its
date. A page that is new, or whose content changed, gets the date of this build. If the last build's fingerprints
cannot be read, every page gets the date of this build.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE)))
import build_site as B  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + detail))
    fails += 0 if ok else 1


def page(body, commit, date):
    return ('<html><body>%s<div class=foot><span>This build: commit <span class=mono>%s</span>, %s</span></div></body></html>'
            % (body, commit, date))


def main():
    a = page("<p>CA(12; 2, 11, 2)</p>", "8f41bd0", "2026-12-20")
    b = page("<p>CA(12; 2, 11, 2)</p>", "6202d58", "2026-12-21")
    c = page("<p>CA(11; 2, 11, 2)</p>", "6202d58", "2026-12-21")
    check("a new build commit and date leave the fingerprint unchanged", B.page_hash(a) == B.page_hash(b))
    check("a change to the content changes the fingerprint", B.page_hash(a) != B.page_hash(c))

    urls = ["", "ca/12/2/11/2/", "ca/11/2/11/2/", "bounds/"]
    hashes = {"": "h0", "ca/12/2/11/2/": "h1", "ca/11/2/11/2/": "h2new", "bounds/": "h3"}
    prev = {"": ["h0", "2026-12-01"], "ca/12/2/11/2/": ["h1", "2026-11-15"], "ca/11/2/11/2/": ["h2old", "2026-11-15"],
            "gone/": ["h9", "2026-10-01"]}
    lastmod, kept = B.sitemap_dates(urls, hashes, prev, "2026-12-21")
    check("unchanged pages keep their date", lastmod[""] == "2026-12-01" and lastmod["ca/12/2/11/2/"] == "2026-11-15", str(lastmod))
    check("a changed page gets today", lastmod["ca/11/2/11/2/"] == "2026-12-21", str(lastmod))
    check("a new page gets today", lastmod["bounds/"] == "2026-12-21", str(lastmod))
    check("a page no longer built is not listed", "gone/" not in lastmod and kept == 2, str((lastmod, kept)))
    lastmod, _ = B.sitemap_dates(["x/"], {"x/": "h"}, {"x/": ["h", "not a date"]}, "2026-12-21")
    check("a malformed date in the last build is not carried forward", lastmod["x/"] == "2026-12-21", str(lastmod))

    with tempfile.TemporaryDirectory() as d:
        good = os.path.join(d, "good.json")
        with open(good, "w") as f:
            json.dump(prev, f)
        check("the last build's fingerprints are read from a file", B.previous_hashes(good) == prev)
        bad = os.path.join(d, "bad.json")
        with open(bad, "w") as f:
            f.write("not json")
        check("unreadable fingerprints give none (every page dated by this build)", B.previous_hashes(bad) == {})
        check("a missing file gives none", B.previous_hashes(os.path.join(d, "missing.json")) == {})
        check("none gives none", B.previous_hashes("none") == {})
    print("ALL PASS" if not fails else "%d FAILURES" % fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
