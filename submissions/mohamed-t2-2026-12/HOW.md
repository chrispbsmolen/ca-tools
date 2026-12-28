Construction: Greedy column extension and minimal row addition followed by Nurmela-style focused tabu search (with exhaustive small-gap scanning when <= 6..8 uncovered pairs remain and targeted 2-cell perturbation kicks on stagnation). Each ladder starts from an existing VERIFIED table array, first attempts fixed-N column extension (+0 rows), and otherwise increments N minimally while chaining column-by-column.

Built from:
- `table/arrays/CA_70_2_14_7.txt` (Jacob Earl, PR #409, from `CA_70_2_13_7.txt` of Kim Dong-hyeon) — root for `CA_71_2_15_7.txt`, `CA_75_2_16_7.txt`.
- `table/arrays/CA_135_2_526_7.txt` (Christopher Smolen and Bai XunDi, PR #272) — root for `CA_138_2_527_7.txt`.
- `table/arrays/CA_113_2_37_8.txt` (Jacob Earl, PR #409, from `CA_110_2_36_8.txt` of David Christie and Kristina Stefanitsis) — root for `CA_118_2_38_8.txt`.
- `table/arrays/CA_144_2_160_8.txt` (Jacob Earl, PR #409, from `CA_146_2_159_8.txt` of Jacob Budnitz) — root for `CA_147_2_161_8.txt` through `CA_159_2_169_8.txt`.
- `table/arrays/CA_160_2_303_8.txt` (Jacob Budnitz, PR #400, from `CA_160_2_297_8.txt` of Matt Van Horn) — root for `CA_160_2_308_8.txt` through `CA_171_2_318_8.txt`.
- `table/arrays/CA_176_2_734_8.txt` (Oleksii Kukuiev and Bai XunDi, PR #272) — root for `CA_180_2_735_8.txt`.
- `table/arrays/CA_200_2_1152_8.txt` (Corey Ptaszenski, PR #355, from `CA_120_2_80_8.txt` and `CA_88_2_17_8.txt`) — root for `CA_200_2_1154_8.txt` (+2 cols at N=200) and `CA_201_2_1187_8.txt` (+35 cols at N=201).
- `table/arrays/CA_144_2_82_9.txt` (Yang Yu, PR #311, extending `CA_144_2_81_9.txt` of Giovanni Arangio) — root for `CA_144_2_84_9.txt`.
- `table/arrays/CA_171_2_110_9.txt` (Jacob Earl, PR #409, from `CA_170_2_109_9.txt` of Jack Yuan) — root for `CA_172_2_111_9.txt` through `CA_176_2_113_9.txt`.
- `table/arrays/CA_180_2_245_9.txt` (Jacob Earl, PR #409, from `CA_180_2_244_9.txt` of Yang Yu / Giovanni Arangio) — root for `CA_180_2_256_9.txt` (+11 cols at N=180) through `CA_188_2_260_9.txt`.
- `table/arrays/CA_191_2_286_9.txt` (Jacob Budnitz, PR #400, from `CA_189_2_280_9.txt` of Matt Van Horn) — root for `CA_191_2_288_9.txt` through `CA_204_2_294_9.txt`.
- `table/arrays/CA_207_2_730_9.txt` (Josh Means, PR #420) — root for `CA_207_2_756_9.txt` (+26 cols at N=207) through `CA_215_2_763_9.txt`.
- `table/arrays/CA_216_2_820_9.txt` (Matt Van Horn, PR #318, from `CA_144_2_81_9.txt` and `CA_81_2_10_9.txt`) — root for `CA_216_2_836_9.txt` (+16 cols at N=216) through `CA_222_2_840_9.txt`.
- `table/arrays/CA_400_2_34_16.txt` (David Christie and Kristina Stefanitsis, PR #352, from `CA_400_2_32_16.txt` of Giovanni Arangio) — root for `CA_423_2_35_16.txt` and `CA_436_2_36_16.txt`.
- `table/arrays/CA_881_2_127_21.txt` (Josh Means, PR #420) — root for `CA_886_2_128_21.txt`.
- `table/arrays/CA_905_2_127_22.txt` (Josh Means, PR #420) — root for `CA_959_2_128_22.txt`.

Program: `programs/Dec27LaserT2.cs`, `programs/PushN180.cs`, `programs/FinishTwoStairs.cs`, `programs/BottomUpLaser.cs`, `programs/Dec28MonsterT2.cs`, `programs/Dec28HighV.cs`, `programs/Wave4WideT2.cs` (C# / .NET x64, 2-8 threads with deterministic per-thread seeds), and standalone exact verifier `programs/IndependentCAVerify.cs`, all included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the sixteen table seed arrays in the working directory and compile/run with .NET `csc` (or Mono `mcs`):

``powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\IndependentCAVerify.exe .
``

Each solver program compiles identically with `csc /optimize+ /platform:x64` and logs the exact winning per-thread deterministic seed recorded in `claims.csv`.

## Canonical SHA-256 checksums (all 54 Pareto-optimal arrays)

| Array | v | k | N | Bytes | Canonical SHA-256 |
|---|---:|---:|---:|---:|---|
| `CA_71_2_15_7.txt` | 7 | 15 | 71 | 2130 | `a076cc234622b73f59e0d20a94e60737d7dd740e8930ec4a34c556cf2927fed2` |
| `CA_75_2_16_7.txt` | 7 | 16 | 75 | 2400 | `fcb2ea87a8501149ef76e3770a9c611215f17c37905d880af8a43a049a4feb9b` |
| `CA_118_2_38_8.txt` | 8 | 38 | 118 | 8968 | `b13a35e153705b73eabdb6fbb2b5bf4ce832a8f6cb9865a2c16e6146abf32942` |
| `CA_147_2_161_8.txt` | 8 | 161 | 147 | 47334 | `35075a93da137de5f7674796667fc2e9fb030492f15d3e1489b12a24b4435d5f` |
| `CA_149_2_162_8.txt` | 8 | 162 | 149 | 48276 | `334a1ffadd3af746476b155b280f27c260e8f42cad23ad0a0bf03940b8022c14` |
| `CA_151_2_163_8.txt` | 8 | 163 | 151 | 49226 | `9d03ae64bddb11be7fa4b1f649164bb5c75eb9cc5e548182c592fbef5d3f9e1e` |
| `CA_153_2_164_8.txt` | 8 | 164 | 153 | 50184 | `48feef7bafb2e73e2307e3cb4351cd7425c612bd9367c41576a842af459f4208` |
| `CA_155_2_165_8.txt` | 8 | 165 | 155 | 51150 | `a7fdb56a140485c3be11fc283d612e2ad3f037c7aa51e27ce3214427c41321bd` |
| `CA_156_2_166_8.txt` | 8 | 166 | 156 | 51792 | `6e2486b8c3bcfe747ef5157025357682f3113e0eb8eadd30050bdb891887e351` |
| `CA_158_2_168_8.txt` | 8 | 168 | 158 | 53088 | `0f101500a9f48a6ea2b9e3f5f55ab177aec40c6e6ecf3ba82724a62b84ddd6cb` |
| `CA_159_2_169_8.txt` | 8 | 169 | 159 | 53742 | `6d134c4c00d793d15dc2852d0a3000e2684112cb1656129f0c32c6fa3a83f6d1` |
| `CA_144_2_84_9.txt` | 9 | 84 | 144 | 24192 | `d36331196a96795cbf263145394d893624551d6644321a7e55af8139df7a607f` |
| `CA_172_2_111_9.txt` | 9 | 111 | 172 | 38184 | `7234bb3fbd87490a97d3c993a482a00932cb2298e47be406a7407c520a812aa4` |
| `CA_174_2_112_9.txt` | 9 | 112 | 174 | 38976 | `3f2be813835322678a182d220642683dc82a28c63569977f29d6ca65b3b80b40` |
| `CA_176_2_113_9.txt` | 9 | 113 | 176 | 39776 | `c6d6e6bc80de8d02e845d51e62ff618af5646ac70772971f186d5372aa0515f8` |
| `CA_180_2_256_9.txt` | 9 | 256 | 180 | 92160 | `99ac6337e9c8d4fa8fbe7eb0cfcb7e0d907f3a07ee70307781d9c65668ddb027` |
| `CA_182_2_257_9.txt` | 9 | 257 | 182 | 93548 | `39913d86ad0791a2bf1e209c650c847ece7da9926e1f69af05f2be1957ddac73` |
| `CA_184_2_258_9.txt` | 9 | 258 | 184 | 94944 | `456ea707aa23eb568eb4ebbe1be5e01db4f1803872ed20c1dd9f648a28fbb1f6` |
| `CA_186_2_259_9.txt` | 9 | 259 | 186 | 96348 | `b8cdd127c8edf363b5ed9db54ae302cecdf0f8c6a35fa9e49dfa5a299e2798da` |
| `CA_188_2_260_9.txt` | 9 | 260 | 188 | 97760 | `bbd31508edf30fc5d1bf4e246f68892c9f76aa2f6f6447772d491598ca351110` |
| `CA_191_2_288_9.txt` | 9 | 288 | 191 | 110016 | `f8f6f075d41e5da0667855fe1a16527b475d07690c2424363b3915ba73022c39` |
| `CA_194_2_289_9.txt` | 9 | 289 | 194 | 112132 | `387ce60ec3f77b63c30bffa96523f92978a92066c339ec197f3f2e5bcd71f114` |
| `CA_195_2_290_9.txt` | 9 | 290 | 195 | 113100 | `276a6200317fc907e6216fe57b0a378338d140f8c31a0a312ab3a1942e6c9c22` |
| `CA_197_2_291_9.txt` | 9 | 291 | 197 | 114654 | `a4724bbb533f61aa83818846b05541995673da7705ef88be49e2db7d9ac960cb` |
| `CA_198_2_292_9.txt` | 9 | 292 | 198 | 115632 | `72c2b34ade0d0cd4d9590ed6784a65d6606acb72985458f6fc1c576b4a40de67` |
| `CA_201_2_293_9.txt` | 9 | 293 | 201 | 117786 | `826f15332709bee5bc18b590bc287242c7d9b289bfd211c606b4996dc4757d2d` |
| `CA_204_2_294_9.txt` | 9 | 294 | 204 | 119952 | `2533fbc6c75a5df9a002a233a2dc3448931ca9d1fd300c21949daa813702c8a0` |
| `CA_160_2_308_8.txt` | 8 | 308 | 160 | 98560 | `5ba54e23c3e4eaee23dd890df4dcc6cda92098328cd70931c794483c091fd209` |
| `CA_162_2_309_8.txt` | 8 | 309 | 162 | 100116 | `503b65f8f4b7ebc42321b3e354e6e2da756844e89f66d4c0e7c282ae6f27bd2e` |
| `CA_163_2_310_8.txt` | 8 | 310 | 163 | 101060 | `08af3111fa9f8077f85d36047596c522ad19f2e99ac23940bab31eb8a09f4811` |
| `CA_207_2_756_9.txt` | 9 | 756 | 207 | 312984 | `94547a4cb6d74c7c0d66ded3924d8313b46816120f9f715026a75e3341009a4b` |
| `CA_208_2_757_9.txt` | 9 | 757 | 208 | 314912 | `a7db3d71eb000255c2a9d49a420346c53bf50a9c089ac3a4473e83275d1f2127` |
| `CA_209_2_758_9.txt` | 9 | 758 | 209 | 316844 | `3437cfe6384e1270868be35dea477abc193e8676c9d1166e6b26b04e15fc92de` |
| `CA_210_2_759_9.txt` | 9 | 759 | 210 | 318780 | `3309010ebd3415cf218a4a034bba718d9d561313fab62ab91d79e432b94d5242` |
| `CA_212_2_761_9.txt` | 9 | 761 | 212 | 322664 | `092fd402bb845763991e7e64fd5536ef1fb11b9cfe5aeb2b5825a0efbe0485b1` |
| `CA_213_2_762_9.txt` | 9 | 762 | 213 | 324612 | `8e46a4831632214c92fe5d63bf38d75b6ac58e80e74046a0796678c901362131` |
| `CA_215_2_763_9.txt` | 9 | 763 | 215 | 328090 | `21a74f11575ec09ad03c74298021f8cc549729196cd04fcb04664e95670f7677` |
| `CA_886_2_128_21.txt` | 21 | 128 | 886 | 286645 | `ec0423878bbfd5a4f2a5bf52b988ba5bbfa7e9293943031808b3032f2ae3e73b` |
| `CA_138_2_527_7.txt` | 7 | 527 | 138 | 145452 | `16d0a6d4f79b4b87563e3c0aa7eb3a4828173137582d85525535728ddce16aef` |
| `CA_164_2_312_8.txt` | 8 | 312 | 164 | 102336 | `2aa58609c8b756c971c2705fb2f388ebbe05c913a3a6f29bf2d3bb16253714fd` |
| `CA_166_2_314_8.txt` | 8 | 314 | 166 | 104248 | `c6c8a5713a6c5a3bd680f93ae7b4d302e866dbbd9c8934fb88012a265ee42004` |
| `CA_169_2_316_8.txt` | 8 | 316 | 169 | 106808 | `4f246e83925c79ad36c8e77bde5b11862f99e9c8580af9a95d248eea102955b7` |
| `CA_170_2_317_8.txt` | 8 | 317 | 170 | 107780 | `5d9c660adea02637e88b04834c86744436f9e7b18b6c343a5916684c1adaf391` |
| `CA_171_2_318_8.txt` | 8 | 318 | 171 | 108756 | `109a3848fc37214c447793398e93bc0d04973c68c60ef77f8e63f7981376ff16` |
| `CA_180_2_735_8.txt` | 8 | 735 | 180 | 264600 | `f77591f6edaf37faf2c0b6a27117746d3bf0fd9c24b6993f13ad672a9ab36896` |
| `CA_200_2_1154_8.txt` | 8 | 1154 | 200 | 461600 | `b508d9808e6e708278cc1a45649f021da87cd95cb3a5e11556d00431bc2695dd` |
| `CA_201_2_1187_8.txt` | 8 | 1187 | 201 | 477174 | `915701f41ff979ca05e774c8f57e789e6e493fd7d79850804bc156e4a08900ec` |
| `CA_216_2_836_9.txt` | 9 | 836 | 216 | 361152 | `10cae42e4311472adb7b48b619278bb9fc69c4fab80aa10f5db8f674e63e6c9f` |
| `CA_218_2_838_9.txt` | 9 | 838 | 218 | 365368 | `ebb7380546f3656c2ffda26762298924ed55a7d69257c62e95b101df8dc7fb08` |
| `CA_220_2_839_9.txt` | 9 | 839 | 220 | 369160 | `9bfae0c987478b05a336bf0d70d2e7fafbdafc4f4015b71d16e3541a4b86606c` |
| `CA_222_2_840_9.txt` | 9 | 840 | 222 | 372960 | `31569bfbc9a966d58fee2351eee506f4626ad2ae5f5f2b84c52b4778df3979e2` |
| `CA_423_2_35_16.txt` | 16 | 35 | 423 | 35196 | `fcf2947cc14b7500746cd60c0da01d271cbef494b4822a56df291d269d4bff7e` |
| `CA_436_2_36_16.txt` | 16 | 36 | 436 | 37300 | `37ef0cd422dc4dfb1228a21801289c75f5115c02fd5d133f9fa747b208690762` |
| `CA_959_2_128_22.txt` | 22 | 128 | 959 | 312171 | `75d0662e4b182063c45e765293c36375711093a205217a880b9422e0d7620b65` |
