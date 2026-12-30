Construction: Iterative greedy column extension at fixed N followed by focused Hamming-1 tabu search (with small-gap exhaustive candidate scanning, stagnation 2-cell kicks, and triangular incremental pair-coverage updates) across 23 strength-2 covering arrays (`v = 4, 5, 7, 8, 9`) rooted at stored `table/arrays/` algebraic-product arrays.

Built from:
- `table/arrays/CA_44_2_264_4.txt` -> `CA_44_2_287_4.txt` (+23 columns at +0 rows; beats live N=46 by -2 rows).
- `table/arrays/CA_57_2_1530_4.txt` -> `CA_57_2_1608_4.txt` (+78 columns at +0 rows; beats live N=59 by -2 rows).
- `table/arrays/CA_58_2_1578_4.txt` -> `CA_58_2_1662_4.txt` (+84 columns at +0 rows; beats live N=59 by -1 rows).
- `table/arrays/CA_59_2_1687_4.txt` -> `CA_59_2_1788_4.txt` (+101 columns at +0 rows; beats live N=60 by -1 rows).
- `table/arrays/CA_60_2_2762_4.txt` -> `CA_60_2_2838_4.txt` (+76 columns at +0 rows; beats live N=62 by -2 rows).
- `table/arrays/CA_63_2_3120_4.txt` -> `CA_63_2_3209_4.txt` (+89 columns at +0 rows; beats live N=64 by -1 rows).
- `table/arrays/CA_98_2_2850_5.txt` -> `CA_98_2_2934_5.txt` (+84 columns at +0 rows; beats live N=99 by -1 rows).
- `table/arrays/CA_126_2_160_7.txt` -> `CA_126_2_164_7.txt` (+4 columns at +0 rows; beats live N=129 by -3 rows).
- `table/arrays/CA_154_2_881_7.txt` -> `CA_154_2_937_7.txt` (+56 columns at +0 rows; beats live N=158 by -4 rows).
- `table/arrays/CA_157_2_901_7.txt` -> `CA_157_2_957_7.txt` (+56 columns at +0 rows; beats live N=160 by -3 rows).
- `table/arrays/CA_158_2_945_7.txt` -> `CA_158_2_990_7.txt` (+45 columns at +0 rows; beats live N=160 by -2 rows).
- `table/arrays/CA_162_2_1080_7.txt` -> `CA_162_2_1160_7.txt` (+80 columns at +0 rows; beats live N=164 by -2 rows).
- `table/arrays/CA_165_2_1204_7.txt` -> `CA_165_2_1265_7.txt` (+61 columns at +0 rows; beats live N=168 by -3 rows).
- `table/arrays/CA_168_2_1267_7.txt` -> `CA_168_2_1343_7.txt` (+76 columns at +0 rows; beats live N=171 by -3 rows).
- `table/arrays/CA_170_2_1280_7.txt` -> `CA_170_2_1360_7.txt` (+80 columns at +0 rows; beats live N=171 by -1 rows).
- `table/arrays/CA_154_2_168_8.txt` -> `CA_154_2_169_8.txt` (+1 columns at +0 rows; beats live N=158 by -4 rows).
- `table/arrays/CA_158_2_186_8.txt` -> `CA_158_2_195_8.txt` (+9 columns at +0 rows; beats live N=160 by -2 rows).
- `table/arrays/CA_169_2_328_8.txt` -> `CA_169_2_330_8.txt` (+2 columns at +0 rows; beats live N=174 by -5 rows).
- `table/arrays/CA_200_2_1426_8.txt` -> `CA_200_2_1428_8.txt` (+2 columns at +0 rows; beats live N=204 by -4 rows).
- `table/arrays/CA_210_2_1496_8.txt` -> `CA_210_2_1529_8.txt` (+33 columns at +0 rows; beats live N=214 by -4 rows).
- `table/arrays/CA_211_2_1512_8.txt` -> `CA_211_2_1539_8.txt` (+27 columns at +0 rows; beats live N=214 by -3 rows).
- `table/arrays/CA_240_2_1078_9.txt` -> `CA_240_2_1103_9.txt` (+25 columns at +0 rows; beats live N=243 by -3 rows).
- `table/arrays/CA_241_2_1079_9.txt` -> `CA_241_2_1108_9.txt` (+29 columns at +0 rows; beats live N=243 by -2 rows).

Who made each starting array:
- Christopher Smolen: `CA_44_2_264_4.txt`, `CA_57_2_1530_4.txt`, `CA_58_2_1578_4.txt`, `CA_59_2_1687_4.txt`, `CA_60_2_2762_4.txt`, `CA_126_2_160_7.txt`, `CA_168_2_1267_7.txt`, `CA_170_2_1280_7.txt`, `CA_154_2_168_8.txt`, `CA_158_2_186_8.txt`, `CA_169_2_328_8.txt`, `CA_200_2_1426_8.txt`, `CA_211_2_1512_8.txt`
- Muhamat Mohamed: `CA_63_2_3120_4.txt`, `CA_98_2_2850_5.txt`, `CA_154_2_881_7.txt`, `CA_157_2_901_7.txt`, `CA_162_2_1080_7.txt`, `CA_165_2_1204_7.txt`, `CA_210_2_1496_8.txt`, `CA_240_2_1078_9.txt`
- Muhamat Mohamed and Antigravity: `CA_158_2_945_7.txt`, `CA_241_2_1079_9.txt`

Program: `programs/Wave23T2.cs` (C# / .NET x64, deterministic per-thread seeds) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction commands

Place the root `table/arrays/*.txt` seed files in `wave23_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave23T2.exe programs\Wave23T2.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave23T2.exe
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Added Cols | Rows Saved | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_44_2_287_4.txt` | 2 | 4 | 287 | 44 | +23 | -2 | 2719619 | `5c2213600a3abd444132c1d4714c4c0b363b06196540dee6d9a59a8437b6a8dd` |
| `CA_57_2_1608_4.txt` | 2 | 4 | 1608 | 57 | +78 | -2 | 2576730 | `59aaa97d6de31a68cad570560a5780e1e287fb88b6835bb93f159db10a6c1404` |
| `CA_58_2_1662_4.txt` | 2 | 4 | 1662 | 58 | +84 | -1 | 2680451 | `613880401fd42d40a5b4390e7d76e34523aaf8600f91bc00c78dcbdec188d247` |
| `CA_59_2_1788_4.txt` | 2 | 4 | 1788 | 59 | +101 | -1 | 2487963 | `7cab43086ffb71d1bf118e9775fa2c4606f6bbe88595710d6ed73f72ad9e5b52` |
| `CA_60_2_2838_4.txt` | 2 | 4 | 2838 | 60 | +76 | -2 | 2425454 | `256ddba6bd5c4455a4127600fdef30137e1a78f2e06743c2068f68cddf5ea16b` |
| `CA_63_2_3209_4.txt` | 2 | 4 | 3209 | 63 | +89 | -1 | 2441877 | `75840e75a7236033902a43dcbf3e7467985fbe45562d883a8efbd0affea709dc` |
| `CA_98_2_2934_5.txt` | 2 | 5 | 2934 | 98 | +84 | -1 | 2536820 | `566b59d85812a07607ae9bda97df503af342c465e72e74b4d17793c780e1cd91` |
| `CA_126_2_164_7.txt` | 2 | 7 | 164 | 126 | +4 | -3 | 2831004 | `0cfebe8f214c70e1586b42d454eac3a546b137788b75a76e3bc5d369f900cef0` |
| `CA_154_2_937_7.txt` | 2 | 7 | 937 | 154 | +56 | -4 | 2369546 | `425cd18589cf28e1af221179bd0a6d013cb9350a712ab6f8035c8b2651d82473` |
| `CA_157_2_957_7.txt` | 2 | 7 | 957 | 157 | +56 | -3 | 2372682 | `3e5098213b8b67d6a52d4d3087b3731833776b1208c699eb2966a9d36d464440` |
| `CA_158_2_990_7.txt` | 2 | 7 | 990 | 158 | +45 | -2 | 2373935 | `94f93c96a3c7a9cbf3d9d369dae8c50810ced5b7cf4ebf8bba9bc332bd7d2ee9` |
| `CA_162_2_1160_7.txt` | 2 | 7 | 1160 | 162 | +80 | -2 | 2485244 | `a752a16b39ec04c33e574e94846481ed1689cca1c75ebccdc36da8bdc80c15dd` |
| `CA_165_2_1265_7.txt` | 2 | 7 | 1265 | 165 | +61 | -3 | 2588616 | `709dcaaea603ec8be295694dbfa81712181f45790e3e970ba6febca663e6a38b` |
| `CA_168_2_1343_7.txt` | 2 | 7 | 1343 | 168 | +76 | -3 | 2695389 | `ba89b666cfe67de1e26ad59d846e4d2c2e5c737dbd050661c68363205ebc7e31` |
| `CA_170_2_1360_7.txt` | 2 | 7 | 1360 | 170 | +80 | -1 | 2397709 | `399993350f5906fe21f1e5bfe21de6ca9603d430981b961abdeb7c3e6c57f085` |
| `CA_154_2_169_8.txt` | 2 | 8 | 169 | 154 | +1 | -4 | 2744601 | `bc75b2c3be07109947607305f9b7c30bdecf1155321a8831010d4746caa3e6fa` |
| `CA_158_2_195_8.txt` | 2 | 8 | 195 | 158 | +9 | -2 | 2847882 | `4760bdde72cfdcf8ad847baeb98a3038596e09f3d9e55b8d811a9f0896a58c47` |
| `CA_169_2_330_8.txt` | 2 | 8 | 330 | 169 | +2 | -5 | 2855629 | `4de49651d3d35bdc6b857a41894d64206eecbcc14daa48ab69375f3e2ae8cc09` |
| `CA_200_2_1428_8.txt` | 2 | 8 | 1428 | 200 | +2 | -4 | 2401392 | `e31dbbb934ddd253bfe34ae0fb09b29338bf411f037b717a50accd953d5bf80c` |
| `CA_210_2_1529_8.txt` | 2 | 8 | 1529 | 210 | +33 | -4 | 2510540 | `94829045829f0c3a8b59211dcb412b7078427dae72c38a2bdc44e38c106b3d06` |
| `CA_211_2_1539_8.txt` | 2 | 8 | 1539 | 211 | +27 | -3 | 2411451 | `80b13dc7d40b3e191d8b0e771d7bbd7696e3abe0dc6d0eea5dd4db1f7c2f801f` |
| `CA_240_2_1103_9.txt` | 2 | 9 | 1103 | 240 | +25 | -3 | 2900954 | `36f718ba60ced25f1a0158d22a6273a45cb89c77717f144f3e7998e70736a389` |
| `CA_241_2_1108_9.txt` | 2 | 9 | 1108 | 241 | +29 | -2 | 2402671 | `799878f6f0e141120a85decf25fd3a0fbcf10d96196d86ac40a3f142dc781f9e` |
