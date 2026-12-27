# Generalized Bush CPHF with a row at the point at infinity: CA(294904; 5, 513, 8), CA(294848; 5, 512, 8), CA(65601; 4, 6562, 9) and CA(65529; 4, 6561, 9)

Construction: Generalized Bush covering perfect hash family of Shokri, Moura and Stevens (arXiv:2612.15106, Construction 2.2, Theorem 2.3) over GF(8) with n = 3, t = 5, using all eight points of GF(8) plus one extra row at the point at infinity of the projective line. This gives a CPHF(9; 513, 8, 5) and its Sherwood form, an SCPHF(9; 512, 8, 5). The same over GF(9), with n = 4 and t = 4 (again q = (n−1)(t−1) = 9), gives a CPHF(10; 6562, 9, 4) and an SCPHF(10; 6561, 9, 4).

Built from: N/A

Program: `python3 programs/make_family.py 8 3 5 CPHF_9_513_8_5.txt SCPHF_9_512_8_5.txt CONTROL.txt` and `python3 programs/make_family.py 9 4 4 CPHF_10_6562_9_4.txt SCPHF_10_6561_9_4.txt CONTROL.txt` in this folder (Python 3, standard library only; deterministic, no seeds). It rebuilds both family files byte for byte.

AI tools used: yes

## What is new

Theorem 2.3 of the paper needs q ≥ (n−1)(t−1) + 1 evaluation points α in GF(q): for a set R of t columns, the determinant D_R(x) is a nonzero polynomial of degree at most d = (n−1)(t−1), so it cannot vanish at d + 1 points. Here q = 8 = d, one point short, so the paper's theorem does not apply to (q, n, t) = (8, 3, 5).

The extra row uses the point at infinity, as Bush's construction does for its last column. Column r gets the vector

    c_inf(r) = (1, lead(chi_{r^1}), ..., lead(chi_{r^(t-1)})),

where lead(chi) is the coefficient of x^(n−1) (of theta^(n−1)). The special column (0, ..., 0, 1) is kept in this row.

**Claim.** If q ≥ d = (n−1)(t−1) ≥ 1 and n ≥ 2, the d finite rows at any d points of GF(q), plus the row at infinity, form a CPHF(d + 1; q^n + 1, q, t). Without the special column they form an SCPHF(d + 1; q^n, q, t).

**Proof.**
1. Let R be t distinct elements of GF(q^n). By Lemma 2.1(1) of the paper, D_R(x) = det(M_x^R) is nonzero with degree at most d. Its first row is constant (all ones), and each other row has entries of degree at most n − 1.
2. By multilinearity in the rows, the coefficient of x^d in D_R is the determinant of the matrix of top coefficients: the row of ones, then lead(chi_{r^i}) for i = 1, ..., t−1. That determinant is exactly the determinant of the infinity row on R.
3. So the d + 1 rows evaluate the homogenised form F(X, Y) = Y^d D_R(X/Y) at d + 1 distinct points of the projective line PG(1, q). A nonzero binary form of degree d has at most d zeros there, so some row is independent on R.
4. If R contains the special column, D_R has degree at most (n−1)(t−2) < d by Lemma 2.1(2). It is nonzero at one of the d ≥ (n−1)(t−2) + 1 finite points.
5. Every vector in every row has first coordinate 1, which gives the Sherwood form. ∎

The paper's own experiment (Section 2, q = 5) shows that its row count isn't always tight. Here the extra row is needed: the same family without it (eight rows) leaves 99,288 of the 290,345,392,512 five-sets uncovered.

## Checks

- `tools/cphf/cphfcheck.c` (this repository, mode `fullfast`, 2 threads, about 2 minutes) on `CPHF_9_513_8_5.txt`: 290,345,392,512 five-sets checked, 0 uncovered: "CPHF(9; 513, 8, 5) - gives CA(294904; 5, 513, 8)". On `SCPHF_9_512_8_5.txt`: 287,515,515,392 five-sets checked, 0 uncovered, affine, giving CA(294848; 5, 512, 8).
- An independent exhaustive checker, written separately (own GF(8) tables and elimination), over all C(513, 5) five-sets: 290,345,392,512 five-sets checked (equal to C(513, 5)), 0 uncovered; 99,288 of them are covered only by the infinity row, exactly the number cphfcheck reports uncovered for the family without it.
- Controls. Without the infinity row, 99,288 sets are uncovered. A sabotaged copy, with the infinity-row vector of column 0 replaced by that of column 1, has 108 uncovered sets under cphfcheck. The paper's own CPHF(5; 65, 8, 5) passes both checkers, and with one row removed both report the same 2,016 uncovered sets.

- Strength 4 over GF(9), with cphfcheck in mode `fullfast` (2 threads, about 40 minutes) on `CPHF_10_6562_9_4.txt`: 77,185,636,947,720 four-sets checked, 0 uncovered, "CPHF(10; 6562, 9, 4) - gives CA(65601; 4, 6562, 9)". The Sherwood family consists of the first 6561 columns of this family, and every vector in it has first coordinate 1. Controls in GF(9): the paper's CPHF(7; 730, 9, 4) passes, and with one row removed it has 29,088 uncovered sets. No second, independent checker was run at this size.

## Field and column conventions

- GF(8) = GF(2)[x]/(x^3 + x + 1), the field of cphfcheck.c. Elements are coded as sum c_i 2^i.
- GF(8^3) = GF(8)[theta]/(g) with g = theta^3 + 2 theta^2 + 1 (coefficients low to high [1, 0, 2, 1] as codes). This is the first monic irreducible cubic found in the order of `itertools.product`.
- Columns r = a_0 + a_1 theta + a_2 theta^2 come in the order of `itertools.product(range(8), repeat=3)` on (a_0, a_1, a_2). The special column (0, 0, 0, 0, 1) is last in the CPHF.
- Rows: alpha = 0, 1, ..., 7 (codes), then the infinity row.
- For GF(9) = GF(3)[x]/(x^2 + 2x + 2), the field of cphfcheck.c: g = [1, 0, 3, 3, 1] (low to high, as codes), with 9^4 columns plus the special column, and rows alpha = 0..8, then infinity.
- Vectors are written in base 8, most significant coordinate first.

## Credit

The construction and Lemma 2.1 are due to K. Shokri, L. Moura and B. Stevens (arXiv:2612.15106). The idea of an evaluation at infinity is Bush's (1952). The extension to q = (n−1)(t−1), with this family, was found with an AI agent (Claude) in a session directed by the submitter.
