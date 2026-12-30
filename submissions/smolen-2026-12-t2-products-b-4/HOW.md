# 9 covering arrays of strength 2 from products of table arrays

8 of these 9 arrays have fewer rows than the smallest size the table lists for that many columns. The other one equals it, where no array was on file. They have 5 to 7 symbols. They are products of strength 2 arrays the table already holds, and of a few arrays the R package CAs constructs.

Construction: the PCA product and the direct product with constant rows of strength 2 covering arrays (Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006, and Colbourn and Torres-Jimenez 2013).

## The two products

A partitioned covering array has its columns in two groups. On the first group it has v rows that are constant, one for each symbol. The PCA product of two such arrays with N1 and N2 rows has N1 + N2 - v rows. If the first array has k1 and k2 columns in its two groups and the second has l1 and l2, the product has k1 l1 + k1 l2 + k2 l1 columns.

The direct product with constant rows takes two arrays with N1 and N2 rows and k1 and k2 columns. If s1 rows of the first and s2 rows of the second can be made constant together, the product has N1 + N2 - min(v, s1 + s2) rows and k1 k2 columns.

Some arrays here use one product and some use two or three, one inside another. `claims.csv` says for each array which products it uses and on which ingredients. The steps are in `programs/nodes/`, one file per array.

## What was found

The partitioned form of each ingredient is found by `CA_to_PCA` of the R package CAs (Ulrike Groemping). A table array can have a better partitioned form than the one behind the sizes the table lists, and then its products are wider or smaller. That is where these arrays come from.

## Files

Built from: 13 arrays of the table, listed here with who made each.

- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(136; 2, 524, 7)), Bai XunDi (the post-optimisations): `CA_133_2_505_7.txt`
- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(139; 2, 535, 7)), Bai XunDi (the post-optimisations): `CA_135_2_526_7.txt`
- Christopher Smolen (the starting array CA(55; 2, 55, 5) of the table's CA(55; 2, 60, 5)), Bai XunDi (the post-optimisations): `CA_55_2_61_5.txt`
- Lkhagvajargal Batzorig: `CA_34_2_9_5.txt`, `CA_54_2_13_6.txt`
- O. Uğur: `CA_47_2_39_5.txt`
- Oleksii Kukuiev: `CA_42_2_8_6.txt`, `CA_104_2_84_7.txt`, `CA_105_2_86_7.txt`, `CA_106_2_87_7.txt`, `CA_110_2_96_7.txt`
- Oleksii Kukuiev (the starting array CA(110; 2, 96, 7)), Bai XunDi (the post-optimisation): `CA_109_2_92_7.txt`
- 김동현 (Sogang University): `CA_65_2_221_5.txt`

The other ingredients are made by the R package CAs. They are `recBoseCA_PCA` (1 use).

The folder `programs/ingredients/` holds the ingredients as the program reads them. A file named `T_N_2_k_v.txt` is the table array `CA_N_2_k_v.txt` in partitioned form, which is the same array with its rows and columns in another order. Where the table array has free cells, they hold the most common symbol of their row. A file named `CAs_N_2_k_v.txt` was made by a construction of CAs.

Program: `programs/build_tree.R` rebuilds each array exactly from its steps. It needs R with the package CAs (version 0.24.4 was used). The seed is set inside the program. From the folder `programs`, inside a copy of the repository, one array is rebuilt with

    Rscript build_tree.R nodes/CA_135_2_71130_5.csv ../CA_135_2_71130_5.txt ../../../table/arrays

and the same line with the other file names rebuilds the others. `CA_to_PCA`, `productPCA` and `productCA` of CAs do the work.

AI tools used: yes
