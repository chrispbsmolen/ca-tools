"""Rebuild the array files of this submission from their cover starters.

Rows 0..k-1 are the k cyclic shifts of the starter x (column c of row i is
x[(c + i) mod k]), rows k..2k-1 are the same with 0 and 1 swapped, and the
last row is all 2s.

Usage: python3 build.py   (writes CA_N_3_k_3.txt next to this folder's HOW.md)
"""
from pathlib import Path

STARTERS = {
    42: "211121221202202010111022100110122100211110",
    43: "1000100022210110201110221021211222011201201",
    44: "21121212010210001111201010221000220222110110",
    45: "200011012101220021101100201100002020012202122",
}

SWAP = {0: 1, 1: 0, 2: 2}
for k, x in sorted(STARTERS.items()):
    x = [int(ch) for ch in x]
    assert len(x) == k
    rows = [[x[(c + i) % k] for c in range(k)] for i in range(k)]
    rows += [[SWAP[e] for e in r] for r in rows]
    rows.append([2] * k)
    out = Path(__file__).resolve().parent.parent / f"CA_{len(rows)}_3_{k}_3.txt"
    out.write_text("".join(" ".join(map(str, r)) + "\n" for r in rows))
    print("wrote", out.name)
