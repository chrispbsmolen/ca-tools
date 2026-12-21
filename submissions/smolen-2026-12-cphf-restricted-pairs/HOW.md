# Twelve covering arrays from covering perfect hash families with restricted pairs of rows

Construction: Sherwood covering perfect hash families (every vector has first coordinate 1), found by tabu search. In nine of the families the first two rows agree in their first d coordinates in every column, the subspace restriction of Colbourn and Lanus (2018), so the runs the two rows share are written once and the array has n(v^t - v) + v - (v^d - v) runs. The columns form orbits under a matrix of small order that fixes the shared coordinates, and some families leave out the last columns of the last orbit. The search is the one of smolen-2026-12-cphf-column-orbits with one more move, which gives both rows of a pair new shared coordinates on a column orbit. The arrays follow by the expansion of Sherwood, Martirosyan and Colbourn (2006).

| array | rows of the family | shared coordinates |
|---|---|---|
| CA(496; 4, 12, 4) | 2 | 2 |
| CA(4753; 4, 18, 7) | 2 | 2 |
| CA(4795; 4, 19, 7) | 2 | none |
| CA(6245; 5, 13, 5) | 2 | none |
| CA(9245; 5, 17, 5) | 3 | 3 |
| CA(7936; 6, 12, 4) | 2 | 4 |
| CA(28125; 6, 11, 5) | 2 | 5 |
| CA(30625; 6, 12, 5) | 2 | 4 |
| CA(43745; 6, 15, 5) | 3 | 5 |
| CA(46865; 6, 18, 5) | 3 | none |
| CA(59365; 6, 20, 5) | 4 | 5 |
| CA(336133; 6, 18, 7) | 3 | 5 |

Built from: nothing. Every search starts from random vectors given by the seed.

Program: `programs/orb4.cpp` in this folder. The arguments are t, v, orbit length, number of orbits, rows, seed, most moves, tries per move, tabu length, the output file, the shared coordinates of the pairs (or -) and the columns left out (or -). The search stops on moves and not on time. Each command below was run a second time and gave the identical file.

    g++ -std=c++17 -O3 -march=native -o orb4 programs/orb4.cpp
    ./orb4 4 4 2 6 2 1 133 4 3 CPHF_2_12_4_4.txt 2 -
    ./orb4 4 7 3 6 2 1 12412 4 3 CPHF_2_18_7_4.txt 2 -
    ./orb4 4 7 3 7 2 1 93 4 3 CPHF_2_19_7_4.txt - 19,20
    ./orb4 5 5 6 3 2 1 2900 4 3 CPHF_2_13_5_5.txt - 13,14,15,16,17
    ./orb4 5 5 5 4 3 1 3776 4 3 CPHF_3_17_5_5.txt 3 17,18,19
    ./orb4 6 4 3 4 2 1 197 4 3 CPHF_2_12_4_6.txt 4 -
    ./orb4 6 5 1 11 2 4 393712 4 3 CPHF_2_11_5_6.txt 5 -
    ./orb4 6 5 6 2 2 1 1 4 3 CPHF_2_12_5_6.txt 4 -
    ./orb4 6 5 5 3 3 1 29 4 3 CPHF_3_15_5_6.txt 5 -
    ./orb4 6 5 6 3 3 1 80148 4 3 CPHF_3_18_5_6.txt - -
    ./orb4 6 5 5 4 4 1 20 4 3 CPHF_4_20_5_6.txt 5 -
    ./orb4 6 7 6 3 3 1 87 4 3 CPHF_3_18_7_6.txt 5 -

AI tools used: yes
