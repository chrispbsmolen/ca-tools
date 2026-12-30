# Three strength-three arrays by partial doubling

AI tools used: yes

Construction: Chateauneuf–Kreher partial doubling as described by [Dohyeon Kim](https://github.com/chrispbsmolen/ca-tools/blob/e5ee0d821a17989d03fc57a8ec11738f61ae6d20/submissions/kimdohyeon-t3-partial-doubling-2026-12/HOW.md). Rushikesh Jawale used OpenAI Codex to search table combinations, construct the arrays and run the local checks. This submission claims improvements in size, not a new method.

Built from: [Christopher Smolen's ca-tools table](https://doi.org/10.5281/zenodo.24168008) at e5ee0d821a17989d03fc57a8ec11738f61ae6d20, the inputs below and [Ashish Bharti's deposit](https://doi.org/10.5281/zenodo.25620745).

| v | Base A | Pair array B in table/arrays | Number d of twins |
|---|---|---|---|
| 6 | Bharti's CA_2316_3_10816_6.txt in repaired-3way-part09.zip | CA_37_2_4_6.txt (Cohen) | 3 |
| 10 | 2648 by 133, regenerated as below | CA_100_2_4_10.txt (Parker squares via Lam) | 3 |
| 12 | 4378 by 183, regenerated as below | CA_144_2_7_12.txt (McKay squares via SageMath, after Johnson, Dulmage and Mendelsohn) | 6 |

Program: The following deterministic recipe specifies all entries. There is no random seed. Write decimal integers separated by single spaces with LF at the end of every row. Use the file order of all supplied ingredients.

For v=6 take A verbatim from the deposit. Its SHA-256 is 64c56853a100d3899a9362c3e716595e0c155261cbf53cc070cf34198962082f.

For v=10 and 12, reconstruct the base using [Bharti's sharing rule](https://github.com/chrispbsmolen/ca-tools/blob/e5ee0d821a17989d03fc57a8ec11738f61ae6d20/submissions/bharti-2026-12-shared-rows/HOW.md) with one removed symbol. This uses the two projective orders related by inversion (Singer families of Raaphorst, Moura and Stevens and Bai). No byte identity with Bharti's deposited smaller bases is assumed.

1. Put q=v+1. Use the field modulo X^3+X+4 for q=11 and X^3+2 for q=13, with coefficients modulo q. Represent elements by (x,y,z) in the basis (1,X,X^2). Normalize a nonzero triple by dividing by its first nonzero coefficient.
2. List the normalized triples in increasing lexicographic order of residues from 0 through q-1. This is the first column list. For the second, invert each element in the extension field, normalize it and preserve the order.
3. Start A with the v constant rows in ascending order from 0. For each list in turn, iterate (l,m,n) in increasing lexicographic order over all q^3 triples. Skip triples with m=n=0 and skip (0,1,0). At each column (x,y,z) calculate r=(lx+my+nz) mod q. If r=0 replace it by y when y is nonzero and by 1 otherwise. Output r-1.

For all three arrays, first append a copy of the first d entries to every row of A. Then for each B row in order, iterate shifts s from 1 to v-1. Write its first d entries, then repeat its last entry to fill the remaining original columns, then write the first d entries each shifted by s modulo v.

Three distinct original coordinates are covered by A. The same holds for a pair of twins assigned equal values and a third coordinate. For unequal values the difference fixes the shift. B covers the original and the third coordinate together, subtracting the shift from the third value first if it belongs to a twin.

Local checks enumerated all triples for v=10 and 12. For v=6 we checked the input hashes, pair coverage, all inherited rows and all added unequal-pair requirements, relying on the verified base. The full independent check of v=6 is requested via external.csv.
