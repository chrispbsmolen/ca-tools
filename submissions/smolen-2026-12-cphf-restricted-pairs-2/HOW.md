# Twenty-three covering arrays from covering perfect hash families with restricted pairs of rows

Construction: Sherwood covering perfect hash families (every vector has first coordinate 1), found by tabu search. In eighteen of the families one or two pairs of rows agree in their first d coordinates in every column, the subspace restriction of Colbourn and Lanus (2018), so the runs a pair shares are written once and the array has n(v^t - v) + v runs less v^d - v for each pair. The columns form orbits under a matrix of small order that fixes the shared coordinates, and some families leave out the last columns of the last orbit. The search and the program are those of smolen-2026-12-cphf-restricted-pairs. The arrays follow by the expansion of Sherwood, Martirosyan and Colbourn (2006).

| array | rows of the family | shared coordinates of the pairs |
|---|---|---|
| CA(237; 4, 17, 3) | 3 | none |
| CA(1745; 4, 25, 5) | 3 | 3 |
| CA(2365; 4, 37, 5) | 4 | 3 |
| CA(2485; 4, 45, 5) | 4 | none |
| CA(2985; 4, 60, 5) | 5 | 3 |
| CA(4753; 4, 19, 7) | 2 | 2 |
| CA(4795; 4, 21, 7) | 2 | none |
| CA(9245; 5, 20, 5) | 3 | 3 |
| CA(11845; 5, 25, 5) | 4 | 4, 2 |
| CA(12485; 5, 27, 5) | 4 | none |
| CA(15485; 5, 36, 5) | 5 | 3 |
| CA(18105; 5, 45, 5) | 6 | 4 |
| CA(18605; 5, 48, 5) | 6 | 3 |
| CA(48013; 5, 21, 7) | 3 | 4 |
| CA(50071; 5, 24, 7) | 3 | 3 |
| CA(62419; 5, 30, 7) | 4 | 4, 4 |
| CA(67207; 5, 36, 7) | 4 | none |
| CA(43745; 6, 16, 5) | 3 | 5 |
| CA(71865; 6, 25, 5) | 5 | 5, 5 |
| CA(350539; 6, 21, 7) | 3 | 4 |
| CA(468181; 6, 28, 7) | 4 | 4 |
| CA(571417; 6, 35, 7) | 5 | 5 |
| CA(587881; 6, 36, 7) | 5 | 3 |

Built from: nothing. Every search starts from random vectors given by the seed.

Program: `programs/orb4.cpp` in this folder, the same file as in smolen-2026-12-cphf-restricted-pairs. The arguments are t, v, orbit length, number of orbits, rows, seed, most moves, tries per move, tabu length, the output file, the shared coordinates of the pairs (or -) and the columns left out (or -). The search stops on moves and not on time.

    g++ -std=c++17 -O3 -march=native -o orb4 programs/orb4.cpp
    ./orb4 4 3 4 5 3 1 494 4 3 CPHF_3_17_3_4.txt - 17,18,19
    ./orb4 4 5 5 5 3 1 40320 4 3 CPHF_3_25_5_4.txt 3 -
    ./orb4 4 5 4 10 4 11 1548904 4 3 CPHF_4_37_5_4.txt 3 37,38,39
    ./orb4 4 5 5 9 4 9 921142 4 3 CPHF_4_45_5_4.txt - -
    ./orb4 4 5 5 12 5 2 278508 4 3 CPHF_5_60_5_4.txt 3 -
    ./orb4 4 7 3 7 2 2 475039 4 3 CPHF_2_19_7_4.txt 2 19,20
    ./orb4 4 7 3 7 2 9 5672857 4 3 CPHF_2_21_7_4.txt - -
    ./orb4 5 5 5 4 3 2 213962 4 3 CPHF_3_20_5_5.txt 3 -
    ./orb4 5 5 5 5 4 1 10380 4 3 CPHF_4_25_5_5.txt 4,2 -
    ./orb4 5 5 6 5 4 9 686377 4 3 CPHF_4_27_5_5.txt - 27,28,29
    ./orb4 5 5 6 6 5 1 11124 4 3 CPHF_5_36_5_5.txt 3 -
    ./orb4 5 5 5 9 6 1 1748 4 3 CPHF_6_45_5_5.txt 4 -
    ./orb4 5 5 6 8 6 1 2172 4 3 CPHF_6_48_5_5.txt 3 -
    ./orb4 5 7 6 4 3 1 45468 4 3 CPHF_3_21_7_5.txt 4 21,22,23
    ./orb4 5 7 6 4 3 1 3118 4 3 CPHF_3_24_7_5.txt 3 -
    ./orb4 5 7 6 5 4 1 1953 4 3 CPHF_4_30_7_5.txt 4,4 -
    ./orb4 5 7 6 6 4 1 5627 4 3 CPHF_4_36_7_5.txt - -
    ./orb4 6 5 4 4 3 1 17579 4 3 CPHF_3_16_5_6.txt 5 -
    ./orb4 6 5 5 5 5 1 19810 4 3 CPHF_5_25_5_6.txt 5,5 -
    ./orb4 6 7 7 3 3 8 32558 4 3 CPHF_3_21_7_6.txt 4 -
    ./orb4 6 7 7 4 4 1 13659 4 3 CPHF_4_28_7_6.txt 4 -
    ./orb4 6 7 7 5 5 1 4920 4 3 CPHF_5_35_7_6.txt 5 -
    ./orb4 6 7 6 6 5 1 1142 4 3 CPHF_5_36_7_6.txt 3 -

AI tools used: yes
