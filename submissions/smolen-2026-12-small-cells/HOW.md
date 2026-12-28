# Six small covering arrays at strength 2 and 3

Five of these arrays have the size the table cites for their cell, where no array was on file. They are CA(45; 3, 14, 3), CA(51; 3, 16, 3), CA(81; 3, 32, 3), CA(102; 2, 6, 10) and CA(22; 2, 9, 4). The sixth, CA(109; 2, 7, 10), is two rows below the cited 111.

Construction: cover starters at strength 3 found by exhaustive search (45 and 51 rows), Chateauneuf-Kreher doubling (81 rows), and starter rows developed under a group on the symbols with fixed symbols, found by tabu search (102, 109 and 22 rows). Each is described below.

## CA(45; 3, 14, 3) and CA(51; 3, 16, 3)

Starters developed under a group. This is the strength 3 group construction of Chateauneuf, Colbourn and Kreher 1999, with the starting array made from the cyclic shifts of one vector, as Meagher and Stevens 2005 do at strength 2. No symbol is fixed. The columns are indexed by Z_k and the symbols are Z_3. The array is the three constant rows, followed by the rows whose entry in column c is x[(c + i) mod k] + a (mod 3), for a = 0, 1, 2 and i = 0, ..., k-1, where x is the starter. So N = 3k + 3.

`programs/starter3g.c` tests every starter with x[0] = 0. For k = 14 it finds 28, and the first in its order is x = 01120200221010. For k = 16 it finds 64, and the first is x = 0121101110200100. The same search finds no starter for k = 10, 11, 12, 13, 15 and 17.

## CA(81; 3, 32, 3)

Chateauneuf-Kreher doubling. Let A be the CA(51; 3, 16, 3) above and B the first 16 columns of `table/arrays/CA_15_2_20_3_fd13075b.txt`, a CA(15; 2, 20, 3). The rows are [A | A], then [B | B+1] and [B | B+2] with entries mod 3. That is 51 + 2 x 15 = 81 rows on 32 columns.

## CA(102; 2, 6, 10)

An incomplete transversal design with a hole of size 2, from a quasi-difference matrix, with the hole filled. The symbols 0 to 7 are the elements of Z_2 x Z_2 x Z_2 and the symbols 8 and 9 are fixed. D is a matrix with 6 rows and 12 columns. Row i holds the two fixed symbols in columns 2i and 2i+1 and group elements elsewhere. For any two rows, the differences on the 8 columns where both hold group elements are the 8 group elements, each once.

Each column of D gives 8 rows of the array, by adding each group element to its group entries and leaving the fixed symbols alone. That is 96 rows, and they cover every pair of symbols except the pairs of two fixed symbols. Six more rows over 8 and 9 cover those. They are six columns of the 6-row binary covering array of Kleitman and Spencer and of Katona. In column j of these six rows the 9s stand in the rows of the j-th 3-subset of {0, ..., 5} that contains 0, in lexicographic order.

D was found by tabu search on the number of missing differences (seed 1, zero after 163,327 steps). It is printed in `programs/recipe_log.txt`.

## CA(109; 2, 7, 10)

Starter rows developed under a group on the symbols with one fixed symbol (the group construction of Meagher and Stevens 2005), with no symmetry on the columns. The symbols 0 to 8 are the elements of Z_3 x Z_3, where the symbol a + 3b is the pair (a, b), and the symbol 9 is fixed. D is a matrix with 7 rows and 12 columns. Row i holds the fixed symbol once, in column i, and every other entry of D is a group element. For any two rows, the differences on the 10 columns where both hold group elements include all 9 group elements. Without the fixed symbol, a matrix with this property is a difference covering array (Yin 2003).

Each column of D gives 9 rows of the array, by adding each group element to its group entries. That is 108 rows. A pair of group symbols in columns i and j of the array is covered by a column of D whose entries in rows i and j have that difference. A pair with the fixed symbol in column i is covered by column i of D, where row i holds the fixed symbol and every other row a group element. The last row is all 9s and covers the pair of two fixed symbols. So N = 109.

D was found by tabu search on the number of missing differences (seed 1, zero after 4,498,859 steps and 22 restarts). It is printed in `programs/recipe_log.txt`.

## CA(22; 2, 9, 4)

Starter rows developed under Z_2 on the symbols, which swaps 0 and 1 and fixes 2 and 3 (two fixed symbols as in Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012). There are 9 starter rows. Each gives two rows of the array, itself and itself with 0 and 1 swapped. Four further rows are free. All 13 rows were searched together by tabu search on the number of uncovered pairs (seed 1, zero after 536 steps).

Built from: `table/arrays/CA_15_2_20_3_fd13075b.txt`, a CA(15; 2, 20, 3) by Christopher Smolen (tabu search), for the 81 rows. The other five arrays use no input array. No array of Torres-Jimenez is an ingredient or start.

Program: `programs/recipe.sh` rebuilds all six arrays and compares each with the file in this folder, byte for byte. It needs a C compiler and python3 and takes a minute or two. Every search stops on a step count and not on time. `programs/recipe_log.txt` records two complete runs. From this folder, inside a copy of the repository:

    bash programs/recipe.sh

The commands it runs are these.

    cc -O3 -o starter3g programs/starter3g.c
    cc -O3 -o qdcov2 programs/qdcov2.c
    cc -O3 -o symtabu programs/symtabu.c
    ./starter3g 14 0 1 1
    python3 programs/build_cyc.py 01120200221010 3 CA_45_3_14_3.txt
    ./starter3g 16 0 1 1
    python3 programs/build_cyc.py 0121101110200100 3 CA_51_3_16_3.txt
    python3 programs/ck_double.py CA_51_3_16_3.txt ../../table/arrays/CA_15_2_20_3_fd13075b.txt 16 3 CA_81_3_32_3.txt
    ./qdcov2 2,2,2 2 6 12 1 200000n matrix_102.txt
    python3 programs/qd_develop.py matrix_102.txt CA_102_2_6_10.txt
    ./qdcov2 3,3 1 7 12 1 5000000n matrix_109.txt
    python3 programs/qd_develop.py matrix_109.txt CA_109_2_7_10.txt
    ./symtabu 2 4 9 9 4 1 100000n CA_22_2_9_4.txt

AI tools used: yes
