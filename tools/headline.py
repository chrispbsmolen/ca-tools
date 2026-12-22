#!/usr/bin/env python3
"""headline.py - the table's headline numbers, computed in one place.

The site's front page (tools/build_site.py), the generated counts in table/README.md and the
generated sentence in README.md (both written by tools/consistency.py --write) take their numbers
from headline() here, so they cannot disagree with each other.

    entries     rows of table/ca_table.csv
    verified    rows with tier VERIFIED
    arrays      distinct arrays a reader can download: files stored here (table/MANIFEST.csv)
                and arrays deposited on Zenodo (table/EXTERNAL.csv), counted once by sha256
    stored      of those, files stored in this repository
    zenodo      of those, arrays on Zenodo only
    where       VERIFIED rows by where their array is: stored here, on Zenodo, proved by a
                stored certificate (no array file needed), at its original public source (the
                NIST covering array library, S4, or Dwyer's CA_Database, S5), withdrawn (the
                row keeps its size, hash and check record), or identified by its family

    python3 tools/headline.py [TABLE_DIR]     print the numbers

Standard library only.
"""
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "table"))
from ca_table import check_method  # noqa: E402  (the one definition of how a row was checked)

WHERE = (("stored", "array stored here"),
         ("zenodo", "array on Zenodo"),
         ("certificate", "proved by a stored certificate"),
         ("source", "array at its original public source (NIST library, Dwyer's CA_Database)"),
         ("withdrawn", "array withdrawn (size, hash and check record kept)"),
         ("family", "identified by its family"))


def _rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def where(r, stored, zenodo, withdrawn):
    """Where the array of a VERIFIED row is (a key of WHERE)."""
    s = r.get("array_sha256", "")
    if s and s in stored:
        return "stored"
    if s and s in zenodo:
        return "zenodo"
    if not s and r.get("family_sha256"):
        return "family"
    if check_method(r) != "direct":
        return "certificate"
    if s in withdrawn:
        return "withdrawn"
    if r.get("source_id") in ("S4", "S5"):
        return "source"
    raise ValueError("VERIFIED row t=%s v=%s k=%s N=%s (%s): its array is not stored, on Zenodo, "
                     "withdrawn or proved by a certificate" % (r["t"], r["v"], r["k"], r["N"], r.get("source_id")))


def headline(table_dir):
    rows = _rows(os.path.join(table_dir, "ca_table.csv"))
    stored = {m["sha256"] for m in _rows(os.path.join(table_dir, "MANIFEST.csv"))}
    zenodo = {m["sha256"] for m in _rows(os.path.join(table_dir, "EXTERNAL.csv"))} - stored
    withdrawn = {m["sha256"] for m in _rows(os.path.join(table_dir, "withdrawn_files.csv"))}
    w = collections.Counter(where(r, stored, zenodo, withdrawn) for r in rows if r["tier"] == "VERIFIED")
    return dict(entries=len(rows), verified=sum(w.values()), arrays=len(stored) + len(zenodo),
                stored=len(stored), zenodo=len(zenodo), where=w)


def fmt(n):
    return "{:,}".format(n)


def readme_sentence(h):
    """The sentence of README.md that gives the headline numbers."""
    return ("It has %s entries, %s of them VERIFIED, and %s arrays to download (%s stored in this "
            "repository, %s on Zenodo)." % (fmt(h["entries"]), fmt(h["verified"]), fmt(h["arrays"]),
                                           fmt(h["stored"]), fmt(h["zenodo"])))


def where_line(h):
    """The line of table/README.md that says where the arrays of the VERIFIED rows are."""
    return "VERIFIED rows by where the array is: " + ", ".join(
        "%s %s" % (label, fmt(h["where"][k])) for k, label in WHERE if h["where"][k])


if __name__ == "__main__":
    h = headline(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "table"))
    print(readme_sentence(h))
    print(where_line(h))
