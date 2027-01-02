# Eighteen covering arrays of strength 2, 9 and 10, by K. Itsuwa

Construction: rows and columns added to an array of the table, or rows removed from it, with the uncovered combinations repaired by tabu search.

| array | size in the table before | starting array | change |
|---|---|---|---|
| CA(163; 2, 315, 8) | 166 | `CA_162_2_314_8.txt`, by Christopher Smolen | one row and one column added |
| CA(167; 2, 322, 8) | 169 | `CA_166_2_321_8.txt`, by Christopher Smolen | one row and one column added |
| CA(172; 2, 331, 8) | 174 | `CA_169_2_330_8.txt`, by Muhamat Mohamed and Antigravity | three rows and one column added |
| CA(133; 2, 31, 9) | 134 | `CA_126_2_30_9.txt`, by David Christie and Kristina Stefanitsis | seven rows and one column added |
| CA(198; 2, 298, 9) | 204 | `CA_198_2_297_9.txt`, by Christopher Smolen | one column added |
| CA(221; 2, 172, 10) | 225 | `CA_222_2_171_10.txt`, by Jacob Earl | one row removed, one column added |
| CA(235; 2, 177, 10) | 237 | `CA_232_2_176_10.txt`, by Jacob Earl | three rows and one column added |
| CA(252; 2, 208, 10) | 253 | `CA_250_2_207_10.txt`, by Oleksii Kukuiev | two rows and one column added |
| CA(251; 2, 147, 11) | 252 | `CA_246_2_146_11.txt`, by Oleksii Kukuiev | five rows and one column added |
| CA(318; 2, 227, 12) | 319 | `CA_312_2_226_12.txt`, by Alexander LaVerdi, Christopher Smolen and Bai XunDi | six rows and one column added |
| CA(323; 2, 228, 12) | 326 | `CA_318_2_227_12.txt`, of this submission | five rows and one column added |
| CA(382; 2, 67, 14) | 384 | `CA_381_2_66_14.txt`, by Giovanni Arangio, Piyush Kumar and Josh Means | one row and one column added |
| CA(384; 2, 68, 14) | 391 | `CA_382_2_67_14.txt`, of this submission | two rows and one column added |
| CA(387; 2, 69, 14) | 399 | `CA_384_2_68_14.txt`, of this submission | three rows and one column added |
| CA(2992; 9, 21, 2) | 2995 | `CA_2995_9_21_2.txt`, by Ossama Moustafa | three rows removed |
| CA(4927; 10, 20, 2) | 4937 | `CA_4937_10_20_2.txt`, by Ossama Moustafa | ten rows removed |
| CA(4917; 10, 20, 2) | 4937 | `CA_4927_10_20_2.txt`, of this submission | ten rows removed |
| CA(6972; 10, 22, 2) | 6992 | `CA_6992_10_22_2.txt`, by Ossama Moustafa | twenty rows removed |

Built from: the arrays named above. They are in table/arrays or in this folder.

Program: the steps below. The searches are random, so each array file is its own record.

1. Take the starting array.
2. Add the new rows and columns, or remove rows.
3. Run a tabu search aimed at the uncovered combinations until none is missing. CA(2992; 9, 21, 2) lost one row that covered nothing alone, then rows 1453 and 1965 of what was left, with a repair after each. CA(4927; 10, 20, 2) lost all ten rows at once. CA(4917; 10, 20, 2) lost five rows twice and CA(6972; 10, 22, 2) lost twenty rows at once.

AI tools used: yes. Gemini was used to verify code, to check the arrays and for background research on the table.

K. Itsuwa's search log, the SHA-256 of every starting array and the checking programs are at https://github.com/Kokyrt/math-results-2026/tree/main/covering-arrays-and-signless-laplacian-2027.
