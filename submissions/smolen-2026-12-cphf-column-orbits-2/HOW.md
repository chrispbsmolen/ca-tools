# CA(93725; 6, 36, 5) from a covering perfect hash family with column orbits

Construction: a Sherwood covering perfect hash family SCPHF(6; 36, 5, 6) (every vector has first coordinate 1), found by tabu search. The columns form 6 orbits of length 6 under a matrix of order 6 over GF(5) that fixes the first coordinate and has minimal polynomial x^6 - 1. The search is the one of smolen-2026-12-cphf-column-orbits, with this matrix in place of the shift of order 5. The array follows by the expansion of Sherwood, Martirosyan and Colbourn (2006), with 6(5^6 - 5) + 5 runs.

Built from: nothing. The search starts from random vectors given by the seed.

Program: `programs/orb.cpp` in this folder. The arguments are t, v, orbit length, number of orbits, rows, seed, most moves, tries per move, tabu length and the output file. The search stops on moves and not on time. The command was run a second time and gave the identical file, in about a minute and a half.

    g++ -std=c++17 -O3 -march=native -o orb programs/orb.cpp
    ./orb 6 5 6 6 6 2 5000 4 3 CPHF_6_36_5_6.txt

AI tools used: yes
