# Strength-three partial doubling

AI tools used: yes

Construction: Chateauneuf–Kreher partial doubling as in [Dohyeon Kim's recipe](https://github.com/chrispbsmolen/ca-tools/blob/a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810/submissions/kimdohyeon-t3-partial-doubling-2026-12/HOW.md). Rushikesh Jawale used OpenAI Codex to search, construct and check these instances. No new method is claimed.

Built from: the exact pairs below in [Christopher Smolen's ca-tools](https://doi.org/10.5281/zenodo.24168008) at a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810. Locations, credits and checksums follow. Extract zip members and decompress .gz files before use. All file orders are preserved.

Program: deterministic recipe. For each pair take A with h columns and B with d+1 columns, both on v symbols numbered from zero. First output every A row with its first d entries appended in order. Next, for each B row in file order and, within that row, for shifts s from 1 through v-1, write the first d entries of B, repeat its last entry h-d times, then append its first d entries with s added modulo v. Use single spaces, no headings and LF after every row.

Every triple with distinct original columns is covered by A. A also handles an original and its twin with equal values. For unequal values the difference fixes the shift. The original value and the requested third value (subtract the shift for a twin) then specify a pair of distinct B coordinates. B covers it. The result has h+d columns and rows(A) + (v-1) × rows(B) rows.

Local checks matched the verified input digests, checked all pairs of B, compared the inherited rows and checked every shift block against B. These checks rely on the table's verification of A.

| Output | A | B | d |
|---|---|---|---:|
| CA_2280_3_6450_6.txt | CA_2100_3_6448_6.txt | CA_36_2_3_6.txt | 2 |
| CA_2285_3_6451_6.txt | CA_2100_3_6448_6.txt | CA_37_2_4_6.txt | 3 |
| CA_2295_3_6452_6.txt | CA_2100_3_6448_6.txt | CA_39_2_5_6.txt | 4 |
| CA_2305_3_6453_6.txt | CA_2100_3_6448_6.txt | CA_41_2_6_6.txt | 5 |
| CA_2310_3_6455_6.txt | CA_2100_3_6448_6.txt | CA_42_2_8_6.txt | 7 |

## Ingredients

- table/arrays/CA_36_2_3_6.txt — Christopher Smolen. SHA-256 of canonical text: 27908032404f2433ec2aa61c23082e494135ef58631040d37f5652a0ab39a62a

- table/arrays/CA_37_2_4_6.txt — Myra B. Cohen. SHA-256 of canonical text: 6f5acda35e3eea74fa587dfef1fa84abe38bd2db35c7877b3c6861bc3168cfeb

- table/arrays/CA_39_2_5_6.txt — Myra B. Cohen. SHA-256 of canonical text: e8f49fefd95126c02ab60ff154bb0d9b0a05893a058cdb758efe88282a609ca9

- table/arrays/CA_41_2_6_6.txt — Kokkala, Meagher, Naserasr, Nurmela, Ostergard and Stevens 2020. SHA-256 of canonical text: a959485833a56845ea35ef65e4deb53faf2d1e14f3790ad48f252bfc994e2808

- table/arrays/CA_42_2_8_6.txt — Oleksii Kukuiev. SHA-256 of canonical text: 67915fc87237d580cb6ed2e56245a3befb4128ab5f57ada5d9f1384608b39abf

- https://zenodo.org/records/25620745/files/repaired-3way-part12.zip::CA_2100_3_6448_6.txt — Ashish Bharti. SHA-256 of canonical text: 5b06acd8dd2465d6f9c70b408bf4045122ea15bb74cbf4da61b93ffbc8f87cbf
