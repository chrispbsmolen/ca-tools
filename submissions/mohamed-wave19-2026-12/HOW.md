Construction: Iterative greedy column extension at fixed N followed by focused Hamming-1 tabu search (with small-gap exhaustive candidate scanning, stagnation 2-cell kicks, and triangular incremental pair-coverage updates) across 21 strength-2 covering arrays (`v = 4, 5, 6, 7, 8, 15, 16`) rooted at stored `table/arrays/` algebraic-product arrays.

Built from:
- `table/arrays/CA_51_2_577_4.txt` (made by Muhamat Mohamed) -> `CA_51_2_628_4.txt` (+51 columns at +0 rows; beats live N=52 by -1 rows).
- `table/arrays/CA_55_2_997_4.txt` (made by Muhamat Mohamed) -> `CA_55_2_1066_4.txt` (+69 columns at +0 rows; beats live N=56 by -1 rows).
- `table/arrays/CA_56_2_1453_4.txt` (made by Muhamat Mohamed) -> `CA_56_2_1514_4.txt` (+61 columns at +0 rows; beats live N=58 by -2 rows).
- `table/arrays/CA_86_2_1307_5.txt` (made by Muhamat Mohamed) -> `CA_86_2_1333_5.txt` (+26 columns at +0 rows; beats live N=87 by -1 rows).
- `table/arrays/CA_133_2_1536_6.txt` (made by Muhamat Mohamed) -> `CA_133_2_1629_6.txt` (+93 columns at +0 rows; beats live N=135 by -2 rows).
- `table/arrays/CA_134_2_1616_6.txt` (made by Muhamat Mohamed) -> `CA_134_2_1690_6.txt` (+74 columns at +0 rows; beats live N=136 by -2 rows).
- `table/arrays/CA_135_2_1632_6.txt` (made by Muhamat Mohamed) -> `CA_135_2_1721_6.txt` (+89 columns at +0 rows; beats live N=137 by -2 rows).
- `table/arrays/CA_118_2_125_7.txt` (made by Muhamat Mohamed) -> `CA_118_2_136_7.txt` (+11 columns at +0 rows; beats live N=120 by -2 rows).
- `table/arrays/CA_119_2_135_7.txt` (made by Muhamat Mohamed) -> `CA_119_2_149_7.txt` (+14 columns at +0 rows; beats live N=123 by -4 rows).
- `table/arrays/CA_123_2_152_7.txt` (made by Muhamat Mohamed) -> `CA_123_2_155_7.txt` (+3 columns at +0 rows; beats live N=126 by -3 rows).
- `table/arrays/CA_139_2_560_7.txt` (made by Muhamat Mohamed) -> `CA_139_2_588_7.txt` (+28 columns at +0 rows; beats live N=143 by -4 rows).
- `table/arrays/CA_151_2_728_7.txt` (made by Muhamat Mohamed) -> `CA_151_2_762_7.txt` (+34 columns at +0 rows; beats live N=153 by -2 rows).
- `table/arrays/CA_160_2_992_7.txt` (made by Muhamat Mohamed) -> `CA_160_2_1066_7.txt` (+74 columns at +0 rows; beats live N=162 by -2 rows).
- `table/arrays/CA_164_2_1105_7.txt` (made by Muhamat Mohamed) -> `CA_164_2_1188_7.txt` (+83 columns at +0 rows; beats live N=165 by -1 rows).
- `table/arrays/CA_174_2_372_8.txt` (made by Muhamat Mohamed) -> `CA_174_2_385_8.txt` (+13 columns at +0 rows; beats live N=176 by -2 rows).
- `table/arrays/CA_192_2_896_8.txt` (made by Muhamat Mohamed) -> `CA_192_2_910_8.txt` (+14 columns at +0 rows; beats live N=193 by -1 rows).
- `table/arrays/CA_204_2_1432_8.txt` (made by Muhamat Mohamed) -> `CA_204_2_1480_8.txt` (+48 columns at +0 rows; beats live N=210 by -6 rows).
- `table/arrays/CA_214_2_1746_8.txt` (made by Muhamat Mohamed) -> `CA_214_2_1782_8.txt` (+36 columns at +0 rows; beats live N=216 by -2 rows).
- `table/arrays/CA_632_2_578_15.txt` (made by Muhamat Mohamed) -> `CA_632_2_585_15.txt` (+7 columns at +0 rows; beats live N=634 by -2 rows).
- `table/arrays/CA_634_2_612_15.txt` (made by Muhamat Mohamed) -> `CA_634_2_620_15.txt` (+8 columns at +0 rows; beats live N=646 by -12 rows).
- `table/arrays/CA_669_2_605_16.txt` (made by Muhamat Mohamed) -> `CA_669_2_607_16.txt` (+2 columns at +0 rows; beats live N=670 by -1 rows).

Program: `programs/Wave19T2.cs` (C# / .NET x64, deterministic per-thread seeds) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction commands

Place the root `table/arrays/*.txt` seed files in `wave19_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave19T2.exe programs\Wave19T2.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave19T2.exe
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Added Cols | Rows Saved | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_51_2_628_4.txt` | 2 | 4 | 628 | 51 | +51 | -1 | 2044987 | `5bc2f36ebd85912b47dbef73a10ebcfaa88ab9f5e464d8236c2faefb9f5ad93f` |
| `CA_55_2_1066_4.txt` | 2 | 4 | 1066 | 55 | +69 | -1 | 2464485 | `52fd020bd0d0cbd5b7cd527b961518dcbc6fc74bb4cf996d6a3ce8451e4e2c7c` |
| `CA_56_2_1514_4.txt` | 2 | 4 | 1514 | 56 | +61 | -2 | 2781411 | `480420b43fcd19a60f6c4f84dde7b7bd89f1044396ccf454251027fc4eac91aa` |
| `CA_86_2_1333_5.txt` | 2 | 5 | 1333 | 86 | +26 | -1 | 2276181 | `967865704cfbff663eef291365c0bf85b65e3b8e56b308f77c1f4a4a4d380645` |
| `CA_133_2_1629_6.txt` | 2 | 6 | 1629 | 133 | +93 | -2 | 2101062 | `330a2bebb42df7e22f382d617932ff87aa64aa1c187cff45435c8e5df14ae0dd` |
| `CA_134_2_1690_6.txt` | 2 | 6 | 1690 | 134 | +74 | -2 | 2002560 | `5c7519d9a647279b47f2ceccc01c43d31fceca15ce8d130e4a744fd873ec747c` |
| `CA_135_2_1721_6.txt` | 2 | 6 | 1721 | 135 | +89 | -2 | 2106330 | `4b28dba5f5367434e7c682eda716d64ca7e5e9a282b0c09148e9a53da85c79e1` |
| `CA_118_2_136_7.txt` | 2 | 7 | 136 | 118 | +11 | -2 | 2038648 | `47b3454a676556c8d82768f4d02c83bf650d3051a65d38dc8c4a8615fc6b924a` |
| `CA_119_2_149_7.txt` | 2 | 7 | 149 | 119 | +14 | -4 | 2040561 | `5f54dad852a00aeb384ddcd287d18d7e56e010a58051ea8d474dfde366ba3373` |
| `CA_123_2_155_7.txt` | 2 | 7 | 155 | 123 | +3 | -3 | 2441175 | `e3b67d9a9a130d076a5ffaee9e3e9eb140ff6096b74682a76d053e8792b13adb` |
| `CA_139_2_588_7.txt` | 2 | 7 | 588 | 139 | +28 | -4 | 2562844 | `b3bfac26cbfe95b574819d4f1cc1631534a87476239730482da4a466a11cafb3` |
| `CA_151_2_762_7.txt` | 2 | 7 | 762 | 151 | +34 | -2 | 3172412 | `a0120c023ee2f32c58a0ffc067fd5ace38689414d73877405ce3afb067acdb7c` |
| `CA_160_2_1066_7.txt` | 2 | 7 | 1066 | 160 | +74 | -2 | 2089902 | `e2e116245f91877b3feebfbed02addd100b08246a53f87297956cb9ee12b2c38` |
| `CA_164_2_1188_7.txt` | 2 | 7 | 1188 | 164 | +83 | -1 | 2096844 | `a21b8f0326ec2ef4c6e7179fec60c1016c731382f4c12c64119d939450f3ca08` |
| `CA_174_2_385_8.txt` | 2 | 8 | 385 | 174 | +13 | -2 | 1962469 | `be1f0f558f8831ba35de750f8728ae25ef664268ddd8fae1a5b93eab6b3b095e` |
| `CA_192_2_910_8.txt` | 2 | 8 | 910 | 192 | +14 | -1 | 1985370 | `8a023b157f9a34985fe2fdd82b35c2ead210dab9181a180c4f2d6bc47d2ba5b9` |
| `CA_204_2_1480_8.txt` | 2 | 8 | 1480 | 204 | +48 | -6 | 2612435 | `68be89caccf294c29ea4d99feb3faf8c781f731b1b1a0cad8d2b4b369cd1fdbb` |
| `CA_214_2_1782_8.txt` | 2 | 8 | 1782 | 214 | +36 | -2 | 2124729 | `c855ee86a7f6746b959d577b5ee9e45ca690fc37d1079988c6fbc1f3ea36e5e9` |
| `CA_632_2_585_15.txt` | 2 | 15 | 585 | 632 | +7 | -2 | 2210756 | `9635865f5cc2523fa2b5d29612b20eeb5674fc39b0d6e464201e56d6963a2842` |
| `CA_634_2_620_15.txt` | 2 | 15 | 620 | 634 | +8 | -12 | 2013433 | `8e7f9c07d9070d80a80b72267f67324194702da07486787498919742b8877f8f` |
| `CA_669_2_607_16.txt` | 2 | 16 | 607 | 669 | +2 | -1 | 2118970 | `4be58d43f299686e1099d981edcd11a1473036b59bd84dccd9b1e35cc2256432` |
