# Thirteen covering arrays of strength 2, by K. Itsuwa

Construction: rows and columns added to a smaller array, with the uncovered pairs repaired by tabu search.

| array | size in the table before | starting array | change |
|---|---|---|---|
| CA(86; 2, 22, 7) | 87 | `CA_84_2_21_7.txt`, by Jacob Earl | two rows and one column added |
| CA(124; 2, 157, 7) | 126 | `CA_123_2_155_7.txt`, by Muhamat Mohamed and Antigravity | one row and two columns added |
| CA(125; 2, 158, 7) | 126 | `CA_123_2_155_7.txt`, by Muhamat Mohamed and Antigravity | two rows and three columns added |
| CA(127; 2, 166, 7) | 129 | `CA_126_2_164_7.txt`, by Muhamat Mohamed and Antigravity | one row and two columns added |
| CA(128; 2, 167, 7) | 129 | `CA_126_2_164_7.txt`, by Muhamat Mohamed and Antigravity | two rows and three columns added |
| CA(109; 2, 36, 8) | 110 | `CA_106_2_35_8.txt`, by 김동현 (Sogang University) | three rows and one column added |
| CA(116; 2, 38, 8) | 118 | `CA_113_2_37_8.txt`, by Jacob Earl | three rows and one column added |
| CA(119; 2, 39, 8) | 120 | CA(117; 2, 38, 8), not in the table | two rows and one column added |
| CA(139; 2, 104, 8) | 140 | `CA_138_2_103_8.txt`, by Jacob Earl | one row and one column added |
| CA(155; 2, 176, 8) | 158 | `CA_154_2_169_8.txt`, by Muhamat Mohamed and Antigravity | one row and seven columns added |
| CA(156; 2, 178, 8) | 158 | `CA_154_2_169_8.txt`, by Muhamat Mohamed and Antigravity | two rows and nine columns added |
| CA(140; 2, 32, 9) | 141 | `CA_134_2_31_9.txt`, by Jacob Earl | six rows and one column added |
| CA(151; 2, 85, 9) | 153 | `CA_144_2_84_9.txt`, by Muhamat Mohamed | seven rows and one column added |

Built from: the arrays named above. They are in table/arrays, except CA(117; 2, 38, 8), which K. Itsuwa's paper names as the start of CA(119; 2, 39, 8) and which is not in the table.

Program: the steps below. The searches are random, so each array file is its own record.

1. Take the starting array.
2. Add the new rows and columns. Fill them greedily, so that few pairs of symbols are left uncovered.
3. Run a tabu search aimed at the uncovered pairs. It may change any entry of the array, also those of the starting array. The tabu tenure changes during the search.
4. Stop when no pair is missing.

The papers give search times from 1.6 to 30 seconds.

AI tools used: yes. Gemini was used to verify code, to check the arrays and for background research on the table.

K. Itsuwa's papers and checking programs for these arrays are at https://github.com/Kokyrt/math-results-2026/tree/main/covering-arrays-and-signless-laplacian-2027.
