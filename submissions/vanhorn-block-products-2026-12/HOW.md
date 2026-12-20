# Strength two products with extra columns on translation blocks

## Construction

Take one block of v rows out of a developed covering array before forming a product. In each surviving block, every old column still takes every symbol. An extra column can therefore be constant on a block. We use the block labels to carry rows of a third array. This lets us add 13 columns to a product of width 297 and 27 columns to one of width 351.

## Built from

Use table/arrays at commit 9f3b76756780c5a4b08306a9e20809c6e59ae225. Each claims.csv row gives the input files in order A, B and optionally H.

Giovanni Arangio's developed arrays are CA_88_2_16_8.txt, CA_104_2_32_8.txt, CA_117_2_27_9.txt, CA_144_2_81_9.txt and CA_400_2_32_16.txt. The use of a block-constant column builds on Yang Yu's construction in submission 311. The ingredients CA_64_2_9_8.txt and CA_81_2_10_9.txt come from Aaron Dwyer's CA_Database via CAs. CA_256_2_17_16.txt is the table's fuseBushtCA realization. CA_98_2_11_9.txt is Matt Van Horn's earlier extension. CA_105_2_13_9.txt is the CAs realization of the array of Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas (2006). The products build on their work and on Colbourn and Torres-Jimenez (2013).

## Program

Use the following deterministic recipe with indices starting at zero. Keep all input orders. There is no random search.

1. Let B have m rows and l columns. Split A into consecutive blocks of v rows. In each column of A, rename the symbol in row i of block zero to i for i from 0 through v minus one. Apply that permutation throughout that column. Remove block zero. Call the number of remaining blocks d.
2. In this top part repeat each column l times consecutively. Below each group of copies put B.
3. When H is omitted, take H equal to B. Append a group of l columns. In each top block numbered j starting at zero put the symbol j modulo v throughout that group. Put B below it.
4. For width 310 take H rows 0, 1, 2, 3, 9, 21, 33 in that order. For width 378 take H rows 0 through 11. Append as many columns as H has. Repeat each chosen H row throughout one successive top block. For each added column separately fill the remaining blocks in order with the symbols absent from its chosen rows, in increasing order, then with zeros. Put the remaining m rows of H below, preserving their order.

For width 310 the seven labels use at least four symbols in each column and five blocks remain. For width 378 the first nine labels already include every symbol in each column.

Columns copied from the same A column meet in B. Distinct A columns keep all unequal pairs because the removed rows became constant. Corresponding columns of B supply all equal pairs, and distinct columns of B supply every pair. Each added column uses every block label, so it sees all pairs with each old column. Pairs inside the added group contain all rows of H.

AI tools used: yes
