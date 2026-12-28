# Seven arrays of strength 2 with four symbols

Submitted by email on 2026-12-28 by Ulrike Grömping (BHT).

Construction: product of two partitioned covering arrays (Colbourn and Torres-Jimenez 2013), with the function productPCA of the R package CAs. With D the array read from the table, the code is `productPCA(CA_to_PCA(D), SCA_Bose(4))`.

Built from: the Bose array for four symbols, `SCA_Bose(4)`, with 16 rows and 5 columns, and the seven arrays of `table/arrays` below.

| array | from the table's | made by |
|---|---|---|
| CA(48; 2, 433, 4) | `CA_36_2_89_4.txt` | Christopher Smolen (the starting array), Bai XunDi (the post-optimisation) |
| CA(49; 2, 458, 4) | `CA_37_2_95_4.txt` | the same |
| CA(50; 2, 474, 4) | `CA_38_2_99_4.txt` | the same |
| CA(51; 2, 507, 4) | `CA_39_2_106_4.txt` | the same |
| CA(52; 2, 826, 4) | `CA_40_2_171_4.txt` | Josh Means |
| CA(53; 2, 847, 4) | `CA_41_2_176_4.txt` | Josh Means |
| CA(54; 2, 876, 4) | `CA_42_2_183_4.txt` | Josh Means |

Program: `programs/rebuild.R` runs her code on the seven arrays and compares the results with the files. All seven are the same.

AI tools used: no
