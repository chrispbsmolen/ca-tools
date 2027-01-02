# Fifteen covering arrays of strength 2 and 3, by K. Itsuwa

Construction: rows and columns added to an array of the table, or rows removed from it, with the uncovered combinations repaired by tabu search.

| array | size in the table before | starting array | change |
|---|---|---|---|
| CA(503; 3, 16, 6) | 505 | `CA_505_3_16_6.txt`, by Juan Antonio Hernández Juárez | two rows removed |
| CA(544; 3, 19, 6) | 546 | `CA_546_3_19_6.txt`, by Rushikesh Jawale, Dohyeon Kim, Jayden Ling and Oleksii Kukuiev | two rows removed |
| CA(43; 2, 194, 4) | 44 | `CA_43_2_191_4.txt`, by Giovanni Arangio, Piyush Kumar, Yang Yu and Josh Means | three columns added |
| CA(44; 2, 291, 4) | 48 | `CA_44_2_287_4.txt`, by Muhamat Mohamed and Antigravity | four columns added |
| CA(48; 2, 462, 4) | 49 | `CA_48_2_444_4.txt`, by Muhamat Mohamed | eighteen columns added |
| CA(66; 2, 226, 5) | 67 | `CA_66_2_225_5.txt`, by Muhamat Mohamed | one column added |
| CA(67; 2, 237, 5) | 68 | `CA_67_2_230_5.txt`, by Muhamat Mohamed | seven columns added |
| CA(66; 2, 26, 6) | 67 | `CA_66_2_25_6.txt`, by Lkhagvajargal Batzorig | one column added |
| CA(77; 2, 18, 7) | 81 | `CA_77_2_17_7.txt`, by Jacob Earl | one column added |
| CA(78; 2, 19, 7) | 81 | `CA_77_2_18_7.txt`, of this submission | one row and one column added |
| CA(100; 2, 73, 7) | 102 | `CA_97_2_72_7.txt`, by K. Itsuwa and Muhamat Mohamed | three rows and one column added |
| CA(114; 2, 120, 7) | 115 | `CA_112_2_119_7.txt`, by Muhamat Mohamed and Antigravity | two rows and one column added |
| CA(117; 2, 124, 7) | 118 | `CA_115_2_123_7.txt`, by Muhamat Mohamed and Antigravity | two rows and one column added |
| CA(122; 2, 152, 7) | 123 | `CA_120_2_151_7.txt`, by Muhamat Mohamed and Antigravity | two rows and one column added |
| CA(220; 2, 171, 10) | 222 | `CA_220_2_170_10.txt`, by Alexander LaVerdi, Christopher Smolen and Bai XunDi | one column added |

Built from: the arrays named above. They are in table/arrays or in this folder.

Program: the steps below. The searches are random, so each array file is its own record.

1. Take the starting array.
2. Add the new rows and columns, or remove rows.
3. Run a tabu search aimed at the uncovered combinations until none is missing. In the arrays CA(43; 2, 194, 4), CA(44; 2, 291, 4), CA(48; 2, 462, 4) and CA(67; 2, 237, 5) the old columns were kept fixed. The two arrays of strength 3 lost one row at a time, with a repair after each.

AI tools used: yes. Gemini was used to verify code, to check the arrays and for background research on the table.

K. Itsuwa's search log, the SHA-256 of every starting array and the checking programs are at https://github.com/Kokyrt/math-results-2026/tree/main/covering-arrays-and-signless-laplacian-2027.
