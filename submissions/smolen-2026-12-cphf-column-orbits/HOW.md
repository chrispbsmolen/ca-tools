# Three covering arrays from covering perfect hash families with column orbits

Construction: Sherwood covering perfect hash families (every vector has first coordinate 1), found by tabu search. The columns form orbits of length v under a matrix of order v that fixes the first coordinate, a single Jordan block for t at most v. A set of t columns is covered in a row exactly when its shift is, so the search only looks at one set from each orbit. Each step takes an uncovered set, tries four choices of a row and a column orbit, scores every point of AG(t-1, v) for that orbit on the sets no other row covers, and moves to the best one. The arrays follow by the expansion of Sherwood, Martirosyan and Colbourn (2006), with n(v^t - v) + v runs for n rows.

| array | family | column orbits |
|---|---|---|
| CA(470575; 6, 28, 7) | SCPHF(4; 28, 7, 6) | 4 of length 7 |
| CA(352933; 6, 21, 7) | SCPHF(3; 21, 7, 6) | 3 of length 7 |
| CA(9365; 5, 20, 5) | SCPHF(3; 20, 5, 5) | 4 of length 5 |

Built from: nothing. Every search starts from random vectors given by the seed.

Program: `programs/orb.cpp` in this folder. The arguments are t, v, orbit length, number of orbits, rows, seed, most moves, tries per move, tabu length and the output file. The search stops on moves and not on time, so a rerun gives the same file. Each command below was run a second time and gave the identical file, in under a minute each.

    g++ -O3 -march=native -o orb programs/orb.cpp
    ./orb 6 7 7 4 4 4 4000 4 3 CPHF_4_28_7_6.txt
    ./orb 6 7 7 3 3 1 4000 4 3 CPHF_3_21_7_6.txt
    ./orb 5 5 5 4 3 2 6000 4 3 CPHF_3_20_5_5.txt

AI tools used: yes
