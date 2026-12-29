Construction: Deterministic algebraic covering-array products from Colbourn and Torres-Jimenez (2013) across eight alphabet sizes (`v = 4, 5, 7, 8, 12, 14, 16, 17`), producing 50 Pareto-optimal strength-2 world records (improving live bounds by up to -14 rows):
1. **Generalized direct product with disjoint constant rows (Colbourn and Torres-Jimenez 2013, Corollary 4.3):** For verified table arrays `A = CA(N1; 2, k1, v)` and `B = CA(N2; 2, k2, v)`, we identify subsets of `c1` and `c2` pairwise-disjoint rows (`c1 + c2 <= v`) on kept column sets of sizes `ks1 <= k1` and `ks2 <= k2`, permute symbols independently in each column so the `c1` rows of `A` become constant `0..c1-1` and the `c2` rows of `B` become constant `c1..c1+c2-1`, delete those disjoint constant rows, and form the direct product `CA(N1 + N2 - c1 - c2; 2, ks1 * ks2, v)`.
2. **Partitioned covering-array product with Bose orthogonal arrays (Colbourn and Torres-Jimenez 2013; Bose 1938):** For prime powers `q in {4, 5, 7, 8, 16, 17}` and a verified table array `A = CA(N1; 2, k1, q)` having `q` pairwise-disjoint rows on `kc` columns, combining `A` with `OA(q^2; 2, q+1, q)` yields `CA(N1 + q^2 - q; 2, q * k1 + kc, q)`.

Built from (46 verified ingredient arrays in `table/arrays/`):
- `table/arrays/CA_104_2_34_8.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_106_2_35_8.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_120_2_80_8.txt` (listed in the Colbourn tables as PCAx2PCA)
- `table/arrays/CA_121_2_81_8.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_125_2_82_8.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_135_2_100_8.txt` (made by Oleksii Kukuiev (the starting array CA(137; 2, 102, 8)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_144_2_160_8.txt` (made by Jacob Earl)
- `table/arrays/CA_144_2_7_12.txt` (listed in the Colbourn tables as orthogonal array)
- `table/arrays/CA_146_2_159_8.txt` (made by Jacob Budnitz)
- `table/arrays/CA_196_2_6_14.txt` (listed in the Colbourn tables as orthogonal array)
- `table/arrays/CA_216_2_10_14.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_24_2_17_4.txt` (made by Jacob Earl)
- `table/arrays/CA_256_2_17_16.txt` (listed in the Colbourn tables as Derive from strength 3)
- `table/arrays/CA_285_2_18_16.txt` (made by Bai XunDi)
- `table/arrays/CA_292_2_105_12.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_293_2_106_12.txt` (made by Oleksii Kukuiev (the starting array CA(297; 2, 109, 12)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_295_2_107_12.txt` (made by Jacob Earl)
- `table/arrays/CA_29_2_29_4.txt` (made by Oleksii Kukuiev (the starting array CA(30; 2, 30, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_30_2_31_4.txt` (made by Oleksii Kukuiev (the starting array CA(30; 2, 30, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_31_2_36_4.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_34_2_9_5.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_352_2_21_17.txt` (made by Jack Yuan)
- `table/arrays/CA_36_2_89_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_37_2_12_5.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_37_2_95_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_400_2_34_16.txt` (made by David Christie & Kristina Stefanitsis)
- `table/arrays/CA_40_2_171_4.txt` (made by Josh Means)
- `table/arrays/CA_49_2_8_7.txt` (listed in the Colbourn tables as orthogonal array)
- `table/arrays/CA_52_2_826_4.txt` (made by Ulrike Grömping)
- `table/arrays/CA_55_2_9_7.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_58_2_84_5.txt` (made by Christopher Smolen (the starting array CA(58; 2, 77, 5)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_59_2_88_5.txt` (made by Christopher Smolen (the starting array CA(58; 2, 77, 5)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_64_2_9_8.txt` (listed in the Colbourn tables as Derive from strength 3)
- `table/arrays/CA_65_2_221_5.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_66_2_224_5.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_70_2_14_7.txt` (made by Jacob Earl)
- `table/arrays/CA_76_2_15_7.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_77_2_17_7.txt` (made by Jacob Earl)
- `table/arrays/CA_78_2_11_8.txt` (listed in the Colbourn tables as Fix 1 symbols (Meagher-Stevens))
- `table/arrays/CA_81_2_20_7.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_84_2_21_7.txt` (made by Jacob Earl)
- `table/arrays/CA_91_2_63_7.txt` (listed in the Colbourn tables as PCAx2PCA)
- `table/arrays/CA_92_2_18_8.txt` (made by David Christie & Kristina Stefanitsis)
- `table/arrays/CA_94_2_65_7.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_95_2_66_7.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_97_2_67_7.txt` (made by Oleksii Kukuiev)

Program: `programs/reproduce_wave11.py` (standalone Python 3 standard-library script that reproduces all 50 arrays byte-for-byte directly from `table/arrays/` and checks every SHA-256), `programs/wave11_products.py` (disjoint-row clique discovery and product generator), and `programs/IndependentCAVerify.cs` (standalone exact C# verifier over all `C(k,2)*v^2` tuples — 2,862,397,408 tuples checked across all 50 arrays with 0 missing).

AI tools used: yes

## Reproduction commands

From the `ca-tools` repository root:

```bash
python3 submissions/mohamed-wave11-2026-12/programs/reproduce_wave11.py --table-dir table/arrays --out-dir /tmp/wave11_repro
```

To independently verify every tuple of all 50 arrays with `IndependentCAVerify.cs` (Windows .NET `csc` or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and product recipes

| Array | t | v | k | N | Improvement | Construction Recipe | Canonical SHA-256 |
|---|---:|---:|---:|---:|---|---|---|
| `CA_45_2_238_4.txt` | 2 | 4 | 238 | 45 | -1 (vs 46) | Cor 4.3: `CA_24_2_17_4.txt` (c=1, k=17) x `CA_24_2_17_4.txt` (c=2, k=14) | `da0a292ddebff9daa99613928787b63224c964d7727771a15d54b9b5fcdf2c84` |
| `CA_56_2_1309_4.txt` | 2 | 4 | 1309 | 56 | -2 (vs 58) | Cor 4.3: `CA_24_2_17_4.txt` (c=0, k=17) x `CA_36_2_89_4.txt` (c=4, k=77) | `c60011dc829e67749846976b2d4bd841fde95e18d4046476e0ab7a075695f4e3` |
| `CA_57_2_1360_4.txt` | 2 | 4 | 1360 | 57 | -1 (vs 58) | Cor 4.3: `CA_24_2_17_4.txt` (c=1, k=17) x `CA_37_2_95_4.txt` (c=3, k=80) | `9405608c53debf4e043706cdb2e59b916b9e173865809cc0d6fc0414e7b8c2b5` |
| `CA_58_2_1513_4.txt` | 2 | 4 | 1513 | 58 | -1 (vs 59) | Cor 4.3: `CA_24_2_17_4.txt` (c=1, k=17) x `CA_36_2_89_4.txt` (c=1, k=89) | `41973ee9392d0601e503050535cfb0f84596ec57f0271eb017b9ac122a861db7` |
| `CA_60_2_2567_4.txt` | 2 | 4 | 2567 | 60 | -2 (vs 62) | Cor 4.3: `CA_24_2_17_4.txt` (c=1, k=17) x `CA_40_2_171_4.txt` (c=3, k=151) | `ca1db500d256a52860ed76045b24a98340a6979f1eec6ae6f1700ab049f765f7` |
| `CA_61_2_2686_4.txt` | 2 | 4 | 2686 | 61 | -1 (vs 62) | Cor 4.3: `CA_24_2_17_4.txt` (c=1, k=17) x `CA_40_2_171_4.txt` (c=2, k=158) | `9b11baeccef846aef1b80192706738d68bfad19fa2f5b0d1f9cf15b599253cc6` |
| `CA_64_2_4007_4.txt` | 2 | 4 | 4007 | 64 | -2 (vs 66) | PCA x Bose: `CA_52_2_826_4.txt` (k=826, kc=703) x `OA(16; 2, 5, 4)` | `fe007497ba08b306334c03463a538837d8f29a4fe9e12603601e36555235c425` |
| `CA_65_2_4379_4.txt` | 2 | 4 | 4379 | 65 | -2 (vs 67) | Cor 4.3: `CA_29_2_29_4.txt` (c=1, k=29) x `CA_40_2_171_4.txt` (c=3, k=151) | `56d28d7f9a8433fe8f6e615b4d9f3e3ba435decbbe1ce7af571c79dae95d91c3` |
| `CA_66_2_4681_4.txt` | 2 | 4 | 4681 | 66 | -1 (vs 67) | Cor 4.3: `CA_30_2_31_4.txt` (c=1, k=31) x `CA_40_2_171_4.txt` (c=3, k=151) | `ce1a69041b9426a5e37526908f33d325b2dc6970cacc1d7123145e352be8de78` |
| `CA_67_2_5436_4.txt` | 2 | 4 | 5436 | 67 | -1 (vs 68) | Cor 4.3: `CA_31_2_36_4.txt` (c=1, k=36) x `CA_40_2_171_4.txt` (c=3, k=151) | `2e7e1926fd2019fc12df1d79ead209cf61c1651f66225572c7997aeb2c5e0db6` |
| `CA_68_2_6853_4.txt` | 2 | 4 | 6853 | 68 | -2 (vs 70) | Cor 4.3: `CA_36_2_89_4.txt` (c=0, k=89) x `CA_36_2_89_4.txt` (c=4, k=77) | `8add920ce18d40e4305f068022770e4b55c46f211a4703b7c73917e1eda5a81a` |
| `CA_69_2_7315_4.txt` | 2 | 4 | 7315 | 69 | -1 (vs 70) | Cor 4.3: `CA_36_2_89_4.txt` (c=3, k=77) x `CA_37_2_95_4.txt` (c=1, k=95) | `02f6e1afd52eab56d9c7df58aca94347301c591dcefc647b1b0a8f8af191892f` |
| `CA_57_2_71_5.txt` | 2 | 5 | 71 | 57 | -1 (vs 58) | PCA x Bose: `CA_37_2_12_5.txt` (k=12, kc=11) x `OA(25; 2, 6, 5)` | `7d8536070ccc7896351f2f4a967e3324b264adabfd144e2363ade77634867986` |
| `CA_78_2_486_5.txt` | 2 | 5 | 486 | 78 | -2 (vs 80) | PCA x Bose: `CA_58_2_84_5.txt` (k=84, kc=66) x `OA(25; 2, 6, 5)` | `a20a2e718c4c1c1b24a44cc330a6ebbf47fa69656e929d964edf00273c3cd94d` |
| `CA_79_2_507_5.txt` | 2 | 5 | 507 | 79 | -1 (vs 80) | PCA x Bose: `CA_59_2_88_5.txt` (k=88, kc=67) x `OA(25; 2, 6, 5)` | `abba156e47e9c0b22da05d8449e9bda95a77a11b5fefb7587680ce764c7a845c` |
| `CA_86_2_1302_5.txt` | 2 | 5 | 1302 | 86 | -1 (vs 87) | PCA x Bose: `CA_66_2_224_5.txt` (k=224, kc=182) x `OA(25; 2, 6, 5)` | `d42dfb83b97000888d01ad1e60d0482bf4b422c8d4a14874d1835ca6e70ac2e6` |
| `CA_94_2_1989_5.txt` | 2 | 5 | 1989 | 94 | -1 (vs 95) | Cor 4.3: `CA_34_2_9_5.txt` (c=4, k=9) x `CA_65_2_221_5.txt` (c=1, k=221) | `f29ecf711ad462e06d90882aa1838aa943d1653d203f58d65351988c9ac3d7d0` |
| `CA_97_2_71_7.txt` | 2 | 7 | 71 | 97 | -3 (vs 100) | PCA x Bose: `CA_55_2_9_7.txt` (k=9, kc=8) x `OA(49; 2, 8, 7)` | `bf73a221af36ce249c42e5252668e26fab57ff75a669c34aa16a05a4ba3dc912` |
| `CA_112_2_111_7.txt` | 2 | 7 | 111 | 112 | -5 (vs 117) | PCA x Bose: `CA_70_2_14_7.txt` (k=14, kc=13) x `OA(49; 2, 8, 7)` | `035817130c9301739542439ba260e3eb8c3bf27bf433118f2c5d3867267faf04` |
| `CA_115_2_112_7.txt` | 2 | 7 | 112 | 115 | -2 (vs 117) | Cor 4.3: `CA_49_2_8_7.txt` (c=1, k=8) x `CA_70_2_14_7.txt` (c=3, k=14) | `ecb450c53f40ac0d674c3e8b7f625feb785f10e1dd412a5329474739ad279f01` |
| `CA_118_2_119_7.txt` | 2 | 7 | 119 | 118 | -3 (vs 121) | PCA x Bose: `CA_76_2_15_7.txt` (k=15, kc=14) x `OA(49; 2, 8, 7)` | `0f177a5f7ab04c8063fa660885055a94fabb50f178d4d73c7fd4ff8653981185` |
| `CA_120_2_136_7.txt` | 2 | 7 | 136 | 120 | -3 (vs 123) | Cor 4.3: `CA_49_2_8_7.txt` (c=1, k=8) x `CA_77_2_17_7.txt` (c=5, k=17) | `c9c1b91d47d917f48f637fb1d0bd5e9bb6f6ed38b93efdbcebef03ed4d5f39c5` |
| `CA_123_2_140_7.txt` | 2 | 7 | 140 | 123 | -1 (vs 124) | Cor 4.3: `CA_49_2_8_7.txt` (c=6, k=7) x `CA_81_2_20_7.txt` (c=1, k=20) | `61221645d2a45d74733ef2c2e18a74fbb8569001ba023189a10dea23bd9eb75e` |
| `CA_155_2_819_7.txt` | 2 | 7 | 819 | 155 | -2 (vs 157) | Cor 4.3: `CA_70_2_14_7.txt` (c=5, k=13) x `CA_91_2_63_7.txt` (c=1, k=63) | `900c8c06a3fe064d59ba38292587eead403e8e79f424dc01fc02176ace2d0f0e` |
| `CA_159_2_910_7.txt` | 2 | 7 | 910 | 159 | -3 (vs 162) | Cor 4.3: `CA_70_2_14_7.txt` (c=3, k=14) x `CA_94_2_65_7.txt` (c=2, k=65) | `e8964d1f191012c7a88ab93bd05c03525bade7f94ee9f0315fcd45e3d3ea6282` |
| `CA_160_2_924_7.txt` | 2 | 7 | 924 | 160 | -3 (vs 163) | Cor 4.3: `CA_70_2_14_7.txt` (c=3, k=14) x `CA_95_2_66_7.txt` (c=2, k=66) | `62a483ab7971968e36580d118cb5e1f8a204a62a2a84cfdcd18e49d3fcb137d5` |
| `CA_162_2_1008_7.txt` | 2 | 7 | 1008 | 162 | -4 (vs 166) | Cor 4.3: `CA_77_2_17_7.txt` (c=6, k=16) x `CA_91_2_63_7.txt` (c=0, k=63) | `0248b7aa11db10061d7e9bdca7b12a3df6e79b0d1f4b9dbd0d96e1a71260c230` |
| `CA_166_2_1122_7.txt` | 2 | 7 | 1122 | 166 | -4 (vs 170) | Cor 4.3: `CA_77_2_17_7.txt` (c=4, k=17) x `CA_95_2_66_7.txt` (c=2, k=66) | `9f69cd91b33149bb404abd7cb68ae8a0561af50675e7b0631886d56be1b9d732` |
| `CA_167_2_1139_7.txt` | 2 | 7 | 1139 | 167 | -3 (vs 170) | Cor 4.3: `CA_77_2_17_7.txt` (c=5, k=17) x `CA_97_2_67_7.txt` (c=2, k=67) | `6d2a09d77f13da38c8ea4c8fefac9e0057fda097b57edddf652b9876ffd5be7d` |
| `CA_168_2_1176_7.txt` | 2 | 7 | 1176 | 168 | -2 (vs 170) | Cor 4.3: `CA_84_2_21_7.txt` (c=0, k=21) x `CA_91_2_63_7.txt` (c=7, k=56) | `51ca70e8aa7973f126558146e511c73a139e5ad82c54cff489829b7a1fe60746` |
| `CA_169_2_1197_7.txt` | 2 | 7 | 1197 | 169 | -1 (vs 170) | Cor 4.3: `CA_81_2_20_7.txt` (c=2, k=19) x `CA_91_2_63_7.txt` (c=1, k=63) | `03a535545db1bbbcd370554bbc5c05bb0b679fff091ac2674e8621f8d9e9d079` |
| `CA_167_2_315_8.txt` | 2 | 8 | 315 | 167 | -1 (vs 168) | Cor 4.3: `CA_106_2_35_8.txt` (c=2, k=35) x `CA_64_2_9_8.txt` (c=1, k=9) | `e76a4fffee496f49312462a69a365964e98b9b1d8a25d7ba67a22e808b03c8a4` |
| `CA_174_2_352_8.txt` | 2 | 8 | 352 | 174 | -2 (vs 176) | Cor 4.3: `CA_104_2_34_8.txt` (c=7, k=32) x `CA_78_2_11_8.txt` (c=1, k=11) | `574e0ddee60f744b3a1420d1639e85f90bdb077f7686db6728fc5569558a86a5` |
| `CA_175_2_363_8.txt` | 2 | 8 | 363 | 175 | -1 (vs 176) | Cor 4.3: `CA_104_2_34_8.txt` (c=6, k=33) x `CA_78_2_11_8.txt` (c=1, k=11) | `5bed90f88243a289889655b7a6b223a5e89893d6225064d640a164756f89693c` |
| `CA_191_2_889_8.txt` | 2 | 8 | 889 | 191 | -1 (vs 192) | PCA x Bose: `CA_135_2_100_8.txt` (k=100, kc=89) x `OA(64; 2, 9, 8)` | `0b0a77ded22347825e9a7fc24c96e87740e1e8970dddccf89deee216a68b430f` |
| `CA_202_2_1416_8.txt` | 2 | 8 | 1416 | 202 | -4 (vs 206) | PCA x Bose: `CA_146_2_159_8.txt` (k=159, kc=144) x `OA(64; 2, 9, 8)` | `6087b70d7217680779cc16eba6c73c895ef95c1138d6e997b5ab67161dce981d` |
| `CA_210_2_1458_8.txt` | 2 | 8 | 1458 | 210 | -1 (vs 211) | Cor 4.3: `CA_121_2_81_8.txt` (c=1, k=81) x `CA_92_2_18_8.txt` (c=2, k=18) | `674e670c941a69eb1a73de61a50b43250d9fb9426e12f7f8100f215e485632ea` |
| `CA_213_2_1476_8.txt` | 2 | 8 | 1476 | 213 | -3 (vs 216) | Cor 4.3: `CA_125_2_82_8.txt` (c=2, k=82) x `CA_92_2_18_8.txt` (c=2, k=18) | `b74ba89fb12b308be3441e88adc2483cf98f77802d01a0c72beec48646067305` |
| `CA_214_2_1672_8.txt` | 2 | 8 | 1672 | 214 | -2 (vs 216) | Cor 4.3: `CA_144_2_160_8.txt` (c=7, k=152) x `CA_78_2_11_8.txt` (c=1, k=11) | `601affd7bf77c32da6146909af563fcb78dd1cfa605d01f2e1f4b214ddf62693` |
| `CA_215_2_1683_8.txt` | 2 | 8 | 1683 | 215 | -1 (vs 216) | Cor 4.3: `CA_144_2_160_8.txt` (c=6, k=153) x `CA_78_2_11_8.txt` (c=1, k=11) | `57e6f258b54e95aa569ffb6ee9583df71cfc35fb57344a4eaeae337dbda3b447` |
| `CA_216_2_2376_8.txt` | 2 | 8 | 2376 | 216 | -6 (vs 222) | Cor 4.3: `CA_104_2_34_8.txt` (c=6, k=33) x `CA_120_2_80_8.txt` (c=2, k=72) | `bd5f48087194cb977e45eaa3bbb2152e1aebee09e9519541686666d7175816b4` |
| `CA_424_2_735_12.txt` | 2 | 12 | 735 | 424 | -4 (vs 428) | Cor 4.3: `CA_144_2_7_12.txt` (c=3, k=7) x `CA_292_2_105_12.txt` (c=9, k=105) | `e8bcd03de7cfb3eba4c83c84540184aca777972f455f162233413f5f20862202` |
| `CA_425_2_742_12.txt` | 2 | 12 | 742 | 425 | -4 (vs 429) | Cor 4.3: `CA_144_2_7_12.txt` (c=5, k=7) x `CA_293_2_106_12.txt` (c=7, k=106) | `ecc73189ce6528b2704f27b4ff792d5d2d253597996837037871b0a449bbf296` |
| `CA_427_2_749_12.txt` | 2 | 12 | 749 | 427 | -2 (vs 429) | Cor 4.3: `CA_144_2_7_12.txt` (c=6, k=7) x `CA_295_2_107_12.txt` (c=6, k=107) | `2ce8961a770452e7da695bd39f78c4f4e6ef5c9132e4718d16f158cc4efa3997` |
| `CA_398_2_60_14.txt` | 2 | 14 | 60 | 398 | -1 (vs 399) | Cor 4.3: `CA_196_2_6_14.txt` (c=1, k=6) x `CA_216_2_10_14.txt` (c=13, k=10) | `5f04fd96334adfc686c565df0ca5abdfad8774a9121d59bc11d54f4af2129fa0` |
| `CA_640_2_576_16.txt` | 2 | 16 | 576 | 640 | -14 (vs 654) | PCA x Bose: `CA_400_2_34_16.txt` (k=34, kc=32) x `OA(256; 2, 17, 16)` | `bf0858b1d74797e9bc0bec670052fd595b5a026265233e8ec98e3da7fd3d709b` |
| `CA_645_2_578_16.txt` | 2 | 16 | 578 | 645 | -9 (vs 654) | Cor 4.3: `CA_256_2_17_16.txt` (c=1, k=17) x `CA_400_2_34_16.txt` (c=10, k=34) | `bdb188ce3fb04e2c5ae633310a1ee26ad19da5db3430bf6c655c42e4ae1caf60` |
| `CA_669_2_594_16.txt` | 2 | 16 | 594 | 669 | -13 (vs 682) | Cor 4.3: `CA_285_2_18_16.txt` (c=4, k=18) x `CA_400_2_34_16.txt` (c=12, k=33) | `73316de39ca36f8fcc41fd34f3b33566eaf273deeadabac5dd2a2dc571a5e1bd` |
| `CA_670_2_612_16.txt` | 2 | 16 | 612 | 670 | -13 (vs 683) | Cor 4.3: `CA_285_2_18_16.txt` (c=5, k=18) x `CA_400_2_34_16.txt` (c=10, k=34) | `66ee3997f3c7e3c116c577d473d2fab0906e2df4608b884b069e819e0484eb56` |
| `CA_624_2_362_17.txt` | 2 | 17 | 362 | 624 | -2 (vs 626) | PCA x Bose: `CA_352_2_21_17.txt` (k=21, kc=5) x `OA(289; 2, 18, 17)` | `ad3dc55803ec880d900396b8787ee5920557c7357cf4889569c6ebb3ee6d5fb3` |
