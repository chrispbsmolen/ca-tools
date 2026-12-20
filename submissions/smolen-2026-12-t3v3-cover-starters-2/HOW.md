# CA(93; 3, 46, 3) from a cover starter

Construction: a cover starter of length 46 (the framework of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012, used at strength 3), as in smolen-2026-12-t3v3-cover-starters. Columns are indexed by Z_46, the symbol group Z_2 swaps 0 and 1, and 2 is fixed. Rows 0 to 45 are the 46 cyclic shifts of the starter x (column c of row i is x[(c + i) mod 46]), rows 46 to 91 are the same with 0 and 1 swapped, and row 92 is all 2s.

x = 1011211022012100202020020111011002102122101022

Built from: nothing. The starter was found by simulated annealing from a random start given by the seed.

Program: `programs/st.cpp` in this folder. The arguments are t, v, k, number of starters, size of the symbol cycle, number of fixed symbols, number of constant rows, seed, moves, starting and final temperature, and the output file. The search stops on moves and not on time. The command was run a second time and gave the identical file.

    g++ -O3 -march=native -o st programs/st.cpp
    ./st 3 3 46 1 2 1 1 31 1500000000 1 0.15 CA_93_3_46_3.txt

AI tools used: yes
