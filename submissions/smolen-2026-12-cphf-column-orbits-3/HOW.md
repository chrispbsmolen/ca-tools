# CA(24556; 6, 27, 4) from a covering perfect hash family with column orbits

Construction: a Sherwood covering perfect hash family SCPHF(6; 27, 4, 6) (every vector has first coordinate 1), found by tabu search. The columns form 9 orbits of length 3 under the diagonal matrix diag(1, w, w^2, 1, w, w^2) over GF(4), where w is a primitive element of GF(4) built from x^2 + x + 1. The search is the one of smolen-2026-12-cphf-column-orbits. The array follows by the expansion of Sherwood, Martirosyan and Colbourn (2006), with 6(4^6 - 4) + 4 runs.

Built from: nothing. The search starts from random vectors given by the seed.

Program: `programs/orb.cpp` in this folder. The arguments are t, v, orbit length, number of orbits, rows, seed, most moves, tries per move, tabu length and the output file. The search stops on moves and not on time. The command was run a second time and gave the identical file, in about a minute.

    g++ -std=c++17 -O3 -march=native -o orb programs/orb.cpp
    ./orb 6 4 3 9 6 41 30000 4 3 CPHF_6_27_4_6.txt

AI tools used: yes
