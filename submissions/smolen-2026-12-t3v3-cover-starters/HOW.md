# Three strength-3 ternary arrays from cover starters

Construction: cover starters of length 47, 48 and 49 (the framework of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012, used at strength 3). Columns are indexed by Z_k, the symbol group Z_2 swaps 0 and 1, and 2 is fixed. Rows 0 to k-1 are the k cyclic shifts of the starter x (column c of row i is x[(c + i) mod k]), rows k to 2k-1 are the same with 0 and 1 swapped, and the last row is all 2s, so N = 2k + 1.

CA(95; 3, 47, 3): x = 20202012011011110212201100201110122100211112222

CA(97; 3, 48, 3): x = 221211112001021010222121010221020102100110011200

CA(99; 3, 49, 3): x = 2011100021022021211002001000010210122002122111022

Built from: nothing. Each starter was found by simulated annealing from a random start given by the seed.

Program: `programs/st.cpp` in this folder. The arguments are t, v, k, number of starters, size of the symbol cycle, number of fixed symbols, number of constant rows, seed, moves, starting and final temperature, and the output file. The search stops on moves and not on time. Each command below was run a second time and gave the identical file.

    g++ -O3 -march=native -o st programs/st.cpp
    ./st 3 3 47 1 2 1 1 21 60000000 1 0.15 CA_95_3_47_3.txt
    ./st 3 3 48 1 2 1 1 11 15000000 1 0.15 CA_97_3_48_3.txt
    ./st 3 3 49 1 2 1 1 1 1000000 1 0.15 CA_99_3_49_3.txt

AI tools used: yes
