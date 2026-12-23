Construction: affine covering perfect hash families (CPHFs) with 4 rows (Sherwood, Martirosyan and Colbourn 2006), found in two stages: simulated annealing for a partly cyclic family, then greedy extension by one column at a time.

1. Partly cyclic start. Columns are split into r orbits of length m, plus at most one fixed column. In every row the cyclic shift of all orbits acts as an affine map of order m over GF(v). Only one representative of each orbit of t-sets has to be checked. Simulated annealing over the orbit starting vectors, and over the choice of affine map in each row, removes the uncovered t-sets.
2. Extension. Columns are added without symmetry. For each row in turn, the new point is chosen to lie on the fewest hyperplanes spanned by the (t-1)-sets that every other row fails, until no set is uncovered.

Built from: nothing. No table array or other starting array was used.

Program: no search has to be repeated, because each CPHF file determines its array completely. To rebuild an array, build tools/cphf/cphfcheck.c of this repository and run, for example,

    cphfcheck CPHF_4_54_11_5.txt 5 11 expand CA_644171_5_54_11.txt affine

and in the same way with t v = 5 17, 6 11 and 6 13 for the other three files. To check a family exactly: cphfcheck FILE t v full affine.

Search settings (the search programs are our own C code; runs stop on a time limit, so a repeat may end in a different family of the same size):

| family | stage 1: m, r, fixed columns, seed, temperature, sweeps | stage 2: from, to, seed, noise |
|---|---|---|
| CPHF(4; 54, 11, 5) | 10, 5, 1, seed 1, 0.6 to 0.2, 1000 | 51 to 54, seed 2, 0.25 |
| CPHF(4; 83, 17, 5) | 16, 5, 1, seed 21, 0.5 to 0.18, 700 | 81 to 83, seed 44, 0.2 |
| CPHF(4; 36, 11, 6) | 10, 3, 0, seed 43, 0.5 to 0.18, 1500 | 30 to 36, seed 43, 0.2 |
| CPHF(4; 40, 13, 6) | 12, 3, 0, seed 41, 0.5 to 0.18, 800 | 36 to 39, seed 41, 0.2; 39 to 40, seed 51, 0.12 |

AI tools used: yes
