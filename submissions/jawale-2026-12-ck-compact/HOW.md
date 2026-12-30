# Strength-three partial doubling

AI tools used: yes

Construction: Chateauneuf–Kreher partial doubling as in [Dohyeon Kim's recipe](https://github.com/chrispbsmolen/ca-tools/blob/a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810/submissions/kimdohyeon-t3-partial-doubling-2026-12/HOW.md). Rushikesh Jawale used OpenAI Codex to search, construct and check these instances. No new method is claimed.

Built from: the exact pairs below in [Christopher Smolen's ca-tools](https://doi.org/10.5281/zenodo.24168008) at a69e849b189ca7b1b1d25ebf9ed9e2aa7c239810. Locations, credits and checksums follow. Extract zip members and decompress .gz files before use. All file orders are preserved.

Program: deterministic recipe. For each pair take A with h columns and B with d+1 columns, both on v symbols numbered from zero. First output every A row with its first d entries appended in order. Next, for each B row in file order and, within that row, for shifts s from 1 through v-1, write the first d entries of B, repeat its last entry h-d times, then append its first d entries with s added modulo v. Use single spaces, no headings and LF after every row.

Every triple with distinct original columns is covered by A. A also handles an original and its twin with equal values. For unequal values the difference fixes the shift. The original value and the requested third value (subtract the shift for a twin) then specify a pair of distinct B coordinates. B covers it. The result has h+d columns and rows(A) + (v-1) × rows(B) rows.

Local checks matched the verified input digests, checked all pairs of B, compared the inherited rows and checked every shift block against B. These checks rely on the table's verification of A.

| Output | A | B | d |
|---|---|---|---:|
| CA_92_3_16434_2.txt | CA_76_3_10000_2.txt.gz | CA_16_2_6435_2.txt | 6434 |
| CA_541_3_17_6.txt | CA_336_3_12_6.txt | CA_41_2_6_6.txt | 5 |
| CA_546_3_19_6.txt | CA_336_3_12_6.txt | CA_42_2_8_6.txt | 7 |
| CA_566_3_20_6.txt | CA_336_3_12_6.txt | CA_46_2_9_6.txt | 8 |
| CA_1175_3_225_6.txt | CA_725_3_122_6.txt | CA_90_2_104_6.txt | 103 |
| CA_3566_3_138_10.txt | CA_2648_3_133_10.txt | CA_102_2_6_10.txt | 5 |
| CA_6182_3_195_12.txt | CA_4378_3_183_12.txt | CA_164_2_13_12.txt | 12 |
| CA_6193_3_196_12.txt | CA_4378_3_183_12.txt | CA_165_2_14_12.txt | 13 |
| CA_6226_3_197_12.txt | CA_4378_3_183_12.txt | CA_168_2_15_12.txt | 14 |
| CA_6413_3_198_12.txt | CA_4378_3_183_12.txt | CA_185_2_16_12.txt | 15 |
| CA_15402_3_551_15.txt | CA_12252_3_546_15.txt | CA_225_2_6_15.txt | 5 |
| CA_15780_3_562_15.txt | CA_12252_3_546_15.txt | CA_252_2_17_15.txt | 16 |
| CA_15822_3_563_15.txt | CA_12252_3_546_15.txt | CA_255_2_18_15.txt | 17 |
| CA_12352_3_26_18.txt | CA_6844_3_20_18.txt | CA_324_2_7_18.txt | 6 |
| CA_19204_3_387_18.txt | CA_13696_3_381_18.txt | CA_324_2_7_18.txt | 6 |
| CA_19765_3_400_18.txt | CA_13696_3_381_18.txt | CA_357_2_20_18.txt | 19 |
| CA_19816_3_401_18.txt | CA_13696_3_381_18.txt | CA_360_2_21_18.txt | 20 |
| CA_20912_3_30_21.txt | CA_12092_3_24_21.txt | CA_441_2_7_21.txt | 6 |
| CA_28860_3_34_24.txt | CA_15612_3_26_24.txt | CA_576_2_9_24.txt | 8 |

## Ingredients

- table/arrays/CA_16_2_6435_2.txt — Kleitman-Spencer and Katona (CAs KSK). SHA-256 of canonical text: 1004934ee483406a29b3c448cab853342a3e143a8823f9e51b4a27573e309203

- table/arrays/CA_41_2_6_6.txt — Kokkala, Meagher, Naserasr, Nurmela, Ostergard and Stevens 2020. SHA-256 of canonical text: a959485833a56845ea35ef65e4deb53faf2d1e14f3790ad48f252bfc994e2808

- table/arrays/CA_42_2_8_6.txt — Oleksii Kukuiev. SHA-256 of canonical text: 67915fc87237d580cb6ed2e56245a3befb4128ab5f57ada5d9f1384608b39abf

- table/arrays/CA_46_2_9_6.txt — Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006. SHA-256 of canonical text: 8731afcec32c5efb84a20490b3501ba9aa5e1f20da6e0022618c7ddcd9f1e678

- table/arrays/CA_90_2_104_6.txt — Christopher Smolen. SHA-256 of canonical text: e4981157d2d8dffa1f701f421799b3b2854fd535fb52e69aa2a6917cf667eb44

- table/arrays/CA_102_2_6_10.txt — Christopher Smolen. SHA-256 of canonical text: 313b4e2abb5bd5420ac8e2bce6e9bb876701d03690b6c1ab3ebdff8c5f2efcf0

- table/arrays/CA_164_2_13_12.txt — Oleksii Kukuiev. SHA-256 of canonical text: c51d7ea3532fb510412a350d9c0624f4d1f413284a97c025c3b25aff1d319e3a

- table/arrays/CA_165_2_14_12.txt — Christopher Smolen. SHA-256 of canonical text: 71fcb7e848046cfc46e368ac7bc5eda970f9465a622a7481a2c1b57ff271ed7b

- table/arrays/CA_168_2_15_12.txt — Christopher Smolen. SHA-256 of canonical text: fc269c0f10f7f1bb97092f1ff7bf45634cb4ef33457b0c6814805f4a45acac19

- table/arrays/CA_185_2_16_12.txt — Li Haoqian. SHA-256 of canonical text: 8b6fe70c48d09c054bd4384562369afdd74ac86f9422e308376a5d0f13692222

- table/arrays/CA_225_2_6_15.txt — Ian M. Wanless (the squares, as stored in SageMath). SHA-256 of canonical text: 4a4d930750643cffbdca922a849646c03938b38121b75b7852749569162f1827

- table/arrays/CA_252_2_17_15.txt — Oleksii Kukuiev. SHA-256 of canonical text: f0a77dfcac13d6678e8520c27404980421417987e632676852c01617b2454f68

- table/arrays/CA_255_2_18_15.txt — Christopher Smolen. SHA-256 of canonical text: 11524551315387018b908cb970251372ba33fbaafb635414493df8b60d10a933

- table/arrays/CA_324_2_7_18.txt — R. Julian R. Abel 2015. SHA-256 of canonical text: f629c7c7a58237d2fd6d1acafa1a2f1a93d92d1a47b144ef45efaddadf511fe9

- table/arrays/CA_357_2_20_18.txt — Oleksii Kukuiev. SHA-256 of canonical text: 1555deffc0122c9a63fab21d217957af3ecc122edfda06e69972fd303645659f

- table/arrays/CA_360_2_21_18.txt — Christopher Smolen. SHA-256 of canonical text: 82d7c7b1136b82aba4eb12a21c9527adb1f4c70a0cca17961dee86ed331a603c

- table/arrays/CA_441_2_7_21.txt — Abel, Colbourn and Dinitz 2007 (Handbook of Combinatorial Designs, III.3.50). SHA-256 of canonical text: f8fd7427df679ab05dc2c2177aa2828db5a4879785cb0e176654dd34d5197a4b

- table/arrays/CA_576_2_9_24.txt — Abel, Colbourn and Dinitz 2007 (Handbook of Combinatorial Designs, III.3.52). SHA-256 of canonical text: 51b16d1d6f44503916732e22b9ce1f4f1b2ef1efb8154b67c0ecd7ea7c228fe6

- table/arrays/CA_76_3_10000_2.txt.gz — Christopher Smolen (built the array). SHA-256 of canonical text: 564436d8a496fdeb7b2e0afea8dc07efff139affd9f22cd97f2eb3b3340a82d2

- table/arrays/CA_336_3_12_6.txt — Jayden Ling. SHA-256 of canonical text: b39b2203251c8095d1f7e960854aaf0b04886844f57b289995ad6b77de33080b

- table/arrays/CA_725_3_122_6.txt — Christopher Smolen (the starting array CA(726. SHA-256 of canonical text: aed0c950415e3fed9a7a5fd36d4e8a3a61b6a7ded7b61b6b9e83d61e9d3effef

- https://zenodo.org/records/25620745/files/shared-3way.zip::CA_2648_3_133_10.txt — Ashish Bharti. SHA-256 of canonical text: a4df5a44150f7cd2f49f02319e6dc1686993a84f6c1babd3384173c4090f4034

- https://zenodo.org/records/25620745/files/shared-3way.zip::CA_4378_3_183_12.txt — Ashish Bharti. SHA-256 of canonical text: 875c29937876890809158ebb918bd15648d341851c160ad1d9230b11d418e4dd

- https://zenodo.org/records/25620745/files/shared-3way.zip::CA_12252_3_546_15.txt — Ashish Bharti. SHA-256 of canonical text: 28cd9d80296b97b4133c14b3536c905d22b1ed0467f448d3a517616ae8cdf315

- table/arrays/CA_6844_3_20_18.txt — Arihant Bansal. SHA-256 of canonical text: 9fa45895d6cb79f95f0768cd1b4678bfd2fbc7e0a13defd2fa753e87f7ff294d

- https://zenodo.org/records/25620745/files/shared-3way.zip::CA_13696_3_381_18.txt — Ashish Bharti. SHA-256 of canonical text: 4203aa4c0f5b418b3b37afde3ff730910bbb206fd60294025aaa63eaf8690786

- table/arrays/CA_12092_3_24_21.txt — Craig Vander Galien (the starting array CA(12124. SHA-256 of canonical text: b9775f04ff1ccf3a0168b58152138b370723c98fc8a7f7d5ca3db56689a1475c

- table/arrays/CA_15612_3_26_24.txt — Arihant Bansal. SHA-256 of canonical text: fca821ccde954931c1b4aa59939d902643b06180deef012b0587023c5c2fae88
