Construction: Iterative greedy column extension and added-row initialization followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted 2-cell perturbation kicks on stagnation) applied to high-slack partitioned product strength-2 covering arrays (`v = 4, 7, 8, 9`).

Built from:
- `table/arrays/CA_48_2_382_4.txt` (Kim Dong-hyeon / 김동현, Sogang University, PR #364 / `kim-2026-12-postopt`; 6 `NA` don't-care entries instantiated before extension) — root for `CA_48_2_399_4.txt` (+17 columns at +0 rows) and `CA_49_2_411_4.txt` (+29 columns at +1 row).
- `table/arrays/CA_157_2_845_7.txt` (Jack Yuan, PR #289 / `yuan-2026-12-codex-t2-products-a`) — root for `CA_157_2_850_7.txt` (+5 columns at +0 rows) and `CA_158_2_858_7.txt` (+13 columns at +1 row).
- `table/arrays/CA_163_2_1000_7.txt` (Jack Yuan, PR #289 / `yuan-2026-12-codex-t2-products-a`) — root for `CA_163_2_1015_7.txt` (+15 columns at +0 rows), `CA_164_2_1023_7.txt` (+23 columns at +1 row), and `CA_165_2_1041_7.txt` (+41 columns at +2 rows).
- `table/arrays/CA_193_2_905_8.txt` (Jack Yuan, PR #289 / `yuan-2026-12-codex-t2-products-a`) — root for `CA_193_2_910_8.txt` (+5 columns at +0 rows), `CA_194_2_930_8.txt` (+25 columns at +1 row), and `CA_195_2_931_8.txt` (+26 columns at +2 rows).
- `table/arrays/CA_233_2_1017_9.txt` (Oleksii Kukuiev and Bai XunDi, PR #272 / `bai-xundi-2026-12-postopt2`) — root for `CA_237_2_1018_9.txt`.

Program: `programs/Wave6Products.cs` and `programs/Wave6P4P5.cs` (C# / .NET x64, deterministic per-thread seeds), and standalone exact verifier `programs/IndependentCAVerify.cs`, all included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the five table seed arrays in the working directory and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave6Products.exe programs\Wave6Products.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave6P4P5.exe programs\Wave6P4P5.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_48_2_399_4.txt` | 2 | 4 | 399 | 48 | 662727 | `c86d485f9ea243c3892ca82acc6f06f8637e35de5c436c6e13418ac17c1f8e78` |
| `CA_49_2_411_4.txt` | 2 | 4 | 411 | 49 | 1764449 | `02255e061650b076e0f4857de6a1bd3f879d00974744b9b6136f4365e09d6ec9` |
| `CA_157_2_850_7.txt` | 2 | 7 | 850 | 157 | 962596 | `c3db893d20744fe970b92147b46841301a1c521b23de7ba2c09bc6481f2f474a` |
| `CA_158_2_858_7.txt` | 2 | 7 | 858 | 158 | 763842 | `1c22544fad918e50d38ca6ef790a91e633a678d30dbb03bdd652b35bab7eba76` |
| `CA_163_2_1015_7.txt` | 2 | 7 | 1015 | 163 | 680520 | `73405f4186291715a1f7ace59cb6a8b472858d7269966bc69ad58dd8dca45517` |
| `CA_164_2_1023_7.txt` | 2 | 7 | 1023 | 164 | 1181748 | `032054edfde54d8a559df6901466959f75c52770045db2226222e2f2d30d15f2` |
| `CA_165_2_1041_7.txt` | 2 | 7 | 1041 | 165 | 1284337 | `745061b1328ed9483acd98af86f25a8f88b458e6c0409ed670b8085e7a5b28ad` |
| `CA_193_2_910_8.txt` | 2 | 8 | 910 | 193 | 689602 | `54cf140891010fedefa333bdcbb41463e282a37bce2832ebd2ca5dba85dcdfd9` |
| `CA_194_2_930_8.txt` | 2 | 8 | 930 | 194 | 1392456 | `0fd4556a799baa40ff40fecaabecae90612bc07eac7a1084af4de313fb455c19` |
| `CA_195_2_931_8.txt` | 2 | 8 | 931 | 195 | 1320234 | `bbde5bf14ab70a2a85c31d2170cea311f790d0657fc5c82b680d752a1dd77d79` |
| `CA_237_2_1018_9.txt` | 2 | 9 | 1018 | 237 | 719013 | `4a5b6e611ceab3bee64386d41388e2362438a31a109811359be0854ba6a98d06` |
