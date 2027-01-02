"""Lift a representative list to a covering array over GF(q), q prime. Python 3, standard library only.

Usage: python3 lift.py q t LIST > ARRAY

A line "c d a b" gives, for all lower coefficients g_0..g_(t-3), one row on q + 2 columns:
    g_0 + g_1 x + ... + g_(t-3) x^(t-3) + c x^(t-2) + d x^(t-1)  at x = 0..q-1, then a, b.
A line "c0 c1 c2 a b c" gives, for all g_0..g_(t-4), one row on q + 3 columns:
    g_0 + ... + g_(t-4) x^(t-4) + c0 x^(t-3) + c1 x^(t-2) + c2 x^(t-1)  at x = 0..q-1, then a, b, c.
g_0 changes fastest.
"""
import itertools
import sys

q, t = int(sys.argv[1]), int(sys.argv[2])
if q < 2 or any(q % d == 0 for d in range(2, q)):
    sys.exit("q must be prime")
text = [str(i) for i in range(q)]
for line in open(sys.argv[3]):
    rep = list(map(int, line.split()))
    top = len(rep) // 2                       # 2 leading coefficients and 2 labels, or 3 and 3
    low = t - top
    head = [sum(rep[j] * pow(x, low + j, q) for j in range(top)) % q for x in range(q)]
    tail = " " + " ".join(map(str, rep[top:])) + "\n"
    out = []
    for g in itertools.product(range(q), repeat=low):   # g[-1] is g_0
        row = head
        for power, coefficient in enumerate(reversed(g)):
            if coefficient:
                row = [(v + coefficient * pow(x, power, q)) % q for x, v in enumerate(row)]
        out.append(" ".join([text[v] for v in row]) + tail)
    sys.stdout.write("".join(out))
