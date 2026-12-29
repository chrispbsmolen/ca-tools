Construction: Iterative fixed-N (+0 rows) greedy column extension followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted 2-cell perturbation kicks on stagnation) applied to 13 verified strength-2 covering arrays (`v = 3, 4, 5, 7, 9`).

Built from:
- `table/arrays/CA_30_2_975_3.txt` (made by Christopher Smolen) -> `CA_30_2_1018_3.txt` (+43 columns at +0 rows).
- `table/arrays/CA_48_2_433_4.txt` (made by Ulrike Grömping) -> `CA_48_2_444_4.txt` (+11 columns at +0 rows).
- `table/arrays/CA_49_2_458_4.txt` (made by Ulrike Grömping) -> `CA_49_2_469_4.txt` (+11 columns at +0 rows).
- `table/arrays/CA_50_2_474_4.txt` (made by Ulrike Grömping) -> `CA_50_2_488_4.txt` (+14 columns at +0 rows).
- `table/arrays/CA_87_2_1320_5.txt` (made by Jack Yuan) -> `CA_87_2_1350_5.txt` (+30 columns at +0 rows).
- `table/arrays/CA_93_2_1835_5.txt` (made by Jack Yuan) -> `CA_93_2_1891_5.txt` (+56 columns at +0 rows).
- `table/arrays/CA_142_2_554_7.txt` (made by Jack Yuan) -> `CA_142_2_564_7.txt` (+10 columns at +0 rows).
- `table/arrays/CA_145_2_640_7.txt` (made by Jack Yuan) -> `CA_145_2_650_7.txt` (+10 columns at +0 rows).
- `table/arrays/CA_146_2_658_7.txt` (made by Jack Yuan) -> `CA_146_2_665_7.txt` (+7 columns at +0 rows).
- `table/arrays/CA_150_2_693_7.txt` (made by Jack Yuan) -> `CA_150_2_703_7.txt` (+10 columns at +0 rows).
- `table/arrays/CA_153_2_756_7.txt` (made by Jack Yuan) -> `CA_153_2_767_7.txt` (+11 columns at +0 rows).
- `table/arrays/CA_154_2_777_7.txt` (made by Jack Yuan) -> `CA_154_2_790_7.txt` (+13 columns at +0 rows).
- `table/arrays/CA_241_2_1026_9.txt` (made by Jack Yuan) -> `CA_241_2_1028_9.txt` (+2 columns at +0 rows).

Program: `programs/Wave8FixedN.cs` (C# / .NET x64, deterministic per-thread seeds) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the 13 table seed arrays in `wave8_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave8FixedN.exe programs\Wave8FixedN.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave8FixedN.exe
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_30_2_1018_3.txt` | 2 | 3 | 1018 | 30 | 1557838 | `36fcdb1ed5164d40f142a665b56afc137c59bc3bc14d37cc674ecd509b8dfb9d` |
| `CA_48_2_444_4.txt` | 2 | 4 | 444 | 48 | 942792 | `f7c56b4831ec2ef555f10f3f210ed1e5a278231ddba980bcb848a316fa10026c` |
| `CA_49_2_469_4.txt` | 2 | 4 | 469 | 49 | 1644786 | `ae6e57973a44154f4de8b18e014b8f9bdc82e04bdcb78302170e2d3163b407ea` |
| `CA_50_2_488_4.txt` | 2 | 4 | 488 | 50 | 1546930 | `a76527b317c438b8152e94dbecd6360201ef344049897c29dd27dbd3f4186bc3` |
| `CA_87_2_1350_5.txt` | 2 | 5 | 1350 | 87 | 1186351 | `d1ae630d45911d348fd8a471cd9ea5cfec3e4ad4f539e1fdb0f637f8d66911ed` |
| `CA_93_2_1891_5.txt` | 2 | 5 | 1891 | 93 | 1010778 | `003030acb25848a94471a26758e24ed2c33dedb43453bb43e3d0828cc67ed163` |
| `CA_142_2_564_7.txt` | 2 | 7 | 564 | 142 | 1864525 | `b9195d9fdaabdc9fe01ba0492a76ccb0f367df55d47caabbfe8b9da13b22f819` |
| `CA_145_2_650_7.txt` | 2 | 7 | 650 | 145 | 1669121 | `7ba0d1da996bf8f633a38f21819167383278de709b6a56012d7f89026e135ec9` |
| `CA_146_2_665_7.txt` | 2 | 7 | 665 | 146 | 970526 | `acbd13ff899c14eee5e5377d4987c9f3765709f241e5af94f495867cb7b50478` |
| `CA_150_2_703_7.txt` | 2 | 7 | 703 | 150 | 973760 | `40c932b3998e363ac4e299edc76551e8a9f587da661914c12fd57fd54603edb2` |
| `CA_153_2_767_7.txt` | 2 | 7 | 767 | 153 | 1477624 | `144965fa982fccd960ce607f744d205ea715daac2f1527edf43162680009909c` |
| `CA_154_2_790_7.txt` | 2 | 7 | 790 | 154 | 1279780 | `9bf953e5ccbf6dbfd26f6f315b3c63ef23ba43c478a0315bb9e8571ee4963de6` |
| `CA_241_2_1028_9.txt` | 2 | 9 | 1028 | 241 | 1000011 | `2c7035c946c1a1b678f0a21c8367e04ca0157a4455919ae7986957e77cefa047` |
