# Strength-three partial doubling

AI tools used: yes

Construction: Chateauneuf–Kreher partial doubling as in [Dohyeon Kim's recipe](https://github.com/chrispbsmolen/ca-tools/blob/a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810/submissions/kimdohyeon-t3-partial-doubling-2026-12/HOW.md). Rushikesh Jawale used OpenAI Codex to search, construct and check these instances. No new method is claimed.

Built from: the exact pairs below in [Christopher Smolen's ca-tools](https://doi.org/10.5281/zenodo.24168008) at a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810. Locations, credits and checksums follow. Extract zip members and decompress .gz files before use. All file orders are preserved.

Program: deterministic recipe. For each pair take A with h columns and B with d+1 columns, both on v symbols numbered from zero. First output every A row with its first d entries appended in order. Next, for each B row in file order and, within that row, for shifts s from 1 through v-1, write the first d entries of B, repeat its last entry h-d times, then append its first d entries with s added modulo v. Use single spaces, no headings and LF after every row.

Every triple with distinct original columns is covered by A. A also handles an original and its twin with equal values. For unequal values the difference fixes the shift. The original value and the requested third value (subtract the shift for a twin) then specify a pair of distinct B coordinates. B covers it. The result has h+d columns and rows(A) + (v-1) × rows(B) rows.

Local checks matched the verified input digests, checked all pairs of B, compared the inherited rows and checked every shift block against B. These checks rely on the table's verification of A.

| Output | A | B | d |
|---|---|---|---:|
| CA_2496_3_10818_6.txt | CA_2316_3_10816_6.txt | CA_36_2_3_6.txt | 2 |
| CA_2511_3_10820_6.txt | CA_2316_3_10816_6.txt | CA_39_2_5_6.txt | 4 |
| CA_2521_3_10821_6.txt | CA_2316_3_10816_6.txt | CA_41_2_6_6.txt | 5 |
| CA_2526_3_10823_6.txt | CA_2316_3_10816_6.txt | CA_42_2_8_6.txt | 7 |
| CA_2546_3_10824_6.txt | CA_2316_3_10816_6.txt | CA_46_2_9_6.txt | 8 |
| CA_2586_3_10828_6.txt | CA_2316_3_10816_6.txt | CA_54_2_13_6.txt | 12 |
| CA_2596_3_10829_6.txt | CA_2316_3_10816_6.txt | CA_56_2_14_6.txt | 13 |
| CA_2621_3_10837_6.txt | CA_2316_3_10816_6.txt | CA_61_2_22_6.txt | 21 |
| CA_2631_3_10838_6.txt | CA_2316_3_10816_6.txt | CA_63_2_23_6.txt | 22 |
| CA_2641_3_10839_6.txt | CA_2316_3_10816_6.txt | CA_65_2_24_6.txt | 23 |
| CA_2646_3_10840_6.txt | CA_2316_3_10816_6.txt | CA_66_2_25_6.txt | 24 |
| CA_2651_3_10842_6.txt | CA_2316_3_10816_6.txt | CA_67_2_27_6.txt | 26 |
| CA_2766_3_10919_6.txt | CA_2316_3_10816_6.txt | CA_90_2_104_6.txt | 103 |
| CA_2801_3_11007_6.txt | CA_2316_3_10816_6.txt | CA_97_2_192_6.txt | 191 |
| CA_2806_3_11017_6.txt | CA_2316_3_10816_6.txt | CA_98_2_202_6.txt | 201 |
| CA_2811_3_11019_6.txt | CA_2316_3_10816_6.txt | CA_99_2_204_6.txt | 203 |
| CA_2816_3_11022_6.txt | CA_2316_3_10816_6.txt | CA_100_2_207_6.txt | 206 |
| CA_2821_3_11028_6.txt | CA_2316_3_10816_6.txt | CA_101_2_213_6.txt | 212 |
| CA_2826_3_11031_6.txt | CA_2316_3_10816_6.txt | CA_102_2_216_6.txt | 215 |
| CA_57051_3_1276_24.txt | CA_31222_3_651_24.txt | CA_1123_2_626_24.txt | 625 |
| CA_58249_3_1276_25.txt | CA_31249_3_651_25.txt | CA_1125_2_626_25.txt | 625 |

## Ingredients

- table/arrays/CA_36_2_3_6.txt — Christopher Smolen. SHA-256 of canonical text: 27908032404f2433ec2aa61c23082e494135ef58631040d37f5652a0ab39a62a

- table/arrays/CA_39_2_5_6.txt — Myra B. Cohen. SHA-256 of canonical text: e8f49fefd95126c02ab60ff154bb0d9b0a05893a058cdb758efe88282a609ca9

- table/arrays/CA_41_2_6_6.txt — Kokkala, Meagher, Naserasr, Nurmela, Ostergard and Stevens 2020. SHA-256 of canonical text: a959485833a56845ea35ef65e4deb53faf2d1e14f3790ad48f252bfc994e2808

- table/arrays/CA_42_2_8_6.txt — Oleksii Kukuiev. SHA-256 of canonical text: 67915fc87237d580cb6ed2e56245a3befb4128ab5f57ada5d9f1384608b39abf

- table/arrays/CA_46_2_9_6.txt — Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006. SHA-256 of canonical text: 8731afcec32c5efb84a20490b3501ba9aa5e1f20da6e0022618c7ddcd9f1e678

- table/arrays/CA_54_2_13_6.txt — Lkhagvajargal Batzorig. SHA-256 of canonical text: 99a7b49c7698cbf337e6fe6601897f3935a8de8ce90a78633a80289911dd0f4b

- table/arrays/CA_56_2_14_6.txt — Lkhagvajargal Batzorig. SHA-256 of canonical text: 5adcc5a538a8158aecb23490e0ba2fbd201372d4a7844bd75653488e6912b585

- table/arrays/CA_61_2_22_6.txt — Ryan Thomas. SHA-256 of canonical text: 5c8460ad4024f2cfba7356c4597fae8d4b90b72d334435fca2a147c23c7454c7

- table/arrays/CA_63_2_23_6.txt — Ryan Thomas. SHA-256 of canonical text: 2d9e7b934db874c459191d2e27440ca59f006d94bc13b0adc7ff97a6fbdfe81e

- table/arrays/CA_65_2_24_6.txt — Ryan Thomas. SHA-256 of canonical text: 1c83ebd464c374ef737741a2f6f2cd2618960bd08bce98ff73b2ae16ed0bd8da

- table/arrays/CA_66_2_25_6.txt — Lkhagvajargal Batzorig. SHA-256 of canonical text: 5c55aea96b33cd8bc4014e9815447c52c38daf4478276f57daa8f618fc74e770

- table/arrays/CA_67_2_27_6.txt — Lkhagvajargal Batzorig. SHA-256 of canonical text: 01b8572774e8eb65d77b28bf308c6c0074b1f3c39a9ad3e4d934395eafcecf72

- table/arrays/CA_90_2_104_6.txt — Christopher Smolen. SHA-256 of canonical text: e4981157d2d8dffa1f701f421799b3b2854fd535fb52e69aa2a6917cf667eb44

- table/arrays/CA_97_2_192_6.txt — Muhamat Mohamed. SHA-256 of canonical text: cb7146ea69defa8c0857af020d40059a85677e808d73e6a1c1e7fb00d01ae26a

- table/arrays/CA_98_2_202_6.txt — Muhamat Mohamed. SHA-256 of canonical text: 9d5ea47569219e880f3611800ac68716042d1ab6ba0a41838c51a3e43a400aad

- table/arrays/CA_99_2_204_6.txt — Muhamat Mohamed. SHA-256 of canonical text: e4c0f6a526fb4c6bdd13b5b4f089218ee7531d5fdde565256a90dbf6b0540d5d

- table/arrays/CA_100_2_207_6.txt — Muhamat Mohamed. SHA-256 of canonical text: f85c01507b4751d12bd900cc835c26b7908537ae3546295aaf2f966fbf2d60ca

- table/arrays/CA_101_2_213_6.txt — Muhamat Mohamed. SHA-256 of canonical text: 2e3c1ed0414383f4e81f8f17a9a22b0a1b4f4a942c90c2af94e07f9b21ffc7e4

- table/arrays/CA_102_2_216_6.txt — Muhamat Mohamed. SHA-256 of canonical text: b8918581d4643cb353cd254edb14d68ca1dfc69a67c57794e316810ff264879e

- https://zenodo.org/records/25688373/files/CA_1123_2_626_24.zip::CA_1123_2_626_24.txt — Josh Means. SHA-256 of canonical text: 54d540947b724bc06a6e9071d20625b61aa6253de5dcc50908b87595a9f9c191

- https://zenodo.org/records/25688373/files/CA_1125_2_626_25.zip::CA_1125_2_626_25.txt — Josh Means. SHA-256 of canonical text: 35245dba630170d7fcfe3332b57e1280a1aafd339db4fa5dca2b388fb0ebaf93

- https://zenodo.org/records/25620745/files/repaired-3way-part09.zip::CA_2316_3_10816_6.txt — Ashish Bharti. SHA-256 of canonical text: 64c56853a100d3899a9362c3e716595e0c155261cbf53cc070cf34198962082f

- https://zenodo.org/records/25620745/files/shared-3way.zip::CA_31222_3_651_24.txt — Ashish Bharti. SHA-256 of canonical text: 53bed2528b665a384e10628e4fe72b719517a07af9634c9f5690aca9cac601fb

- https://zenodo.org/records/24374276/files/CA_31249_3_651_25.zip::CA_31249_3_651_25.txt — Christopher Smolen. SHA-256 of canonical text: af86f602bbe0889188c15413385b8cff2d4631cd5b5d1b95d78154327b1b9623
