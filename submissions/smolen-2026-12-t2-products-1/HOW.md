# 64 covering arrays of strength 2 from products of table arrays, part 1 of 4

63 of these 64 arrays have fewer rows than the smallest size the table lists for that many columns. The other one equals it, where no array was on file. They have 4 to 8 symbols. They are products of strength 2 arrays the table already holds, and of a few arrays the R package CAs constructs.

Construction: the PCA product and the direct product with constant rows of strength 2 covering arrays (Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006, and Colbourn and Torres-Jimenez 2013).

## The two products

A partitioned covering array has its columns in two groups. On the first group it has v rows that are constant, one for each symbol. The PCA product of two such arrays with N1 and N2 rows has N1 + N2 - v rows. If the first array has k1 and k2 columns in its two groups and the second has l1 and l2, the product has k1 l1 + k1 l2 + k2 l1 columns.

The direct product with constant rows takes two arrays with N1 and N2 rows and k1 and k2 columns. If s1 rows of the first and s2 rows of the second can be made constant together, the product has N1 + N2 - min(v, s1 + s2) rows and k1 k2 columns.

Some arrays here use one product and some use two or three, one inside another. `claims.csv` says for each array which products it uses and on which ingredients. The steps are in `programs/nodes/`, one file per array.

## What was found

The partitioned form of each ingredient is found by `CA_to_PCA` of the R package CAs (Ulrike Groemping). A table array can have a better partitioned form than the one behind the sizes the table lists, and then its products are wider or smaller. That is where these arrays come from.

## Files

Built from: 36 arrays of the table, listed here with who made each.

- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(136; 2, 524, 7)), Bai XunDi (the post-optimisations): `CA_133_2_505_7.txt`
- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(139; 2, 535, 7)), Bai XunDi (the post-optimisations): `CA_135_2_526_7.txt`
- Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation): `CA_36_2_89_4.txt`, `CA_37_2_95_4.txt`, `CA_38_2_99_4.txt`, `CA_39_2_106_4.txt`
- David Christie & Kristina Stefanitsis: `CA_92_2_18_8.txt`, `CA_98_2_19_8.txt`, `CA_110_2_36_8.txt`
- Jack Yuan: `CA_145_2_640_7.txt`, `CA_147_2_672_7.txt`, `CA_193_2_905_8.txt`
- Jacob Earl: `CA_24_2_17_4.txt`, `CA_70_2_14_7.txt`, `CA_77_2_17_7.txt`, `CA_84_2_21_7.txt`, `CA_113_2_37_8.txt`, `CA_138_2_103_8.txt`, `CA_144_2_160_8.txt`
- Josh Means: `CA_40_2_171_4.txt`, `CA_41_2_176_4.txt`, `CA_42_2_183_4.txt`
- Lkhagvajargal Batzorig: `CA_55_2_9_7.txt`
- Oleksii Kukuiev: `CA_93_2_64_7.txt`, `CA_121_2_81_8.txt`, `CA_129_2_84_8.txt`, `CA_137_2_102_8.txt`
- Oleksii Kukuiev (the starting array CA(137; 2, 102, 8)), Bai XunDi (the post-optimisation): `CA_135_2_100_8.txt`
- Oleksii Kukuiev (the starting array CA(178; 2, 732, 8)), Bai XunDi (the post-optimisation): `CA_176_2_734_8.txt`
- Oleksii Kukuiev (the starting array CA(181; 2, 734, 8)), Bai XunDi (the post-optimisation): `CA_180_2_734_8.txt`
- Oleksii Kukuiev (the starting array CA(182; 2, 738, 8)), Bai XunDi (the post-optimisation): `CA_181_2_741_8.txt`
- Oleksii Kukuiev (the starting array CA(185; 2, 746, 8)), Bai XunDi (the post-optimisation): `CA_184_2_748_8.txt`
- Oleksii Kukuiev (the starting array CA(30; 2, 30, 4)), Bai XunDi (the post-optimisation): `CA_29_2_29_4.txt`, `CA_30_2_31_4.txt`
- Yang Yu: `CA_88_2_17_8.txt`
- 김동현 (Sogang University): `CA_81_2_20_7.txt`

The other ingredients are made by the R package CAs. They are `CS_MS` (2 uses), `SCA_Bose` (12 uses), `recBoseCA_PCA` (5 uses).

The folder `programs/ingredients/` holds the ingredients as the program reads them. A file named `T_N_2_k_v.txt` is the table array `CA_N_2_k_v.txt` in partitioned form, which is the same array with its rows and columns in another order. A file named `CAs_N_2_k_v.txt` was made by a construction of CAs.

Program: `programs/build_tree.R` rebuilds each array exactly from its steps. It needs R with the package CAs (version 0.24.4 was used). The seed is set inside the program. From the folder `programs`, inside a copy of the repository, one array is rebuilt with

    Rscript build_tree.R nodes/CA_44_2_264_4.csv ../CA_44_2_264_4.txt ../../../table/arrays

and the same line with the other file names rebuilds the others. `CA_to_PCA`, `productPCA` and `productCA` of CAs do the work.

AI tools used: yes
