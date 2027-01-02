"""Rebuild CA_242_3_13_5.txt exactly from CA_243_3_13_5.txt (table/arrays/, by Ashish Bharti).

Usage: python3 rebuild.py CA_243_3_13_5.txt CA_242_3_13_5.txt
Deletes row 197 (counted from 1), then replaces 28 rows (121 changed cells).
"""
import hashlib
import sys
from itertools import combinations

START = "9ecd6bac0238280028e953759d3b3b30ed715405960067a2498d7b6381bc7148"
RESULT = "e4721f91ed67a68f6f2d59af32870ff54df8a98453622c454ec6be04af2dbc48"

# row number after the deletion, counted from 0: new row
NEW_ROWS = {
    147: "3 4 3 0 4 2 3 4 1 4 3 1 0",
    149: "0 1 0 2 1 3 0 1 3 1 0 3 2",
    156: "4 2 4 0 2 0 4 2 1 2 4 3 0",
    160: "4 3 4 2 3 1 4 3 1 3 4 1 2",
    163: "2 1 2 0 1 3 2 1 3 1 2 3 0",
    186: "1 1 0 1 2 3 4 4 4 3 3 1 0",
    187: "2 2 1 2 3 4 0 0 0 4 4 2 1",
    193: "3 3 0 3 0 2 4 4 4 2 2 3 1",
    201: "2 2 3 2 1 0 4 4 4 0 0 2 3",
    203: "4 4 3 4 3 2 1 1 1 2 2 4 3",
    215: "1 2 0 0 3 0 3 0 1 1 2 3 1",
    224: "0 4 0 4 1 2 4 1 2 3 0 2 1",
    225: "4 1 2 2 0 4 4 1 4 1 1 4 2",
    226: "4 2 0 0 4 1 2 2 1 1 2 1 4",
    227: "2 1 2 0 1 4 0 3 4 1 3 4 1",
    228: "4 1 4 3 4 2 3 3 2 1 1 2 4",
    229: "3 1 2 1 2 0 3 4 1 0 0 1 2",
    230: "4 3 1 4 3 0 4 3 0 0 1 0 3",
    231: "3 3 1 1 0 2 3 0 4 2 2 4 0",
    232: "3 3 2 3 2 4 1 0 3 4 4 3 2",
    233: "4 4 0 4 0 3 1 1 2 3 3 4 0",
    234: "3 1 3 0 2 3 0 0 2 4 3 2 2",
    235: "1 1 3 3 1 0 4 4 0 1 2 0 1",
    236: "0 3 1 0 3 2 0 4 2 3 4 2 3",
    237: "3 3 2 2 4 0 4 1 0 3 3 0 2",
    238: "1 2 2 4 2 1 3 3 3 4 1 3 2",
    239: "3 3 0 3 0 1 2 2 2 2 1 4 0",
    241: "1 1 4 1 4 3 2 2 2 3 3 0 4",
}

data = open(sys.argv[1], "rb").read()
if hashlib.sha256(data).hexdigest() != START:
    sys.exit("the starting file is not the expected CA_243_3_13_5.txt")
rows = data.decode().split("\n")[:-1]
del rows[196]
for i, row in NEW_ROWS.items():
    rows[i] = row

cells = [row.split() for row in rows]
holes = sum(125 - len({(r[a], r[b], r[c]) for r in cells}) for a, b, c in combinations(range(13), 3))
text = ("\n".join(rows) + "\n").encode()
if holes or hashlib.sha256(text).hexdigest() != RESULT:
    sys.exit("the rebuilt array is not the expected one")
open(sys.argv[2], "wb").write(text)
print(len(rows), "rows, 13 columns, 5 symbols, uncovered triples:", holes)
