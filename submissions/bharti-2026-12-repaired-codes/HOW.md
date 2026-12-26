Construction: Zero-free symbols of m linear codes, with the zeros as free cells and a small patch. Let v = q - 1 (in a few arrays q - 2) and let C_1, ..., C_m be linear codes
of length k and dimension t over GF(q). All nonzero words of every code are rows. A cell with the value 0 is free and may get any of the q - 1 nonzero values. A set of t
columns is "bad" if its column vectors are linearly dependent in every C_j. For a good set some C_j shows every t-tuple of nonzero values, always in cells that are not free,
so only the bad sets have to be covered by the free cells and by p further rows, the patch. The number of rows is m(q^t - 1) + p.
With m codes that have no bad set (a covering perfect hash family) this is the known fusion of its array. Here fewer codes are used, so that a small number of bad sets is
left, and the free cells, which cost nothing, and the patch cover them. For t = 5 and 6 the free cells are often enough and p = 0.
Arrays with v = q - 2 (q = 16 and 23) and v = q - 3 (q = 23) are made in the same way: every code contains the all-one word, two or three values are removed in every column (shift.c chooses which) and their cells are free.
Built from: N/A. The codes are found by the programs below; no array of anyone else is used.
Program: near3.c, near8.c, near9.c, near3w.c, near3x.c, nearc.c and last.c (search for codes with few bad sets), base2.c (one code), scale.c and shift.c (factors and shifts of the columns, so that the free cells reach
the missing tuples), patch.c, patchm.c, patchx.c, patchy.c and fill2.c (choice of the free cells and of the patch).
Programs, scripts, job lists and the codes that were used are at doi:10.5281/zenodo.25620745 (in proofs-and-programs.zip). source_detail names the program, q, the number of codes m, the number of bad sets and the seed.
Calls: near3 t q k m seconds seed file 0.95 0.45;  patchm<t> file 1 seconds 0.32 0.22 seed outdir;  patch<t> file 1 seconds 0.32 0.22 seed outdir.

How the search works:
1. Codes: one point of PG(t-1,q) per column and code. Pick a bad set, one of its columns and one code; for all points at once count the bad sets the column would then lie in;
   draw the new point with probability proportional to exp(-count/T), T falling from 0.95 to 0.45. Larger k starts from the codes of a neighbouring size.
2. Free cells and patch: all rows are kept in orbits under multiplication by GF(q)*. The patch starts as the words of one more code that is independent on the bad sets.
   When every tuple of the bad sets is covered, delete the patch orbit that covers the fewest tuples alone. Otherwise pick an uncovered tuple, list all single cells whose
   change covers it, and change one with probability proportional to exp(-(tuples this uncovers)/T), T from 0.32 to 0.22. Now and then a cell that covers nothing alone is
   drawn at random. When no single change helps, a row that already agrees in t-2 places is moved one step closer.
3. The program checks every set of t columns before it writes a file. The search stops by the clock, so a second run gives about the same size, not the same file.
All arrays were checked again with two separate programs of different kinds: a proof check from the codes in the finished file (cert.c, certx.c) or bit sets of rows (bitcheck.c), and a check of all column sets that
does not know the codes (vcheck.c, checkm.c, check3.c, gemini_check.rs or fastcheck.mjs; for the largest arrays a random part of the column sets). All of them are at the link above.
Related work: covering perfect hash families (Sherwood, Martirosyan, Colbourn 2006), fusion (Colbourn, Keri, Rivas Soriano, Schlage-Puchta 2010), deleting rows and repairing with
don't-care cells (Nayeri, Colbourn, Konjevod 2013), tabu search on single cells (Nurmela 2004), and in this table the near-CPHF arrays with a residual block for v = q and the
orbits over GF(q) with optimized zeros and a patch of cyclic translates.
The programs were written with AI assistants (Claude, and gemini_check.rs with Gemini).
AI tools used: yes
