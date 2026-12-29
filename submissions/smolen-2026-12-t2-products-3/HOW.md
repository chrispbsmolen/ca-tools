# 10 covering arrays of strength 2 from products of table arrays, part 3 of 4

9 of these 10 arrays have fewer rows than the smallest size the table lists for that many columns. The other one equals it, where no array was on file. They have 9 symbols. They are products of strength 2 arrays the table already holds, and of a few arrays the R package CAs constructs.

Construction: the PCA product and the direct product with constant rows of strength 2 covering arrays (Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006, and Colbourn and Torres-Jimenez 2013).

## The two products

A partitioned covering array has its columns in two groups. On the first group it has v rows that are constant, one for each symbol. The PCA product of two such arrays with N1 and N2 rows has N1 + N2 - v rows. If the first array has k1 and k2 columns in its two groups and the second has l1 and l2, the product has k1 l1 + k1 l2 + k2 l1 columns.

The direct product with constant rows takes two arrays with N1 and N2 rows and k1 and k2 columns. If s1 rows of the first and s2 rows of the second can be made constant together, the product has N1 + N2 - min(v, s1 + s2) rows and k1 k2 columns.

Some arrays here use one product and some use two or three, one inside another. `claims.csv` says for each array which products it uses and on which ingredients. The steps are in `programs/nodes/`, one file per array.

## What was found

The partitioned form of each ingredient is found by `CA_to_PCA` of the R package CAs (Ulrike Groemping). A table array can have a better partitioned form than the one behind the sizes the table lists, and then its products are wider or smaller. That is where these arrays come from.

## Files

Built from: 11 arrays of the table, listed here with who made each.

- David Christie & Kristina Stefanitsis: `CA_119_2_29_9.txt`
- Jacob Budnitz: `CA_189_2_284_9.txt`, `CA_190_2_285_9.txt`
- Jacob Earl: `CA_144_2_83_9.txt`, `CA_180_2_245_9.txt`
- Josh Means: `CA_207_2_730_9.txt`
- Oleksii Kukuiev: `CA_156_2_100_9.txt`, `CA_160_2_101_9.txt`, `CA_179_2_133_9.txt`
- Oleksii Kukuiev (the starting array CA(229; 2, 997, 9) of the table's CA(229; 2, 1004, 9)), Bai XunDi (the post-optimisations): `CA_225_2_996_9.txt`
- Yang Yu: `CA_117_2_28_9.txt`

The other ingredients are made by the R package CAs. They are `recBoseCA_PCA` (3 uses).

The folder `programs/ingredients/` holds the ingredients as the program reads them. A file named `T_N_2_k_v.txt` is the table array `CA_N_2_k_v.txt` in partitioned form, which is the same array with its rows and columns in another order. A file named `CAs_N_2_k_v.txt` was made by a construction of CAs.

Program: `programs/build_tree.R` rebuilds each array exactly from its steps. It needs R with the package CAs (version 0.24.4 was used). The seed is set inside the program. From the folder `programs`, inside a copy of the repository, one array is rebuilt with

    Rscript build_tree.R nodes/CA_314_2_11026_9.csv ../CA_314_2_11026_9.txt ../../../table/arrays

and the same line with the other file names rebuilds the others. `CA_to_PCA`, `productPCA` and `productCA` of CAs do the work.

AI tools used: yes
