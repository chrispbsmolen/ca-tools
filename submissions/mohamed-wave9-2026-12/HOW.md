Construction: Iterative greedy column extension (primarily fixed-N at +0 rows, with +1-row steps on two 2-row cliffs) followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted 2-cell perturbation kicks on stagnation) applied to 11 verified strength-2 covering arrays (`v = 3, 5, 7`).

Built from:
- `table/arrays/CA_34_2_2704_3.txt` (made by Christopher Smolen) -> `CA_34_2_2779_3.txt` (+75 columns at +0 rows).
- `table/arrays/CA_35_2_3355_3.txt` (made by Christopher Smolen) -> `CA_35_2_3357_3.txt` (+2 columns at +0 rows).
- `table/arrays/CA_68_2_230_5.txt` (made by Jack Yuan) -> `CA_68_2_240_5.txt` (+10 columns at +0 rows).
- `table/arrays/CA_73_2_313_5.txt` (made by Jack Yuan) -> `CA_73_2_320_5.txt` (+7 columns at +0 rows).
- `table/arrays/CA_119_2_113_7.txt` (made by Jacob Earl) -> `CA_119_2_127_7.txt` (+14 columns at +0 rows).
- `table/arrays/CA_124_2_140_7.txt` (made by 김동현 (Sogang University)) -> `CA_124_2_142_7.txt` (+2 columns at +0 rows) and `CA_125_2_144_7.txt` (+4 columns at +1 row).
- `table/arrays/CA_126_2_145_7.txt` (made by Jacob Earl) -> `CA_126_2_152_7.txt` (+7 columns at +0 rows) and `CA_127_2_159_7.txt` (+14 columns at +1 row).
- `table/arrays/CA_141_2_546_7.txt` (made by Jack Yuan) -> `CA_141_2_551_7.txt` (+5 columns at +0 rows).
- `table/arrays/CA_147_2_672_7.txt` (made by Jack Yuan) -> `CA_147_2_678_7.txt` (+6 columns at +0 rows).
- `table/arrays/CA_148_2_679_7.txt` (made by Jack Yuan) -> `CA_148_2_688_7.txt` (+9 columns at +0 rows).
- `table/arrays/CA_152_2_750_7.txt` (made by Jack Yuan) -> `CA_152_2_755_7.txt` (+5 columns at +0 rows).

Program: `programs/Wave9Sweep.cs` (C# / .NET x64, deterministic per-thread seeds) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the 11 table seed arrays in `wave9_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave9Sweep.exe programs\Wave9Sweep.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave9Sweep.exe
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_34_2_2779_3.txt` | 2 | 3 | 2779 | 34 | 1654723 | `c4b3d25387ce0e003e68a40dc3ce54b66e825f1d2bcf1e72718307c850dd2ebd` |
| `CA_35_2_3357_3.txt` | 2 | 3 | 3357 | 35 | 1570950 | `dd2d13d6f17d7b15973a8afd69211622bcddfac9838a786cfcf7532d1d247e11` |
| `CA_68_2_240_5.txt` | 2 | 5 | 240 | 68 | 1064782 | `83e3e062611f04b27490bcd743b100200340152f310dd6147f7755748a51090a` |
| `CA_73_2_320_5.txt` | 2 | 5 | 320 | 73 | 1169093 | `290e99198ad867b4308ae7988c6f0dc0a19212445f854088b560bf86f70a4c4e` |
| `CA_119_2_127_7.txt` | 2 | 7 | 127 | 119 | 1469711 | `18115ff8ea3fc64f4f4d895ca4f7faa51b6b6c588ffb4e11f376be8501f8bd7b` |
| `CA_124_2_142_7.txt` | 2 | 7 | 142 | 124 | 1470771 | `a3edcacedc7cad040026ac8bb096d308c38fe4f3e2594a2f1973f0953525cd7d` |
| `CA_125_2_144_7.txt` | 2 | 7 | 144 | 125 | 1271150 | `c8625bbad6910cc3a962218b530f78e2d6e1333e5037bfd4117574899334fc6d` |
| `CA_126_2_152_7.txt` | 2 | 7 | 152 | 126 | 1072896 | `fc3639444b4825669b7fd2b2e0e79f95c567caa979408df6d821a46569ad9efa` |
| `CA_127_2_159_7.txt` | 2 | 7 | 159 | 127 | 1673933 | `b22d58f436707aa1b0db55b07905486c80061fc9b1c76d462fbe6117dbb7f796` |
| `CA_141_2_551_7.txt` | 2 | 7 | 551 | 141 | 1191430 | `7f31e9caa417503ded0609d86fef17891bce548207c33be90022bd4d36ef68fa` |
| `CA_147_2_678_7.txt` | 2 | 7 | 678 | 147 | 998039 | `83e0f44ec333886ae0f7799daa705ce3837612d0afba93be8c8baf8269c8566d` |
| `CA_148_2_688_7.txt` | 2 | 7 | 688 | 148 | 1099832 | `1749c59f51b95a2bd8b47e8c2273a2b6df3162958066f48756b9f1e3faef8597` |
| `CA_152_2_755_7.txt` | 2 | 7 | 755 | 152 | 1303421 | `1f4bdefd4e902b0c8e665126075e7b7ba0c42bf7a3bb842b2f536ce74c3c66ed` |
