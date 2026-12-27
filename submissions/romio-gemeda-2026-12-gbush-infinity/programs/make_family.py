"""Write the generalised Bush family with a row at infinity in the ca-tools family format.

usage: make_family.py q n t OUT_CPHF OUT_SCPHF OUT_NOINF
  OUT_CPHF : q^n + 1 columns (with the column (0,...,0,1)), rows alpha = 0..q-1 and infinity
  OUT_SCPHF: the first q^n columns only (every vector has first coordinate 1: Sherwood)
  OUT_NOINF: OUT_CPHF without the infinity row (a control; the paper's condition is not met)
Vectors are written in base q, most significant coordinate first; GF(q) elements are coded as
sum c_i p^i in the polynomial basis of the Conway polynomial, as tools/cphf/cphfcheck.c does.
"""
import sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbinf import build


def code(vec, q):
    c = 0
    for x in vec: c = c * q + x
    return c


q, n, t = map(int, sys.argv[1:4])
out_c, out_s, out_n = sys.argv[4:7]
F, g, rows = build(q, n, t, with_inf=True, special=True)
assert len(rows) == q + 1 and all(len(r) == q ** n + 1 for r in rows)
assert all(v[0] == 1 for r in rows for v in r[:-1]), 'first coordinate must be 1 (Sherwood)'
assert all(r[-1] == tuple([0] * (t - 1) + [1]) for r in rows)
d = (n - 1) * (t - 1)
hdr = (f"# Generalised Bush family of Shokri, Moura and Stevens (arXiv:2612.15106, Construction 2.2) over GF({q}), "
       f"n={n}, t={t}, g={g} (low->high, over the Conway field), rows alpha=0..{q - 1} (all of GF({q})) "
       f"plus one row at the point at infinity: column r gets (1, lead_{n - 1}(chi_r^1), ..., lead_{n - 1}(chi_r^{t - 1})), "
       f"the coefficients of theta^{n - 1}. Here q = (n-1)(t-1) = {d}, one point short of the paper's condition.\n")
for fn, R, ncol in [(out_c, rows, q ** n + 1), (out_s, rows, q ** n), (out_n, rows[:-1], q ** n + 1)]:
    with open(fn, 'w') as f:
        f.write(hdr if fn != out_n else hdr.replace('plus one row', 'WITHOUT the row').replace('# ', '# CONTROL: ', 1))
        for r in R: f.write(' '.join(str(code(v, q)) for v in r[:ncol]) + '\n')
    print(fn, len(R), 'rows', ncol, 'columns')
print('g =', g)
