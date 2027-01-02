# 24 covering arrays of strength 2, 3 and 4, by Josh Means

Construction: searches with a forced symmetry, annealing and repair, one line for each array below.

Built from: no array of another submitter and no array of the table. CA_466_3_17_6.txt and CA_484_3_18_6.txt are built on CA_441_3_16_6.txt of this submission.

Steps taken from the literature: the orthogonal array of Bush 1952, symbol fusion (Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010), the doubling step of Chateauneuf and Kreher 2002, development of arrays under a group (Chateauneuf, Colbourn and Kreher 1999; Meagher and Stevens 2005), cubics over GF(7) as a start for strength 4, simulated annealing (Cohen, Gibbons, Mugridge and Colbourn 2003) and tabu search (Nurmela 2004). Fusing a different symbol in each column of a Bush array (CA_467, CA_474 and CA_2151) is already in submission bharti-2026-12-fused-bush by Ashish Bharti. It was found separately here and is not claimed as new.

Program: the array file is the record. Several arrays were found by random searches, so a new run need not give the same array.

AI tools used: yes. Duet, an AI working for Josh Means, ran the searches and found the arrays. Josh Means directed the work and the checks.

## The arrays

| array | file | best known | how |
|---|---|---|---|
| CA(45; 2, 9, 6) | CA_45_2_9_6.txt | 46 | A pairs array with 6 symbols and 9 columns, found by a search that forced a symmetry on the rows, finished by a plain search. |
| CA(276; 3, 10, 6) | CA_276_3_10_6.txt | 284 for k = 7, 298 for k = 8, 336 for k = 9 and 10 | Simulated annealing with a forced symmetry group on the rows (a group of order 40, Z5 x Q8, for the 8-column version, which acts on the columns and on the symbols as one 5-cycle with one fixed symbol); the 10-column array came from the same symmetry search racing at 300 to 320 rows, and a 301-row array was shrunk to 276. The seed rows and the exact rebuild rules for the 10-column array are not recorded, so the array file is the record. Deleting columns keeps 276 rows for 9, 8 and 7 columns. |
| CA(441; 3, 16, 6) | CA_441_3_16_6.txt | 444 for k = 14, 474 for k = 15, 505 for k = 16 | The 16 columns are the elements of GF(16); a group of order 960 acts on the columns and on the symbols (5 symbols cycle, 1 is fixed). 4 seed rows are closed under 2 rules (a column move together with a symbol map), giving row orbits of 1, 80, 120 and 240; the seeds were chosen by a weighted cover over whole row groups. The first 14, 15 and 16 columns each keep 441 distinct rows. |
| CA(466; 3, 17, 6) | CA_466_3_17_6.txt | 541 | Built on CA_441_3_16_6.txt of this submission, kept whole: its 441 rows with a new 17th column plus 25 extra rows found by annealing and repair; 441 + 25 = 466. |
| CA(484; 3, 18, 6) | CA_484_3_18_6.txt | 546, from the k = 19 row | Built on CA_441_3_16_6.txt of this submission: 440 of its 441 rows are kept unchanged in the first 16 columns, plus two new columns and 44 rows from annealing and repair; 440 + 44 = 484. |
| CA(511; 3, 19, 6) | CA_511_3_19_6.txt | 546 | Found by doubling-step search (the doubling step of Chateauneuf and Kreher: each row written twice side by side, then shifted copies of a small strength-2 array added); the exact rebuild rules are not recorded, so the array file is the record. |
| CA(513; 3, 20, 6) | CA_513_3_20_6.txt | 566 | Found by doubling and trimming searches on the same family as CA_511_3_19_6.txt; the exact rebuild rules are not recorded, so the array file is the record. |
| CA(536; 3, 21, 6) | CA_536_3_21_6.txt | 591 derived from k = 22; 624 in the main table | Found by searches on the same family as CA_511_3_19_6.txt; the exact rebuild rules are not recorded, so the array file is the record. |
| CA(541; 3, 22, 6) | CA_541_3_22_6.txt | 591 | The closure of 191 seed rows under one rule of order 3; found by a repair search (tabu-style, memory 3) with that symmetry forced, starting from a pooled 541-row array with 3 combinations missing. |
| CA(546; 3, 25, 6) | CA_546_3_25_6.txt | 601 for k = 23 and 24, derived from k = 24; 624 for k = 25 | Found by symmetry-forced searches on 25 columns; the exact rebuild rules are not recorded, so the array file is the record. |
| CA(467; 3, 9, 7) | CA_467_3_9_7.txt | 469 | The 512-row orthogonal array over GF(8) (Bush; 8 symbols, 9 columns): a different symbol is deleted in each column, the 45 cheapest rows are dropped, and the freed cells are refilled until every triple is covered. |
| CA(474; 3, 10, 7) | CA_474_3_10_7.txt | 477 | GF(8) with x^3 = x + 1: the 512 words a*S0 + b*S1 + c*S2 + SHIFT, 38 of them dropped; each nonzero value is written as the exponent e with 2^e = value; the 511 zero cells are filled with a given digit string (0 to 6) and the rows sorted. A version with a 3-fold symmetry was 3 triples short and breaking the symmetry fixed them. |
| CA(1048; 3, 5, 10) | CA_1048_3_5_10.txt | 1050 | An 840-row part (15 orbits of x -> ax + b over GF(8), symbols 8 and 9 fixed) plus a 208-row part that covers the triples using at most one distinct symbol among 0 to 7, found by a weighted set-cover local search under a random small group (a 5-cycle on symbols with a 5-cycle on columns). |
| CA(2151; 3, 12, 12) | CA_2151_3_12_12.txt | 2158 | Quadratics over GF(13) evaluated at 12 of the 14 conic points (Bush orthogonal array, 2,197 words), one per-column symbol shift/fusion, 46 words dropped and the freed cells refilled. |
| CA(195; 4, 14, 3) | CA_195_4_14_3.txt | 198 | A 13-column, 195-row core with a symmetry pattern, then a 14th column found by an extension search. |
| CA(376; 4, 7, 4) | CA_376_4_7_4.txt | 382; an earlier entry of Josh Means | A symmetry group of order 72 (columns 6+1, symbols of the 7th column split 3+1) gave about 366 rows with 96 combinations missing; this was loosened with a 376-row limit until none was missing. |
| CA(400; 4, 8, 4) | CA_400_4_8_4.txt | 416 | Found by symmetry-forced and annealing searches on 8 columns with 4 symbols; the exact rebuild rules are not recorded, so the array file is the record. |
| CA(495; 4, 10, 4) | CA_495_4_10_4.txt | 496, from the k = 12 row | Started from a symmetry group of order 240 (464 rows, 840 missing), then a subgroup of order 20 (476 rows), then 495 rows with 82 missing, then a run without symmetry until none was missing; the final array has no symmetry left, so the file is the record. |
| CA(999; 4, 8, 5) | CA_999_4_8_5.txt | 1000, from the k = 9 row | A 925-row array with a linear code of dimension 2 and one multiplier missed 300 combinations; all rules but the multiplier were dropped, 72 rows added, and slow cooling reached 997 rows with 4 missing and, with no rules, 999 rows with none. |
| CA(1556; 4, 6, 6) | CA_1556_4_6_6.txt | 1612 | Found by annealing searches (single-cell annealing after symmetry starts from two 5-cycles on symbols); the exact rebuild rules are not recorded, so the array file is the record. |
| CA(1825; 4, 7, 6) | CA_1825_4_7_6.txt | 1828 | A start per column over GF(7) (cubics over GF(7) read at 7 points), then free one-cell annealing. |
| CA(1953; 4, 8, 6) | CA_1953_4_8_6.txt | 1957 | The 2401 cubics over GF(7) read at 8 points, one symbol deleted per column, the rows with most deleted cells dropped, the freed cells refilled and the array annealed, with and then without symmetry; the exact rebuild rules are not recorded, so the array file is the record. |
| CA(2376; 4, 9, 6) | CA_2376_4_9_6.txt | 2496 | The closure of 13 seed rows under 3 maps of the points (point = 6 x column + symbol): one is a symbol map and one turns the columns in threes; found by annealing inside a symmetry of a 120-element symbol group with columns turning in threes. |
| CA(2607; 4, 10, 6) | CA_2607_4_10_6.txt | 2610 | A symmetry start (PGL(2,5) times the quaternion group, columns 8+1+1; 480 combinations missing at 2586 rows), annealed and closed at 2607 rows after about 40 minutes. |
