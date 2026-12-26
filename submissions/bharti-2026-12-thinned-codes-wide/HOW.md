Construction: The words of m linear codes over GF(q) with s = q - v symbols left out (fusion of a covering perfect hash family), from which many rows of ONE code are then deleted. What the deleted
rows covered is covered again by the free cells of the rows that stay. Let v = q - s with s = 1, 2 or 3 and let C_1, ..., C_m be linear codes of length k and dimension t over GF(q). All words are rows
(for s = 1 without the zero word); a cell with one of the s dropped symbols is free. A set S of t columns whose vectors are independent in some code is covered by that code alone, in cells that are not free.
So when rows of C_j are deleted, only the sets that are dependent in all the OTHER codes can lose anything, and only the tuples that a deleted row showed there have to be covered again. The codes are
chosen in stages: first C_1, ..., C_(m-1) with as few dependent sets as possible, then C_m so that (almost) none of these sets is dependent in all codes. With few such sets per column a good part of the
rows of one code can go: between 0.2 and 10 percent of its rows for the arrays here. The rest of the array stays an array of the known kind.
Built from: N/A. The codes are found by the programs below; no array of anyone else is used.
Program: near9.c, near3x.c, near3w.c and last.c (codes in stages), scale.c and shift.c (which symbols of a column are dropped), patchm.c and patchy.c (free cells for the sets that are dependent in every code,
if any), thin.c (deletes rows and repairs), certx.c and checkm.c (checks). Programs, scripts, job lists and the codes that were used are at doi:10.5281/zenodo.25620745 (in proofs-and-programs.zip). source_detail names q, s, the number of
codes, the number of rows before and after the deletions and the seed. Calls: last<t> - m seconds seed codesfile (with Q=q K=k, AFF=1 for s > 1);  patchm<t> codesfile 1 seconds 0.32 0.22 seed outdir;
thin<t> arrayfile codesfile seconds seed outdir.

How the deletion works (thin.c):
1. Rows come in blocks that a symmetry of the symbols maps to themselves: the q - 1 multiples of a word (s = 1), pairs of rows (x -> x + 1 for s = 2 and q = 16, x -> -x for s = 3 and q = 23), single rows (s = 2, q = 23).
2. For every column set that is dependent in all codes but C_j the program keeps the list of the tuples that deleted rows of C_j showed. Each of them has to be covered by a row that is still there.
3. Loop: when nothing is missing, delete the block of C_j that adds the fewest missing tuples (out of a random sample). Otherwise pick a missing tuple, list all single free cells whose change covers it and change
   one with probability proportional to exp(-(tuples this uncovers)/T), T from 0.32 to 0.22. Free cells that are not needed drift at random. When a block cannot be repaired within a number of steps it is put back.
4. Small arrays: at the end single rows instead of whole blocks (G1=1).
How far this goes: with u = (sets per column that are dependent in all codes but C_j), about  eta * t * (s/q) / (u * (v/q)^t)  of the rows of C_j can be deleted; eta was between 1.5 and 10 in our runs.
The search stops by the clock, so a second run gives about the same size, not the same file.
Every array passed two separate checks: certx.c (finds the words of the codes in the finished file, which proves all sets that are independent in a complete code, and looks at every other set directly) and
checkm.c or check3.c (looks at all column sets of the finished file without knowing the codes; for the largest arrays a random part of them).
Related work: covering perfect hash families (Sherwood, Martirosyan, Colbourn 2006), fusion (Colbourn, Keri, Rivas Soriano, Schlage-Puchta 2010), deleting rows and repairing with don't-care cells
(Nayeri, Colbourn, Konjevod 2013), tabu search on single cells (Nurmela 2004), and in this table the deletion of covered rows from the fused Bush array for 6-way, 10 symbols, 12 columns (December 2026).
The programs were written with an AI assistant (Claude).
AI tools used: yes

This folder holds the arrays of bharti-2026-12-thinned-codes whose exact check takes longest.
