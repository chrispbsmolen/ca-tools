# Seven covering arrays of strength 2, by K. Itsuwa

Construction: column extension and row deletion from arrays of the table, with the uncovered pairs repaired by simulated annealing and tabu search.

| array | size in the table before | starting array in table/arrays | change |
|---|---|---|---|
| CA(53; 2, 56, 5) | 55 | `CA_53_2_54_5.txt` | two columns added at the same number of rows |
| CA(97; 2, 72, 7) | 101 | `CA_97_2_71_7.txt` | one column added at the same number of rows |
| CA(97; 2, 195, 6) | 98 | `CA_97_2_192_6.txt` | three columns added at the same number of rows |
| CA(57; 2, 75, 5) | 58 | `CA_57_2_72_5.txt` | three columns added at the same number of rows |
| CA(56; 2, 64, 5) | 57 | `CA_56_2_62_5.txt` | two columns added at the same number of rows |
| CA(185; 2, 27, 10) | 186 | `CA_186_2_27_10.txt` | one row deleted |
| CA(220; 2, 20, 12) | 221 | `CA_221_2_20_12.txt` | one row deleted |

Built from: the seven arrays of the table named above. Their makers are in the credit of each claim. The start of CA(53; 2, 56, 5) could not be confirmed from K. Itsuwa's records. The start given here was found by comparing the files. CA(53; 2, 56, 5) has 42 columns that are identical to columns of CA(53; 2, 54, 5).

Program: the steps below. There is no single search program to share, and the searches are random, so each array file is its own record.

1. Take the starting array.
2. Delete a row, or add a column.
3. Keep a table of how often each pair of symbols occurs in each pair of columns. Change single entries, chosen from the pairs that are not covered, and accept changes by simulated annealing or by a tabu search. Update the table of pairs after each change.
4. Stop when no pair is missing, and go on with the next row or column.

AI tools used: yes. Gemini was used to verify code, to check the arrays and for background research on the table.

K. Itsuwa's papers and checking programs for these arrays are at https://github.com/Kokyrt/math-results-2026/tree/main/covering-arrays-and-signless-laplacian-2027.
