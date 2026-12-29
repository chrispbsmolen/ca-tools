# Strength-3 covering arrays over 3 symbols from cover starters of length 42 to 45

Author: Demetrios Richard Pezaris

Construction: a cover starter of length k (the framework of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012, used at strength 3), the same construction as the table's cover-starter arrays on 46 to 50 columns, for k = 42, 43, 44, 45. Columns are indexed by Z_k, the symbol group Z_2 swaps 0 and 1, and 2 is fixed. Rows 0 to k-1 are the k cyclic shifts of the starter x (column c of row i is x[(c + i) mod k]), rows k to 2k-1 are the same with 0 and 1 swapped, and row 2k is all 2s, so N = 2k + 1.

k = 42, N = 85: x = 211121221202202010111022100110122100211110
k = 43, N = 87: x = 1000100022210110201110221021211222011201201
k = 44, N = 89: x = 21121212010210001111201010221000220222110110
k = 45, N = 91: x = 200011012101220021101100201100002020012202122

Built from: nothing. Each starter was found by simulated annealing from a random start given by the seed.

Program: `programs/build.py` rebuilds every array file row for row from the starters above (`python3 programs/build.py`). The starters were found by `programs/cstarter.c`: simulated annealing at a fixed temperature on the starter entries, minimising the number of uncovered pairs (class of column triples under rotation, class of symbol patterns under the swap), with one move in ten rewriting up to three entries so that a currently uncovered pair becomes covered. Its arguments are t, k, size of the symbol cycle, number of fixed symbols, number of starters, constant-row mode, seed, CPU-time limit in seconds, starting and final temperature, moves per cycle, and the share of repair moves. A run ends when a starter is found or the time limit is reached.

    cc -O2 -o cstarter programs/cstarter.c -lm
    ./cstarter 3 42 2 1 1 1 42 6000 1.15 1.15 100000000 0.1
    ./cstarter 3 43 2 1 1 1 34 2400 1.0 1.0 100000000 0.1
    ./cstarter 3 44 2 1 1 1 32 2400 1.0 1.0 100000000 0.1
    ./cstarter 3 45 2 1 1 1 21 280 0.9 0.9 100000000 0.1

Every column triple of every file was checked by two independent exhaustive checkers and by ca_verify.py.

AI tools used: yes
